"""Jobs management: list, cancel, and monitor background ingestion jobs.

``GET  /jobs``      — list all jobs (same format as documents endpoint,
                       but includes ``cancelled`` flag and richer status).
``POST /jobs/{id}/cancel`` — cancel a running/queued job. The ingestion thread
                               checks for cancellation and rolls back
                               (discards isolated chunks, never commits).
``DELETE /jobs/{id}`` — fully remove a job entry (after it has completed,
                         either stored or error). The underlying files on disk
                         and Qdrant data are also cleaned up.

This endpoint is a **safety net**: the trash button in the Documents tab now
calls ``POST /jobs/{id}/cancel`` instead of deleting immediately. Cancellation
is graceful — the background thread finishes the current step, then stops and
discards any isolated chunks.
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .. import job, store
from .documents import remove_doc_files

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[dict])
def list_jobs():
    """List all jobs, sorted by creation time descending."""
    return job.list_all()


@router.post("/{job_id}/cancel", response_model=dict)
def cancel_job(job_id: str):
    """Cancel an in-progress job.

    The background ingestion thread will detect the cancellation at the next
    checkpoint and roll back: discards any isolated chunks from Qdrant, never
    commits to the corpus.
    """
    if not job.get(job_id):
        raise HTTPException(status_code=404, detail="Taak niet gevonden.")

    if job.cancel(job_id):
        # The background thread will pick up the cancellation.
        # Update status immediately for the UI.
        job.update(job_id, status="cancelling")
        return {"ok": True, "job_id": job_id, "status": "cancelling"}

    # Job already in a terminal state
    entry = job.get(job_id)
    return {"ok": True, "job_id": job_id, "status": entry["status"], "message": "Job was al gestopt"}


@router.delete("/{job_id}", response_model=dict)
def remove_job(job_id: str):
    """Remove a job from the manifest and clean up all associated data.

    This is a hard delete — it removes the manifest entry, the original file,
    the markdown file, the work directory, and all Qdrant data (both main and
    isolation collections).
    """
    entry = job.get(job_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Taak niet gevonden.")

    # Clean up Qdrant (both main and isolation collections)
    try:
        store.delete_by_doc(job_id)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Vectoren konden niet worden verwijderd: {e}"
        ) from e

    # Remove the files kept on disk (original, translated Markdown, work dir)
    remove_doc_files(job_id, entry)

    # Remove the job from the manifest
    job.remove(job_id)
    return {"ok": True, "job_id": job_id}
