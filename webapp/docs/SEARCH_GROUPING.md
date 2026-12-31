# Zoeken: grouped search results (file-level grouping)

> Design decision record for the `Zoeken` page. Implemented in
> `backend/app/routers/search.py`, `backend/app/pipeline/summary.py`,
> `backend/app/schemas.py` and `frontend/src/components/GroupCard.jsx` /
> `SearchView.jsx`. No ingestion change is needed — everything below works
> on the payloads already stored in Qdrant.

## The problem

Retrieval returns *chunks* (200–350-word passages), but a user asks about
*files* (reports, presentations, recordings, …). With a flat chunk list:

1. the summary model was given a numbered list of independent passages and
   counted several passages from the same file as several separate sources;
2. the UI listed every chunk as its own search result, showing raw
   chunk markdown — behind-the-scenes material a normal user does not need.

## The approach

1. **Retrieve deep, present shallow.** Fixed server-side retrieval depth:
   `RETRIEVAL_DEPTH = 50` chunks. Chunks are grouped by `doc_id` (the
   original file), and at most `MAX_GROUPS = 10` groups are shown — the
   standard "first page" of results, like a normal search engine. The UI
   deliberately offers **no top-k choice**.
2. **Summary over groups, not chunks.** The summary model receives the
   shown groups, each headed by its original file, with the instruction
   that all passages under one heading are *one* source document (any
   type — report, presentation, recording, text) and must be summarised
   once, not counted per passage. Different files are not assumed to be
   one thing either: a relationship is mentioned only when the passages
   support it. The summary is fluent prose with inline citations
   (`[bestandsnaam, p. N–M]` / `[bestandsnaam, mm:ss–mm:ss]`), not a
   per-file bullet list.
3. **Locations only in the UI.** One expandable card per file (group
   score, type, location span, passage count, source file). Expanded:
   each passage as a location chip (page range / time range + per-passage
   score) with a link to the original file at that page/timestamp
   (`#page=N` / `#t=<seconds>` — client-side fragment, best-effort; the
   file still opens if a viewer ignores it). Chunk text is **not** sent to
   the frontend at all; it remains inspectable via the Qdrant dashboard
   and the full markdown on the Taken page.

## Group score: max, not mean

A group's displayed score is the **maximum** chunk score in the group.
Reasons:

- Retrieval ranking is per-chunk cosine similarity. A file is relevant
  to a query if it *contains* a strong passage; the strongest passage is
  the evidence the user would follow first. The max preserves the
  retriever's ordering guarantee (the overall best chunk is in group #1).
- A mean would reorder groups by passages that were never the reason the
  file matched, and would penalise a file whose one exact passage is
  surrounded by tangential ones — exactly the file a search user wants
  first. It also depends on how many chunks of the file happen to fall
  inside the retrieval depth, making scores unstable as depth changes.
- The max is a *presentation* score, not a re-ranking claim: it does not
  say the whole file is equally relevant. The expanded view shows every
  passage's own score, and the passage count makes breadth visible.

Known limitation: a single high-scoring passage can outrank a file with
many moderately relevant passages. Acceptable for a first page of
results; a future reranker (or a mean-of-top-2 variant) can be evaluated
against the evaluation set — see the roadmap in `../README.md`.

## Ordering

- Groups: by group score (descending).
- Chunks inside a group: by `chunk_index` (document / reading order),
  not by score — the expanded view is navigation through one file.

## Page ranges without re-ingestion

The Qdrant payload stores `page` = the chunk's *first* page only, but
`chunk_markdown` retains the `## Page N` headers of every page the chunk
spans. `search.py` derives `page`/`page_end` from those headers at search
time (fallback: payload `page`). The same already holds for media, whose
`start`/`end` are the chunk's real time range.

## Token budget (summary context 32k)

The summary server runs with `--ctx-size 32768`
(`model-servers/start-summary.sh`). Measured on the 98-file corpus:
~202 words/chunk → 50 chunks ≈ 13.6k estimated tokens (1.35 tokens/word);
worst case (all 350-word chunks) ≈ 24.5k — both fit. A safety guard
(`_fit_summary_budget`, 28k estimate) drops the lowest-score
non-essential chunks only if chunk sizes ever grow beyond that.

## Per-group summaries (implemented, on expand)

`POST /api/search/group-summary` re-retrieves the 15 most relevant chunks
of the one file for the original query and summarises them with a scoped
prompt (2–4 sentences, this file only). The frontend generates it lazily
on first expand and caches it for the rest of the search — not upfront,
because the summary server runs `--parallel 1`.

## Citation chips

Citations in summary text (`[bestandsnaam, p. N–M]`, also `;`-joined
multi-citations) are parsed client-side (`CitationText.jsx`) and rendered
as rounded chips instead of plain bracketed text; clicking one scrolls
to and expands the matching file-group.
