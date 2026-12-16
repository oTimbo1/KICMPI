"""Documents & Jobs: upload, list, get, cancel, delete, original-file download + background
ingestion.

Upload pipeline per type:
    validate (extension + magic bytes + ffprobe for media) → save to volume
    → job entry (type + language) → background ingestion (P2+ converters)

Per-type upload limits: PDF 100 MB · image 100 MB · audio 512 MB ·
video 5120 MB · text 25 MB. Oversize → 413, unknown/invalid type → 415, both
with Dutch messages.

**Job transactions (v3):** ingestion uses isolated Qdrant collections
(`{collection}_iso_<doc_id>`) so chunks are never visible to search until the
entire pipeline completes. The ``commit_isolated()`` call is the only path
into the corpus. If the job is cancelled, ``discard_isolated()`` removes the
temp data — nothing leaks.

The original file is kept on the uploads volume as ``{doc_id}{ext}`` and served
back through ``GET /{doc_id}/file`` (inline — the browser plays video/audio,
shows images, renders PDFs). The translated Markdown (``{doc_id}.md`` — the
complete pre-chunking content, written right after conversion) is served
through ``GET /{doc_id}/markdown`` (download) and bulk-exported as one zip
through ``GET /markdown-all`` (with a manifest.json) — the feature side of the
supervised classification dataset.
"""
from __future__ import annotations

import io
import json
import re
import shutil
import subprocess
import threading
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response

from .. import job, store
from ..config import (
    TYPE_EXTENSIONS,
    allowed_language,
    env,
    upload_limit_mb,
)
from ..pipeline.chunking import chunk_markdown
from ..pipeline.embedding import embed
from ..pipeline.media import (
    build_scenes,
    extract_audio_16k,
    pick_scene_frames,
    probe,
    split_wav_windows,
)
from ..pipeline.merge import build_audio_markdown, build_video_markdown
from ..pipeline.pdf import extract_markdown
from ..pipeline.image import build_image_markdown
from ..pipeline.text import build_text_markdown
from ..pipeline.asr import transcribe
from ..pipeline.vlm import describe_image
from ..pipeline.prompts import FRAME_PROMPT
from ..schemas import JobOut, UploadOut

router = APIRouter(prefix="/documents", tags=["documents"])

CHUNK = 1024 * 1024  # read uploads in 1 MB pieces (enforce the limit early)

#: extension → (doc_type, human-readable Dutch type name)
_EXT_TYPE: dict[str, tuple[str, str]] = {}
for _t, _exts in TYPE_EXTENSIONS.items():
    for _e in _exts:
        _EXT_TYPE[_e] = (_t, {"pdf": "PDF", "video": "video", "image": "afbeelding",
                             "audio": "audio", "text": "tekst"}[_t])

_MEDIA_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".bmp": "image/bmp", ".gif": "image/gif",
    ".tiff": "image/tiff", ".tif": "image/tiff",
    ".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/quicktime",
    ".mkv": "video/x-matroska", ".webm": "video/webm", ".avi": "video/x-msvideo",
    ".wav": "audio/wav", ".mp3": "audio/mpeg", ".m4a": "audio/mp4",
    ".ogg": "audio/ogg", ".flac": "audio/flac",
    ".txt": "text/plain", ".md": "text/markdown",
}


def _uploads_dir() -> Path:
    d = Path(env.uploads_dir)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _ext_of(filename: str) -> str:
    return Path(filename).suffix.lower()


def _magic_ok(ext: str, header: bytes) -> bool:
    """First-pass magic-byte sanity check for the given extension."""
    if ext == ".pdf":
        return header.startswith(b"%PDF-")
    if ext in (".png",):
        return header.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in (".jpg", ".jpeg"):
        return header.startswith(b"\xff\xd8\xff")
    if ext == ".gif":
        return header.startswith((b"GIF87a", b"GIF89a"))
    if ext == ".bmp":
        return header.startswith(b"BM")
    if ext in (".tiff", ".tif"):
        return header.startswith((b"II*\x00", b"MM\x00*"))
    if ext == ".webp":
        return len(header) >= 12 and header.startswith(b"RIFF") and header[8:12] == b"WEBP"
    if ext == ".wav":
        return len(header) >= 12 and header.startswith(b"RIFF") and header[8:12] == b"WAVE"
    if ext == ".flac":
        return header.startswith(b"fLaC")
    if ext == ".ogg":
        return header.startswith(b"OggS")
    if ext == ".mp3":
        return header.startswith(b"ID3") or (len(header) >= 2 and header[0] == 0xFF and (header[1] & 0xE0) == 0xE0)
    if ext == ".avi":
        return len(header) >= 12 and header.startswith(b"RIFF") and header[8:12] == b"AVI "
    if ext in (".mkv", ".webm"):
        return header.startswith(b"\x1a\x45\xdf\xa3")
    if ext in (".mp4", ".mov", ".m4v", ".m4a"):
        return len(header) >= 12 and header[4:8] == b"ftyp"
    # text files: no magic bytes (decoded instead, see _text_ok)
    return True


