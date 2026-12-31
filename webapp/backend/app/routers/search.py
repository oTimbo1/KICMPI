"""Search: query embedding → Qdrant top-k → **group by original file** → summary.

Grouping (see ``docs/SEARCH_GROUPING.md`` for the full argumentation):

* Retrieval depth is fixed server-side (``RETRIEVAL_DEPTH`` chunks) — the
  Zoeken page deliberately offers no top-k choice, like a normal search
  engine's standard first page of results.
* Chunks are grouped by ``doc_id`` (the original file). A group is one
  search result; its score is the **max** chunk score in the group (the
  strongest single passage decides whether the file is relevant — see the
  docs for why not the mean).
* At most ``MAX_GROUPS`` groups are shown / summarised. Groups are ordered
  by group score; chunks inside a group by document position
  (``chunk_index``), i.e. reading order.
* The API returns **locations only** (page range / time range + score) —
  never chunk text. Chunk text stays server-side for the summary and is
  inspectable via the Qdrant dashboard and the Taken page.
* ``page``/``page_end`` are derived from the ``## Page N`` headers inside
  the stored ``chunk_markdown`` (a chunk can span several pages; the
  payload's ``page`` is only its first page). No re-ingestion needed.

Chunk retrieval succeeds independently of the summary model: summary
failures surface as ``summary.status = "error: …"`` while the groups are
still returned.
"""
from __future__ import annotations

import re
import time
from typing import Any

from fastapi import APIRouter, HTTPException

from .. import store
from ..pipeline.embedding import embed
from ..pipeline.summary import summarize
from ..schemas import (
    ChunkOut,
    GroupOut,
    GroupSummaryRequest,
    GroupSummaryResponse,
    SearchRequest,
    SearchResponse,
    SummaryOut,
)

router = APIRouter(tags=["search"])

#: Fixed retrieval depth (chunks). Deep retrieval is what makes grouping
#: worthwhile: more chunks per file → the summary sees a file whole.
RETRIEVAL_DEPTH = 50
#: Per-file (on-expand) summary: most relevant chunks of that one file.
GROUP_SUMMARY_DEPTH = 15
#: Standard "first page" of results: at most this many file-groups shown.
MAX_GROUPS = 10
#: Estimated-token safety budget for the summary prompt (words × 1.35,
#: Dutch ≈ 1.3–1.4 BGE/Qwen tokens per word). 50 chunks ≈ 13.6k tokens
#: measured, worst case ≈ 24.5k (350-word chunks) — both fit the 32k
#: summary context. This guard only trims if chunk sizes ever grow.
_SUMMARY_TOKEN_BUDGET = 28_000
_TOKENS_PER_WORD = 1.35

_PAGE_HEADER_RE = re.compile(r"^## Page (\d+)\s*$", re.MULTILINE)


def _page_span(text: str, fallback: int | None) -> tuple[int | None, int | None]:
    """(first_page, last_page) of a chunk from its ``## Page N`` headers.

    Falls back to the payload ``page`` (first page only) when the chunk
    text carries no header (hard-split piece starting mid-page).
    """
    pages = [int(p) for p in _PAGE_HEADER_RE.findall(text)]
    if pages:
        return pages[0], pages[-1]
    return fallback, fallback


def _group_points(points: list) -> list[dict[str, Any]]:
    """Group scored Qdrant points by ``doc_id``.

    Returns internal group dicts (chunk text included — summary only).
    Chunks inside a group are sorted by ``chunk_index`` (document order).
    """
    groups: dict[str, dict[str, Any]] = {}
    for p in points:
        payload = p.payload
        doc_id = str(payload.get("doc_id", ""))
        text = str(payload.get("chunk_markdown", ""))
        page, page_end = _page_span(text, payload.get("page"))
        chunk = {
            "chunk_id": str(payload.get("chunk_id", "")),
            "chunk_index": int(payload.get("chunk_index", 0)),
            "page": page,
            "page_end": page_end,
            "start": (int(payload["start"]) if payload.get("start") is not None else None),
            "end": (int(payload["end"]) if payload.get("end") is not None else None),
            "score": round(float(p.score), 4),
            "text": text,
        }
        group = groups.get(doc_id)
        if group is None:
            group = groups[doc_id] = {
                "doc_id": doc_id,
                "source": str(payload.get("source", "")),
                "title": str(payload.get("title", "")),
                "type": str(payload.get("type", "pdf")),
                "chunks": [],
            }
        group["chunks"].append(chunk)

    result: list[dict[str, Any]] = []
    for group in groups.values():
        group["chunks"].sort(key=lambda c: c["chunk_index"])
        # Group score = max chunk score (see docs/SEARCH_GROUPING.md).
        group["score"] = max(c["score"] for c in group["chunks"])
        result.append(group)
    # Qdrant returns points score-descending, so first-appearance order is
    # already max-score order; sort explicitly to make the invariant clear.
    result.sort(key=lambda g: -g["score"])
    return result


