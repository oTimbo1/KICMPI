"""Job state manager — background ingestion jobs with cancellation and isolation.

Each file upload spawns one **job** (``job_id == doc_id``). The job tracks
its stage, progress, any error, and whether it has been cancelled by the user.
The background ingestion thread checks for cancellation and rolls back cleanly.

Persistence: the same ``docs.json`` file used by ``state.py`` — the job
object extends the document manifest entry so both share a single source of
truth. All mutations are thread-safe.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from .config import env

_job_lock = threading.Lock()

_JOB_STATUSES = (
    "queued", "running", "cancelling", "cancelled",
    "error", "stored",
)

#: Progress bands per type — used by the frontend to build the step list.
JOB_STEPS = {
    "pdf": [
        {"key": "parsing", "label": "Lezen"},
        {"key": "chunking", "label": "Chunken"},
        {"key": "embedding", "label": "Embedden"},
        {"key": "stored", "label": "Opgeslagen"},
    ],
    "image": [
        {"key": "parsing", "label": "Lezen"},
        {"key": "chunking", "label": "Chunken"},
        {"key": "embedding", "label": "Embedden"},
        {"key": "stored", "label": "Opgeslagen"},
    ],
    "text": [
        {"key": "parsing", "label": "Lezen"},
        {"key": "chunking", "label": "Chunken"},
        {"key": "embedding", "label": "Embedden"},
        {"key": "stored", "label": "Opgeslagen"},
    ],
    "audio": [
        {"key": "parsing", "label": "Extraheren"},
        {"key": "transcribing", "label": "Transcriptie"},
        {"key": "chunking", "label": "Chunken"},
        {"key": "embedding", "label": "Embedden"},
        {"key": "stored", "label": "Opgeslagen"},
    ],
    "video": [
        {"key": "parsing", "label": "Media prep"},
        {"key": "transcribing", "label": "Transcriptie"},
        {"key": "describing", "label": "Beschrijven"},
        {"key": "merging", "label": "Merge"},
        {"key": "chunking", "label": "Chunken"},
        {"key": "embedding", "label": "Embedden"},
        {"key": "stored", "label": "Opgeslagen"},
    ],
}


# ── persistence helpers ──────────────────────────────────────────────────────

def _path() -> Path:
    return Path(env.uploads_dir) / "jobs.json"


def _ensure() -> None:
    Path(env.uploads_dir).mkdir(parents=True, exist_ok=True)


def _read() -> dict[str, dict[str, Any]]:
    p = _path()
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write(jobs: dict[str, dict[str, Any]]) -> None:
    _ensure()
    tmp = _path().with_name("jobs.json.tmp")
    tmp.write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(_path())


def _job_entry(
    job_id: str,
    filename: str,
    doc_type: str = "pdf",
    language: str = "nl",
    ext: str = ".pdf",
) -> dict[str, Any]:
    """Create a new job manifest entry."""
    return {
        "job_id": job_id,
        "filename": filename,
        "type": doc_type,
        "ext": ext,
        "language": language,
        "detail": None,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "queued",
        "stage": "queued",
        "progress": 0,
        "chunks": 0,
        "error": None,
        "cancelled": False,
    }


# ── public API ───────────────────────────────────────────────────────────────

def create(
    job_id: str,
    filename: str,
    doc_type: str = "pdf",
    language: str = "nl",
    ext: str = ".pdf",
) -> dict[str, Any]:
    """Create a new job in queued state."""
    entry = _job_entry(job_id, filename, doc_type=doc_type, language=language, ext=ext)
    with _job_lock:
        jobs = _read()
        jobs[job_id] = entry
        _write(jobs)
    return entry


def get(job_id: str) -> Optional[dict[str, Any]]:
    """Get job by ID, or None if it doesn't exist."""
    with _job_lock:
        return _read().get(job_id)


def update(job_id: str, **fields: Any) -> None:
    """Update job fields. Only updates fields that are not None."""
    with _job_lock:
        jobs = _read()
        if job_id not in jobs:
            return
        for key, value in fields.items():
            if value is not None:
                jobs[job_id][key] = value
        _write(jobs)


def cancel(job_id: str) -> bool:
    """Mark a job as cancelling. Returns True if the job existed and was
    not already in a terminal state (stored/cancelled/error)."""
    with _job_lock:
        jobs = _read()
        if job_id not in jobs:
            return False
        entry = jobs[job_id]
        # Only cancel if the job is still running or queued
        if entry["status"] in ("stored", "cancelled", "error"):
            return False
        entry["status"] = "cancelling"
        entry["cancelled"] = True
        _write(jobs)
        return True


def is_cancelled(job_id: str) -> bool:
    """Check if a job is in cancelling or cancelled state."""
    with _job_lock:
        jobs = _read()
        entry = jobs.get(job_id)
        if not entry:
            return False
        return entry.get("cancelled", False) or entry.get("status") == "cancelled"


def _mark_terminal(job_id: str, status: str, chunks: int = 0, error: Optional[str] = None) -> None:
    """Transition to a terminal state. Internal."""
    with _job_lock:
        jobs = _read()
        if job_id not in jobs:
            return
        jobs[job_id].update({
            "status": status,
            "stage": status,
            "progress": 100 if status == "stored" else 0,
            "chunks": chunks,
            "error": error,
        })
        _write(jobs)


def store_success(job_id: str, chunks: int) -> None:
    """Mark a job as successfully stored (terminal state)."""
    _mark_terminal(job_id, "stored", chunks=chunks)


def reset_for_reprocess(job_id: str) -> None:
    """Reset a terminal job to ``queued`` so ingestion can be re-run from the
    stored original (``POST /documents/{id}/reprocess``). Clears error/detail/
    cancelled — ``update()`` cannot, because it skips ``None`` values."""
    with _job_lock:
        jobs = _read()
        if job_id not in jobs:
            return
        jobs[job_id].update({
            "status": "queued",
            "stage": "queued",
            "progress": 0,
            "chunks": 0,
            "error": None,
            "detail": None,
            "cancelled": False,
        })
        _write(jobs)


def store_error(job_id: str, error: str) -> None:
    """Mark a job as errored (terminal state)."""
    _mark_terminal(job_id, "error", error=error)


def remove(job_id: str) -> bool:
    """Remove a job from the manifest. Returns True if it existed."""
    with _job_lock:
        jobs = _read()
        if jobs.pop(job_id, None) is None:
            return False
        _write(jobs)
        return True


def list_all() -> list[dict[str, Any]]:
    """List all jobs, sorted by creation time descending."""
    with _job_lock:
        jobs = _read()
    return sorted(jobs.values(), key=lambda d: d.get("created_at", ""), reverse=True)


def count_by_status() -> dict[str, int]:
    """Count jobs grouped by status."""
    with _job_lock:
        jobs = _read()
    counts: dict[str, int] = {}
    for j in jobs.values():
        s = j.get("status", "unknown")
        counts[s] = counts.get(s, 0) + 1
    return counts


# ── alias for backward compatibility with state.py ───────────────────────────
# These wrap the old state functions so existing code keeps working.

create_doc = create
get_doc = get
update_doc = update
remove_doc = remove
list_all_docs = list_all