def _ffprobe_ok(path: Path) -> bool:
    """ffprobe must succeed and report at least one stream — the authoritative
    check for media files (extension + magic bytes are only a first pass)."""
    try:
        out = subprocess.run(
            [
                "ffprobe", "-v", "error", "-print_format", "json",
                "-show_format", "-show_streams", str(path),
            ],
            capture_output=True, text=True, timeout=120,
        )
        if out.returncode != 0:
            return False
        info = json.loads(out.stdout)
        return bool(info.get("streams"))
    except Exception:
        return False


def _text_ok(path: Path) -> bool:
    """Text files must decode (UTF-8 preferred, latin-1 fallback)."""
    try:
        raw = path.read_bytes()
        try:
            raw.decode("utf-8")
            return True
        except UnicodeDecodeError:
            raw.decode("latin-1")
            return True
    except Exception:
        return False


def _markdown_name(filename: str) -> str:
    """The translated-Markdown download name: the original upload filename
    with its extension swapped for ``.md`` (inner dots are kept — e.g.
    ``…_123atex.eu_-_waterstof.pdf`` → ``…_123atex.eu_-_waterstof.md``)."""
    stem, dot, ext = filename.rpartition(".")
    return f"{stem}{dot}md" if dot and stem else f"{filename}.md"


def remove_doc_files(job_id: str, entry: dict) -> None:
    """Remove everything kept on disk for a job: the original file, its
    translated Markdown (``{job_id}.md``) and the per-doc work dir
    (extracted WAV / frames). Used by both delete endpoints."""
    d = _uploads_dir()
    ext = entry.get("ext", ".pdf")
    for p in (d / f"{job_id}{ext}", d / f"{job_id}.md"):
        p.unlink(missing_ok=True)
    work = d / f"{job_id}_work"
    if work.exists():
        shutil.rmtree(work, ignore_errors=True)


@router.post("", response_model=UploadOut)
async def upload_document(
    file: UploadFile = File(...),
    language: str = Form(env.asr_lang),
):
    filename = Path(file.filename or "onbekend").name
    ext = _ext_of(filename)

    # 1. extension allow-list (unknown type → 415)
    if ext not in _EXT_TYPE:
        raise HTTPException(
            status_code=415,
            detail="Onbekend bestandstype — toegestaan: PDF, video (mp4/mov/mkv/webm/m4v/avi), "
            "audio (wav/mp3/m4a/ogg/flac), afbeelding (png/jpg/jpeg/webp/bmp/gif/tiff) en tekst (txt/md).",
        )
    doc_type, type_name = _EXT_TYPE[ext]

    # 2. language (per-upload; audio lane + canonical header)
    lang = allowed_language(language)
    if lang is None:
        raise HTTPException(
            status_code=400,
            detail="Ongeldige taal — kies nl, en, de of fr.",
        )

    # 3. stream to the volume with the per-type limit enforced (oversize → 413)
    d = _uploads_dir()
    doc_id = uuid.uuid4().hex
    target = d / f"{doc_id}{ext}"
    max_bytes = upload_limit_mb(doc_type) * 1024 * 1024
    size = 0
    try:
        with open(target, "wb") as out:
            while part := await file.read(CHUNK):
                size += len(part)
                if size > max_bytes:
                    raise HTTPException(
                        status_code=413,
                        detail=f"Bestand is te groot (maximaal {upload_limit_mb(doc_type)} MB voor {type_name}-bestanden).",
                    )
                out.write(part)
    except Exception:
        target.unlink(missing_ok=True)
        raise

    if size == 0:
        target.unlink(missing_ok=True)
        raise HTTPException(status_code=415, detail="Het bestand is leeg.")

    # 4. content validation (magic bytes first, ffprobe for media, decode for text)
    with open(target, "rb") as f:
        header = f.read(64)
    if not _magic_ok(ext, header):
        target.unlink(missing_ok=True)
        raise HTTPException(
            status_code=415,
            detail=f"Dit is geen geldig {type_name}-bestand (bestandskop past niet bij .{ext[1:]}).",
        )
    if doc_type in ("video", "audio") and not _ffprobe_ok(target):
        target.unlink(missing_ok=True)
        raise HTTPException(
            status_code=415,
            detail=f"Dit is geen geldig {type_name}-bestand (ffprobe kon het niet lezen).",
        )
    if doc_type == "text" and not _text_ok(target):
        target.unlink(missing_ok=True)
        raise HTTPException(status_code=415, detail="Dit is geen leesbaar tekstbestand.")

    # 5. job entry + background ingestion
    job.create(doc_id, filename, doc_type=doc_type, language=lang, ext=ext)
    threading.Thread(target=_ingest, args=(doc_id, filename, doc_type, lang, ext), daemon=True).start()
    return UploadOut(job_id=doc_id, filename=filename, status="queued")


