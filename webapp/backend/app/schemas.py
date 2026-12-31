"""Pydantic request/response models for the REST API (all under /api)."""
from __future__ import annotations

from typing import Optional

from pydantic import AliasChoices, BaseModel, Field


# ── Documents / Jobs ─────────────────────────────────────────────────────────

class DocumentOut(BaseModel):
    job_id: str
    filename: str
    type: str = "pdf"  # pdf | video | audio | image | text
    language: str = "nl"  # nl | en | de | fr (audio/video lane + header)
    detail: Optional[str] = None  # Dutch one-line progress line (e.g. "frames: 34/72")
    # ISO 8601 (UTC). Job entries name this field ``created_at`` (job.py) while
    # the legacy docs.json manifest used ``uploaded_at`` (state.py) — accept both.
    uploaded_at: str = Field(default="", validation_alias=AliasChoices("created_at", "uploaded_at"))
    status: str  # queued | running | cancelling | cancelled | error | stored
    stage: str
    progress: int = Field(ge=0, le=100)
    chunks: int = 0
    error: Optional[str] = None

    model_config = {"populate_by_name": True}


class JobOut(DocumentOut):
    ext: str = ".pdf"
    cancelled: bool = False
    created_at: str = ""


class UploadOut(BaseModel):
    job_id: str
    filename: str
    status: str = "queued"


# ── Search ────────────────────────────────────────────────────────────────────

class SearchRequest(BaseModel):
    # Retrieval depth is fixed server-side (routers/search.py:
    # RETRIEVAL_DEPTH / MAX_GROUPS) — the Zoeken page has no top-k choice.
    query: str = Field(min_length=1)
    doc_id: Optional[str] = None


class ChunkOut(BaseModel):
    """One retrieved chunk, *location only* — chunk text is never returned
    to the frontend (see routers/search.py). ``page``/``page_end`` bracket
    the pages the chunk spans; ``start``/``end`` are seconds (video/audio).
    """

    chunk_id: str
    chunk_index: int = 0  # position in the original file (document order)
    page: Optional[int] = None
    page_end: Optional[int] = None
    start: Optional[int] = None  # seconds — video/audio
    end: Optional[int] = None  # seconds — video/audio
    score: float


class GroupOut(BaseModel):
    """One search result: all retrieved chunks of one original file.

    ``score`` is the max chunk score in the group (see
    docs/SEARCH_GROUPING.md for the argumentation).
    """

    doc_id: str
    source: str
    title: str
    type: str = "pdf"  # pdf | video | audio | image | text
    score: float
    chunk_count: int
    chunks: list[ChunkOut]


class SummaryOut(BaseModel):
    status: str  # ok | unconfigured | error:<msg>
    model: Optional[str] = None
    text: Optional[str] = None  # only when status == "ok"


class SearchResponse(BaseModel):
    query: str
    groups: list[GroupOut]
    retrieved_chunks: int  # chunks retrieved before grouping / MAX_GROUPS cap
    summary: SummaryOut
    took_ms: int


class GroupSummaryRequest(BaseModel):
    """Per-file summary, generated lazily when a search result is expanded."""

    query: str = Field(min_length=1)
    doc_id: str = Field(min_length=1)


class GroupSummaryResponse(BaseModel):
    doc_id: str
    summary: SummaryOut
    took_ms: int


# ── Status / probes ───────────────────────────────────────────────────────────

class EndpointStatus(BaseModel):
    ok: bool
    url: str = ""
    latency_ms: Optional[int] = None
    reason: Optional[str] = None


class StatusResponse(BaseModel):
    app: str = "ok"
    mock_mode: bool
    qdrant: EndpointStatus
    embedding: EndpointStatus
    summary: EndpointStatus
    vlm: EndpointStatus
    asr: EndpointStatus
    # Browser-reachable URL of the Qdrant dashboard ("" = let the frontend
    # derive it from the app's own host + port 6333). The header's Qdrant
    # status dot links here in a new tab.
    qdrant_dashboard_url: str = ""


class ProbeRequest(BaseModel):
    url: str


class ProbeResult(BaseModel):
    ok: bool
    url: str
    latency_ms: Optional[int] = None
    reason: Optional[str] = None
    models: Optional[list[str]] = None


# ── Settings ──────────────────────────────────────────────────────────────────

class SettingsOut(BaseModel):
    embedding_url: str
    embedding_model: str
    summary_url: str
    summary_model: str
    vlm_url: str
    vlm_model: str
    asr_url: str
    asr_model: str
    embed_mock: bool
    qdrant_dashboard_url: str = ""


class SettingsUpdate(BaseModel):
    """Partial update — omitted/None keys keep (or reset to) their current value.

    ``None`` explicitly resets a key to its environment default.
    """

    embedding_url: Optional[str] = None
    embedding_model: Optional[str] = None
    summary_url: Optional[str] = None
    summary_model: Optional[str] = None
    vlm_url: Optional[str] = None
    vlm_model: Optional[str] = None
    asr_url: Optional[str] = None
    asr_model: Optional[str] = None
    embed_mock: Optional[bool] = None
    qdrant_dashboard_url: Optional[str] = None
