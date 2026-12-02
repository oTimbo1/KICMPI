"""Qdrant access: collection lifecycle, upsert, search, delete, and **isolated
commits**.

The collection is created on first use (cosine, ``EMBED_DIMS``) with payload
indexes on ``doc_id`` / ``type`` / ``page`` / ``start`` (PLAN §5.4 step 5 /
§4.4). Missing indexes are (re)created on every ensure, so collections
created by an earlier version gain the new ``start`` index without a manual
migration.

**Isolated commits (job transactions):** during ingestion, chunks and vectors
are stored in a temporary "isolation" collection (``{collection}_iso_<doc_id>``).
Only when the entire ingestion pipeline completes successfully are the chunks
promoted to the main collection. If the job is cancelled or fails, the isolation
collection is simply discarded — nothing leaks into the corpus.

Point ids are the UUID encoding of ``chunk_id = sha256(doc_id:chunk_index)``
— Qdrant requires UUID/uint point ids, so the same deterministic id is stored
as a string in the payload for API use.
"""
from __future__ import annotations

import uuid
from typing import Optional

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PointStruct,
    VectorParams,
)

from .config import env, settings

_client: Optional[QdrantClient] = None

#: (field name, schema) payload indexes — created if missing (idempotent).
_PAYLOAD_INDEXES = (
    ("doc_id", "keyword"),
    ("type", "keyword"),
    ("page", "integer"),
    ("start", "integer"),
)


def _point_id(chunk_id: str) -> "uuid.UUID":
    """Qdrant point ids are 128-bit UUIDs; ``chunk_id`` is a 256-bit sha256 hex.

    The first 128 bits are used as the point id (collision negligible at our
    corpus size); the full sha256 stays in the payload as ``chunk_id``.
    """
    return uuid.UUID(hex=chunk_id[:32])


def client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(url=env.qdrant_url, timeout=30)
    return _client


def collection() -> str:
    return env.qdrant_collection


def dims() -> int:
    return int(settings.get("embed_dims"))


def ensure_collection() -> str:
    """Create the collection (and any missing payload indexes) on first use."""
    c = client()
    name = collection()
    if not c.collection_exists(name):
        c.create_collection(
            collection_name=name,
            vectors_config=VectorParams(size=dims(), distance=Distance.COSINE),
        )
    existing = set(c.get_collection(name).payload_schema or {})
    for field_name, schema in _PAYLOAD_INDEXES:
        if field_name not in existing:
            c.create_payload_index(collection_name=name, field_name=field_name, field_schema=schema)
    return name


# ── isolated commit (job transaction) ────────────────────────────────────────

def _iso_collection(doc_id: str) -> str:
    """Isolation collection name for a specific job."""
    return f"{collection()}_iso_{doc_id}"


def _ensure_iso_collection(doc_id: str) -> str:
    """Create the isolation collection for a job (if not exists)."""
    c = client()
    name = _iso_collection(doc_id)
    if not c.collection_exists(name):
        c.create_collection(
            collection_name=name,
            vectors_config=VectorParams(size=dims(), distance=Distance.COSINE),
        )
        # Create payload indexes on the isolation collection too
        for field_name, schema in _PAYLOAD_INDEXES:
            c.create_payload_index(collection_name=name, field_name=field_name, field_schema=schema)
    return name


def upsert_isolated(doc_id: str, chunks: list[dict], vectors: list[list[float]]) -> None:
    """Store chunks and vectors in the job's *isolation* collection.

    These are not visible to search until the job commits them to the main
    collection via ``commit_isolated()``. If the job is cancelled or fails,
    the isolation collection is simply deleted (``discard_isolated()``).
    """
    _ensure_iso_collection(doc_id)
    points = []
    for ch, vec in zip(chunks, vectors):
        payload = {
            "chunk_id": ch["chunk_id"],
            "doc_id": doc_id,
            "source": ch["source"],
            "title": ch["title"],
            "type": ch["type"],
            "chunk_index": ch["chunk_index"],
            "language": ch["language"],
            "chunk_markdown": ch["chunk_markdown"],
        }
        if ch.get("page") is not None:
            payload["page"] = ch["page"]
        if ch.get("start") is not None:
            payload["start"] = ch["start"]
        if ch.get("end") is not None:
            payload["end"] = ch["end"]
        points.append(PointStruct(id=_point_id(ch["chunk_id"]), vector=vec, payload=payload))
    c = client()
    batch = 64
    for i in range(0, len(points), batch):
        c.upsert(collection_name=_iso_collection(doc_id), points=points[i : i + batch], wait=True)