@router.get("", response_model=list[JobOut])
def list_documents():
    return [JobOut(**entry) for entry in job.list_all()]


@router.get("/markdown-all")
def export_all_markdowns():
    """Download every translated Markdown as one zip — the dataset-collection
    shortcut for the classification-tagging workflow: one call, no container
    access needed (``curl -O http://<app-host>:8090/api/documents/markdown-all``).

    Contains every job whose Markdown conversion completed (including failed
    jobs that got that far), named after the original file (``.md``; re-uploads
    of the same file get a ``-2``/``-3``… suffix). ``manifest.json`` inside the
    zip maps each entry back to its job (id, filename, status, chunks,
    created_at) so the dataset can be joined with the tags.

    NOTE: declared before ``/{job_id}`` on purpose — FastAPI matches routes in
    registration order, so ``/markdown-all`` must win over the id pattern.
    """
    used: dict[str, int] = {}
    manifest: list[dict] = []
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for entry in job.list_all():
            p = _uploads_dir() / f"{entry['job_id']}.md"
            if not p.exists():
                continue
            name = _markdown_name(entry["filename"])
            stem, dot, ext = name.rpartition(".")
            candidate, n = name, 1
            while candidate.lower() in used:
                n += 1
                candidate = f"{stem}-{n}{dot}{ext}"
            used[candidate.lower()] = True
            zf.writestr(candidate, p.read_bytes())
            manifest.append({
                "job_id": entry["job_id"],
                "filename": entry["filename"],
                "markdown_file": candidate,
                "status": entry.get("status"),
                "chunks": entry.get("chunks", 0),
                "created_at": entry.get("created_at"),
            })
        zf.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return Response(
        content=buf.getvalue(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="kicmpi-markdown-{stamp}.zip"'},
    )


@router.get("/{job_id}", response_model=JobOut)
def get_document(job_id: str):
    entry = job.get(job_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")
    return JobOut(**entry)


@router.get("/{job_id}/file")
def get_document_file(job_id: str):
    """Serve the original uploaded file (any v2 type), inline.

    ``Content-Disposition: inline`` so the browser's own viewer shows it
    (open in a new tab from the UI): video/audio play, images display,
    PDFs render, text displays.
    """
    if not re.fullmatch(r"[0-9a-f]{32}", job_id):
        raise HTTPException(status_code=400, detail="Ongeldig document-id.")
    entry = job.get(job_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")
    ext = entry.get("ext", ".pdf")
    p = _uploads_dir() / f"{job_id}{ext}"
    if not p.exists():
        raise HTTPException(status_code=410, detail="Het originele bestand is niet (meer) beschikbaar.")
    return FileResponse(
        p,
        media_type=_MEDIA_TYPES.get(ext, "application/octet-stream"),
        filename=entry["filename"],
        content_disposition_type="inline",
    )


@router.get("/{job_id}/markdown")
def get_document_markdown(job_id: str):
    """Serve the document's translated Markdown — the complete pre-chunking
    KicMPi-format content (``{job_id}.md`` on the uploads volume), i.e. the
    dataset 'feature' file. Served as an attachment named after the original
    file (``.md``); the frontend overlay fetches the text from here."""
    if not re.fullmatch(r"[0-9a-f]{32}", job_id):
        raise HTTPException(status_code=400, detail="Ongeldig document-id.")
    entry = job.get(job_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")
    p = _uploads_dir() / f"{job_id}.md"
    if not p.exists():
        raise HTTPException(
            status_code=410, detail="De vertaalde markdown is niet (meer) beschikbaar."
        )
    return FileResponse(
        p,
        media_type="text/markdown",
        filename=_markdown_name(entry["filename"]),
        content_disposition_type="attachment",
    )


@router.post("/{job_id}/cancel", response_model=dict)
def cancel_document(job_id: str):
    """Cancel an in-progress ingestion job.

    The background thread will detect the cancellation at its next checkpoint
    and roll back cleanly: discards any isolated chunks from Qdrant, never
    commits to the corpus. The job entry remains in the manifest with status
    "cancelled" so the user can see what happened.
    """
    entry = job.get(job_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")

    # If already in a terminal state, nothing to cancel
    if entry["status"] in ("stored", "cancelled", "error"):
        return {"ok": True, "job_id": job_id, "status": entry["status"], "message": "Taak is al gestopt"}

    if job.cancel(job_id):
        job.update(job_id, status="cancelling")
        return {"ok": True, "job_id": job_id, "status": "cancelling"}

    return {"ok": True, "job_id": job_id, "status": entry["status"], "message": "Taak is al gestopt"}


@router.post("/{job_id}/reprocess", response_model=dict)
def reprocess_document(job_id: str):
    """Re-run the full ingestion of a job from its stored original file.

    Used after pipeline changes (converter prompts, sanitizers, chunking) to
    refresh the corpus in place — the job keeps its id, filename and creation
    time; its previous vectors are removed first and the Markdown is rewritten
    by the current pipeline. Only allowed on terminal jobs (stored/error/
    cancelled) whose original is still on the volume.
    """
    entry = job.get(job_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")

    if entry.get("status") in ("queued", "running", "cancelling"):
        raise HTTPException(
            status_code=409, detail="Deze taak is momenteel bezig — probeer het later opnieuw."
        )

    ext = entry.get("ext", ".pdf")
    src = _uploads_dir() / f"{job_id}{ext}"
    if not src.exists():
        raise HTTPException(
            status_code=410, detail="Het originele bestand is niet (meer) beschikbaar."
        )

    # Remove the previous run's vectors (main + any leftover isolation
    # collection) before re-running, so stale chunks can't survive a shorter
    # re-conversion.
    try:
        store.delete_by_doc(job_id)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Vectors konden niet worden verwijderd: {e}"
        ) from e

    job.reset_for_reprocess(job_id)
    threading.Thread(
        target=_ingest,
        args=(job_id, entry["filename"], entry["type"], entry.get("language", "nl"), ext),
        daemon=True,
    ).start()
    return {"ok": True, "job_id": job_id, "status": "queued"}


@router.delete("/{job_id}", response_model=dict)
def delete_document(job_id: str):
    """Fully remove a job and all associated data.

    This is a hard delete — removes manifest entry, original file, markdown,
    work directory, and all Qdrant data (main collection + isolation collection
    for safety).
    """
    entry = job.get(job_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")

    # Cancel first if still running (safety net)
    if entry["status"] in ("queued", "running", "cancelling"):
        job.cancel(job_id)

    try:
        store.delete_by_doc(job_id)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Vectors konden niet worden verwijderd: {e}"
        ) from e

    # Remove the original file, the translated Markdown and the work dir
    remove_doc_files(job_id, entry)
    job.remove(job_id)
    return {"ok": True, "job_id": job_id}


# ── background ingestion ─────────────────────────────────────────────────────


def _work_dir(job_id: str) -> Path:
    return _uploads_dir() / f"{job_id}_work"


def _segment_dicts(segments: list) -> list[dict]:
    """Convert ASR Segment objects to plain dicts for the merge step."""
    return [{"start_s": s.start_s, "end_s": s.end_s, "text": s.text} for s in segments]


def _transcribe_long_wav(wav: Path, language: str, work_dir: Path,
                         job_id: str, p_from: int, p_to: int, stage: str = "transcribing") -> list[dict]:
    """Transcribe a long WAV in fixed 60 s windows (the ASR endpoint rejects
    very large single payloads — HTTP 413). Segment timestamps are offset by
    the window start. A single window failing = the endpoint is down — the
    ingestion fails honestly (§5.5)."""
    windows = split_wav_windows(wav, work_dir / "audio_windows", 60)
    segments: list[dict] = []
    for i, w in enumerate(windows):
        pct = p_from + int(i / max(len(windows), 1) * (p_to - p_from))
        if job.is_cancelled(job_id):
            raise RuntimeError("Ingestion is geannuleerd door de gebruiker.")
        job.update(job_id, status=stage, stage=stage, progress=pct,
                     detail=f"transcriptie… ({i + 1}/{len(windows)})")
        segs = _segment_dicts(transcribe(w["path"], language))
        for s in segs:
            s["start_s"] += w["start_s"]
            s["end_s"] += w["start_s"]
        segments.extend(segs)
    segments.sort(key=lambda s: s["start_s"])
    return segments


def _duration_s(src: Path) -> float:
    try:
        return float(probe(src)["duration_s"])
    except Exception:
        return 0.0


def _chunking_start(doc_type: str) -> int:
    return 75 if doc_type == "video" else (40 if doc_type == "audio" else 30)


def _chunking_end(doc_type: str) -> int:
    return 80 if doc_type == "video" else (45 if doc_type == "audio" else 35)


def _embedding_start(doc_type: str) -> int:
    return 80 if doc_type == "video" else (45 if doc_type == "audio" else 35)


def _embedding_end(doc_type: str) -> int:
    return 95 if doc_type == "video" else 90


def _describe_scenes(scenes: list[dict], src: Path, work_dir: Path, job_id: str,
                     p_from: int, p_to: int, src_width: int | None = None) -> list[dict]:
    """Visual-lane VLM calls with live detail ("scènes: x/y") and a per-scene
    failure note (a stuck scene must not kill the ingestion). If EVERY frame
    fails, the vision endpoint is down — the ingestion must fail (§5.5).

    Each scene is represented by one (static scene) or two (heterogeneous
    scene) frames — sampled at 50 % and 95 % of the scene; the returned list
    contains one visual entry per scene, each carrying the scene's own range
    and the description of its frame(s). One VLM call per frame.
    """
    total = len(scenes)
    # never upscale beyond the source resolution — the effective frame width
    # is min(source_width, frame_width) (plan-level frame-scale decision)
    width = min(int(env.frame_width), int(src_width)) if src_width else int(env.frame_width)
    out: list[dict] = []
    failed = 0
    total_frames = 0
    for i, sc in enumerate(scenes):
        if job.is_cancelled(job_id):
            raise RuntimeError("Ingestion is geannuleerd door de gebruiker.")
        try:
            frame_paths = pick_scene_frames(
                src, sc["start_s"], sc["end_s"], work_dir / "scenes", i, width
            )
        except Exception as e:
            # frame extraction failed — keep an honest placeholder and continue
            failed += 1
            out.append({
                "start_s": sc["start_s"],
                "end_s": sc["end_s"],
                "description": f"(beschrijving mislukt: {e})",
            })
            pct = p_from + int((i + 1) / max(total, 1) * (p_to - p_from))
            job.update(job_id, status="describing", stage="describing", progress=pct, detail=f"scènes: {i + 1}/{total}")
            continue
        total_frames += len(frame_paths)
        descriptions: list[str] = []
        for _, frame_path in frame_paths:
            if job.is_cancelled(job_id):
                raise RuntimeError("Ingestion is geannuleerd door de gebruiker.")
            try:
                description = describe_image(frame_path.read_bytes(), "image/jpeg", FRAME_PROMPT)
            except Exception as e:
                failed += 1
                description = f"(beschrijving mislukt: {e})"
            descriptions.append(description)
        out.append({
            "start_s": sc["start_s"],
            "end_s": sc["end_s"],
            "description": "\n\n".join(d for d in descriptions if d.strip()),
        })
        pct = p_from + int((i + 1) / max(total, 1) * (p_to - p_from))
        job.update(job_id, status="describing", stage="describing", progress=pct, detail=f"scènes: {i + 1}/{total}")
    if total_frames == 0:
        raise RuntimeError("Het beeldspoor kon niet worden verwerkt — controleer het videobestand.")
    if failed == total_frames:
        raise RuntimeError(
            "Het visie-model is niet bereikbaar — controleer het adres in Instellingen."
        )
    return out


def _ingest(job_id: str, filename: str, doc_type: str, language: str, ext: str) -> None:
    """Background ingestion (v2, §5.4 / v3 jobs): parsing → transcribing/describing →
    merging → chunking → embedding → stored. Stage/progress/detail are written
    to the manifest after each step so the UI can poll at 1–2 s.

    **Job transactions:** chunks are stored in an isolated Qdrant collection
    during ingestion. Only when the entire pipeline completes successfully are
    they committed to the main collection via ``store.commit_isolated()``.
    If the job is cancelled or fails, ``store.discard_isolated()`` removes
    the temp data — nothing leaks into the corpus.

    The per-doc work dir is kept on error (debuggability), removed on success.
    """
    d = _uploads_dir()
    src = d / f"{job_id}{ext}"
    md_path = d / f"{job_id}.md"
    work_dir = _work_dir(job_id)
    title = Path(filename).stem
    note: str | None = None

    try:
        if not src.exists():
            raise RuntimeError("Het geüploade bestand is niet meer beschikbaar.")

        # ── parsing / converter (type-specific stages) ──
        job.update(job_id, status="parsing", stage="parsing", progress=5, detail=None)
        if doc_type == "pdf":
            def _on_page(i: int, n: int) -> None:
                if job.is_cancelled(job_id):
                    raise RuntimeError("Ingestion is geannuleerd door de gebruiker.")
                job.update(job_id, progress=5 + int(i / max(n, 1) * 25), detail=f"pagina {i}/{n}")

            markdown = extract_markdown(src, source_name=filename, title=title, language=language, on_page=_on_page)
            job.update(job_id, progress=30, detail="markdown klaar")
        elif doc_type == "image":
            markdown = build_image_markdown(src, source_name=filename, title=title, language=language)
            job.update(job_id, progress=30)
        elif doc_type == "text":
            markdown = build_text_markdown(src, source_name=filename, title=title, language=language)
            job.update(job_id, progress=30)
        # (pdf/image/text: parsing 5–30)
        elif doc_type == "audio":
            work_dir.mkdir(parents=True, exist_ok=True)
            wav = extract_audio_16k(src, work_dir / "audio.wav")
            job.update(job_id, status="transcribing", stage="transcribing", progress=15, detail="transcriptie…")
            segments = _transcribe_long_wav(wav, language, work_dir, job_id, 15, 40)
            job.update(job_id, progress=40, detail=f"transcriptie klaar ({len(segments)} segmenten)")
            meta = {"title": title, "source": filename, "duration_s": _duration_s(src), "language": language}
            markdown = build_audio_markdown(meta, segments)
        elif doc_type == "video":
            work_dir.mkdir(parents=True, exist_ok=True)
            info = probe(src)
            duration_s = info["duration_s"]
            meta = {"title": title, "source": filename, "duration_s": duration_s, "language": language}
            if not info["has_video"]:
                # audio-only "video" → the audio pipeline (§5.5)
                wav = extract_audio_16k(src, work_dir / "audio.wav")
                job.update(job_id, status="transcribing", stage="transcribing", progress=15, detail="transcriptie…")
                segments = _transcribe_long_wav(wav, language, work_dir, job_id, 15, 40)
                job.update(job_id, progress=40, detail=f"transcriptie klaar ({len(segments)} segmenten)")
                markdown = build_audio_markdown(meta, segments)
                note = "geen beeldspoor gevonden — verwerkt als audio"
            elif not info["has_audio"]:
                # visual-only video (§5.5)
                scenes = build_scenes(src, float(env.video_scene_threshold), duration_s)
                job.update(job_id, status="describing", stage="describing", progress=20, detail=f"scènes: 0/{len(scenes)}")
                scenes_desc = _describe_scenes(scenes, src, work_dir, job_id, 20, 70, info.get("width"))
                markdown = build_video_markdown(meta, scenes_desc, [], int(env.video_window_s))
                note = "geen audiotrack gevonden"
            else:
                # dual pipeline: audio first (its segments are needed for the merge)
                wav = extract_audio_16k(src, work_dir / "audio.wav")
                scenes = build_scenes(src, float(env.video_scene_threshold), duration_s)
                job.update(job_id, status="transcribing", stage="transcribing", progress=20, detail="transcriptie…")
                segments = _transcribe_long_wav(wav, language, work_dir, job_id, 20, 40)
                job.update(job_id, progress=40, detail=f"transcriptie klaar ({len(segments)} segmenten)")
                job.update(job_id, status="describing", stage="describing", progress=40, detail=f"scènes: 0/{len(scenes)}")
                scenes_desc = _describe_scenes(scenes, src, work_dir, job_id, 40, 70, info.get("width"))
                markdown = build_video_markdown(meta, scenes_desc, segments, int(env.video_window_s))
        else:
            raise RuntimeError(f"Onbekend type: {doc_type}")

        md_path.write_text(markdown, encoding="utf-8")

        # ── merging (video only) ──
        if doc_type == "video":
            job.update(job_id, status="merging", stage="merging", progress=70, detail=note or "markdown klaar")

        # ── chunking ──
        job.update(job_id, status="chunking", stage="chunking", progress=_chunking_start(doc_type), detail=note or "markdown klaar")
        chunks = chunk_markdown(markdown, job_id)
        if not chunks:
            raise RuntimeError("Geen chunks kunnen worden gegenereerd uit de tekst.")
        job.update(job_id, progress=_chunking_end(doc_type), detail=f"{len(chunks)} chunks")

        # ── embedding ──
        job.update(job_id, status="embedding", stage="embedding", progress=_embedding_start(doc_type))
        total = len(chunks)

        def _progress(done: int, n: int) -> None:
            if job.is_cancelled(job_id):
                raise RuntimeError("Ingestion is geannuleerd door de gebruiker.")
            job.update(job_id, progress=_embedding_start(doc_type) + int(done / max(n, 1) * (_embedding_end(doc_type) - _embedding_start(doc_type))))

        vectors = embed([c.chunk_markdown for c in chunks], on_progress=_progress)

        # ── isolated commit (v3 job transaction) ──
        # Store in isolation collection — not yet visible to search.
        # If cancelled here, we discard before commit.
        if job.is_cancelled(job_id):
            raise RuntimeError("Ingestion is geannuleerd door de gebruiker.")

        payload_chunks = [
            {
                "chunk_id": c.chunk_id,
                "source": filename,
                "title": title,
                "type": doc_type,
                "page": c.page,
                "start": c.start,
                "end": c.end,
                "chunk_index": c.chunk_index,
                "language": language,
                "chunk_markdown": c.chunk_markdown,
            }
            for c in chunks
        ]
        store.upsert_isolated(job_id, payload_chunks, vectors)

        # Now commit atomically to the main collection.
        # This is the ONLY path by which chunks reach the corpus.
        stored_count = store.commit_isolated(job_id)

        job.update(
            job_id,
            status="stored",
            stage="stored",
            progress=100,
            chunks=stored_count,
            error=None,
            detail=note or "Opgeslagen",
        )
        job.store_success(job_id, stored_count)

        # cleanup work dir on success
        if work_dir.exists():
            shutil.rmtree(work_dir, ignore_errors=True)
    except RuntimeError as e:
        msg = str(e)
        if "geannuleerd" in msg:
            # Job was cancelled — discard isolated chunks and mark as cancelled
            store.discard_isolated(job_id)
            job.update(
                job_id,
                status="cancelled",
                stage="cancelled",
                progress=0,
                detail="Geannuleerd",
            )
        else:
            # Genuine error
            store.discard_isolated(job_id)
            job.update(
                job_id,
                status="error",
                stage="error",
                progress=0,
                error=msg,
            )
            job.store_error(job_id, msg)
    except Exception as e:
        # Catch-all: discard isolated chunks on any unexpected error
        store.discard_isolated(job_id)
        job.update(
            job_id,
            status="error",
            stage="error",
            progress=0,
            error=str(e),
        )
        job.store_error(job_id, str(e))