def _fit_summary_budget(groups: list[dict[str, Any]]) -> None:
    """Drop lowest-score non-essential chunks if the prompt would overflow.

    The best chunk of every group is always kept, so every shown group
    stays represented. Normally a no-op at the current chunk sizes.
    """
    def est_tokens() -> int:
        return int(sum(len(c["text"].split()) for g in groups for c in g["chunks"]) * _TOKENS_PER_WORD)

    while est_tokens() > _SUMMARY_TOKEN_BUDGET:
        # Weakest chunk that is not the only remaining chunk of its group.
        weakest: tuple[float, dict[str, Any], dict[str, Any]] | None = None
        for g in groups:
            if len(g["chunks"]) <= 1:
                continue
            c = min(g["chunks"], key=lambda c: c["score"])
            if weakest is None or c["score"] < weakest[0]:
                weakest = (c["score"], g, c)
        if weakest is None:
            return
        weakest[1]["chunks"].remove(weakest[2])


@router.post("/search", response_model=SearchResponse)
def search(body: SearchRequest):
    started = time.time()

    # 1. embed the query (same endpoint/model as the corpus)
    try:
        query_vector = embed([body.query.strip()])[0]
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    # 2. retrieve deep, then group by original file (optional doc filter)
    try:
        points = store.search(query_vector, top_k=RETRIEVAL_DEPTH, doc_id=body.doc_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Qdrant-zoeken mislukt: {e}") from e

    retrieved_chunks = len(points)
    groups = _group_points(points)[:MAX_GROUPS]
    _fit_summary_budget(groups)

    # 3. grounded, grouped summary — best effort, never blocks the results.
    #    The summary sees exactly the groups shown to the user.
    summary = summarize(body.query, groups)

    return SearchResponse(
        query=body.query,
        groups=[
            GroupOut(
                doc_id=g["doc_id"],
                source=g["source"],
                title=g["title"],
                type=g["type"],
                score=g["score"],
                chunk_count=len(g["chunks"]),
                chunks=[
                    ChunkOut(
                        chunk_id=c["chunk_id"],
                        chunk_index=c["chunk_index"],
                        page=c["page"],
                        page_end=c["page_end"],
                        start=c["start"],
                        end=c["end"],
                        score=c["score"],
                    )
                    for c in g["chunks"]
                ],
            )
            for g in groups
        ],
        retrieved_chunks=retrieved_chunks,
        summary=SummaryOut(**summary),
        took_ms=int((time.time() - started) * 1000),
    )


@router.post("/search/group-summary", response_model=GroupSummaryResponse)
def group_summary(body: GroupSummaryRequest):
    """Per-file summary for one expanded search result (Zoeken [3]).

    Re-retrieves the most relevant chunks *of that file only* for the
    original query and summarises them with the scoped per-group prompt.
    Generated lazily on expand (the summary server runs --parallel 1, so
    generating one per result upfront would make every search slow).
    Best-effort like the global summary: model failures come back as
    ``summary.status = "error: …"``, never as an HTTP error.
    """
    started = time.time()
    try:
        query_vector = embed([body.query.strip()])[0]
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    try:
        points = store.search(
            query_vector, top_k=GROUP_SUMMARY_DEPTH, doc_id=body.doc_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Qdrant-zoeken mislukt: {e}") from e

    groups = _group_points(points)[:1]
    summary = summarize(body.query, groups, per_group=True)
    return GroupSummaryResponse(
        doc_id=body.doc_id,
        summary=SummaryOut(**summary),
        took_ms=int((time.time() - started) * 1000),
    )