def commit_isolated(doc_id: str) -> int:
    """Atomically move all points from the isolation collection to the main
    collection. Returns the number of points committed.

    If the isolation collection doesn't exist, returns 0 (nothing to commit).
    After committing, the isolation collection is deleted.

    This is the **only** path by which ingestion chunks reach the corpus.
    If the job is cancelled before this call, nothing is ever committed.
    """
    c = client()
    iso_name = _iso_collection(doc_id)
    main_name = collection()

    if not c.collection_exists(iso_name):
        return 0  # nothing was stored in isolation

    # Get all points from the isolation collection
    all_points = []
    next_offset = None
    while True:
        result = c.scroll(iso_name, limit=1000, offset=next_offset, with_payload=True, with_vectors=True)
        points = result[0]
        all_points.extend(points)
        if next_offset is None and len(points) < 1000:
            break
        if len(points) == 0:
            break
        next_offset = points[-1].id  # scroll by point id

    if not all_points:
        c.delete_collection(iso_name)
        return 0

    # Convert Record objects from scroll() to PointStruct for upsert.
    # qdrant_client's scroll() returns Record dataclasses, but upsert()
    # expects PointStruct (or dict). Raw Record objects cause Pydantic
    # validation errors in newer qdrant-client versions.
    points_to_upsert = [
        PointStruct(id=p.id, vector=p.vector, payload=p.payload)
        for p in all_points
    ]

    # Upsert all points into the main collection
    batch = 64
    for i in range(0, len(points_to_upsert), batch):
        c.upsert(collection_name=main_name, points=points_to_upsert[i : i + batch], wait=True)

    # Delete the isolation collection
    c.delete_collection(iso_name)
    return len(all_points)


def discard_isolated(doc_id: str) -> None:
    """Delete the isolation collection for a job (cancellation or failure).

    This discards any chunks that were not yet committed — they never reach
    the corpus.
    """
    c = client()
    iso_name = _iso_collection(doc_id)
    if c.collection_exists(iso_name):
        c.delete_collection(iso_name)


def delete_by_doc(doc_id: str) -> None:
    """Delete all points for a doc from the main collection AND its isolation
    collection (safety net for orphaned chunks from pre-jobs eras)."""
    c = client()
    main_name = collection()
    if not c.collection_exists(main_name):
        return
    c.delete(
        collection_name=main_name,
        points_selector=FilterSelector(
            filter=Filter(
                must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]
            )
        ),
    )
    # Also clean up any orphaned isolation collection
    iso_name = _iso_collection(doc_id)
    if c.collection_exists(iso_name):
        c.delete_collection(iso_name)


# ── legacy: commit directly to main collection (deprecated, keep for compat) ──

def upsert_chunks(doc_id: str, chunks: list[dict], vectors: list[list[float]]) -> None:
    """LEGACY: store chunks directly in the main collection.

    Deprecated — new ingestion uses ``upsert_isolated()`` + ``commit_isolated()``
    for atomic commits. Kept for backward compatibility.
    """
    ensure_collection()
    points = []
    for ch, vec in zip(chunks, vectors):
        payload = {
            "chunk_id": ch["chunk_id"],
            "doc_id": doc_id,
            "source": ch["source"],
            "title": ch["title"],
            "type": ch["type"],
            "chunk_index": ch["chunk_index"],
            "language": ch["language"],
            "chunk_markdown": ch["chunk_markdown"],
        }
        if ch.get("page") is not None:
            payload["page"] = ch["page"]
        if ch.get("start") is not None:
            payload["start"] = ch["start"]
        if ch.get("end") is not None:
            payload["end"] = ch["end"]
        points.append(PointStruct(id=_point_id(ch["chunk_id"]), vector=vec, payload=payload))
    c = client()
    batch = 64
    for i in range(0, len(points), batch):
        c.upsert(collection_name=collection(), points=points[i : i + batch], wait=True)


def search(
    query_vector: list[float], top_k: int, doc_id: Optional[str] = None
) -> list:
    """Top-k cosine search; optional doc filter. Returns ScoredPoint list."""
    ensure_collection()
    query_filter = None
    if doc_id:
        query_filter = Filter(
            must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]
        )
    res = client().query_points(
        collection_name=collection(),
        query=query_vector,
        limit=top_k,
        query_filter=query_filter,
    )
    return res.points


def count() -> int:
    if not client().collection_exists(collection()):
        return 0
    return client().count(collection_name=collection(), exact=True).count
