"""Documents: upload, list, get, delete, original-file download + background
ingestion (PLAN v2 §5.4).

Upload pipeline per type (v2):
    validate (extension + magic bytes + ffprobe for media) → save to volume
    → manifest entry (type + language) → background ingestion (P2+ converters)

Per-type upload limits (v2 §4.6): PDF 100 MB · image 100 MB · audio 512 MB ·
video 5120 MB · text 25 MB. Oversize → 413, unknown/invalid type → 415, both
with Dutch messages.

The original file is kept on the uploads volume as ``{doc_id}{ext}`` and served
back through ``GET /{doc_id}/file`` (inline — the browser plays video/audio,
shows images, renders PDFs).
"""
from __future__ import annotations

import json
import re
import subprocess
import threading
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from .. import state, store
from ..config import (
    TYPE_EXTENSIONS,
    allowed_language,
    env,
    upload_limit_mb,
)
from ..schemas import DocumentOut, UploadOut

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


class IngestNotImplementedError(RuntimeError):
    """Raised by the P1 ingestion stub — converters land in P2."""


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

    # 5. manifest entry + background ingestion
    state.create(doc_id, filename, doc_type=doc_type, language=lang, ext=ext)
    threading.Thread(target=_ingest, args=(doc_id, filename, doc_type, lang, ext), daemon=True).start()
    return UploadOut(doc_id=doc_id, filename=filename, status="uploaded")


@router.get("", response_model=list[DocumentOut])
def list_documents():
    return [DocumentOut(**entry) for entry in state.list_all()]


@router.get("/{doc_id}", response_model=DocumentOut)
def get_document(doc_id: str):
    entry = state.get(doc_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")
    return DocumentOut(**entry)


@router.get("/{doc_id}/file")
def get_document_file(doc_id: str):
    """Serve the original uploaded file (any v2 type), inline.

    ``Content-Disposition: inline`` so the browser's own viewer shows it
    (open in a new tab from the UI): video/audio play, images display,
    PDFs render, text displays.
    """
    if not re.fullmatch(r"[0-9a-f]{32}", doc_id):
        raise HTTPException(status_code=400, detail="Ongeldig document-id.")
    entry = state.get(doc_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")
    ext = entry.get("ext", ".pdf")
    p = _uploads_dir() / f"{doc_id}{ext}"
    if not p.exists():
        raise HTTPException(status_code=410, detail="Het originele bestand is niet (meer) beschikbaar.")
    return FileResponse(
        p,
        media_type=_MEDIA_TYPES.get(ext, "application/octet-stream"),
        filename=entry["filename"],
        content_disposition_type="inline",
    )


@router.delete("/{doc_id}")
def delete_document(doc_id: str):
    entry = state.get(doc_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")
    try:
        store.delete_by_doc(doc_id)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Vectors konden niet worden verwijderd: {e}"
        ) from e
    d = _uploads_dir()
    ext = entry.get("ext", ".pdf")
    for p in (d / f"{doc_id}{ext}", d / f"{doc_id}.md"):
        if p.exists():
            p.unlink()
    # remove the per-doc work dir (extracted WAV / frames) if present
    work = d / f"{doc_id}_work"
    if work.exists():
        import shutil
        shutil.rmtree(work, ignore_errors=True)
    state.remove(doc_id)
    return {"ok": True, "doc_id": doc_id}


# ── background ingestion ──────────────────────────────────────────────────────


def _ingest(doc_id: str, filename: str, doc_type: str, language: str, ext: str) -> None:
    """Background ingestion (v2). P1: converters are not implemented yet (P2) —
    the upload is validated and stored, then ingestion fails clearly, before
    anything is indexed (PLAN §5.5: never half-index a document)."""
    d = _uploads_dir()
    src = d / f"{doc_id}{ext}"
    try:
        state.update(doc_id, status="parsing", stage="parsing", progress=5, detail=None)
        if not src.exists():
            raise IngestNotImplementedError("Het geüploade bestand is niet meer beschikbaar.")
        raise IngestNotImplementedError(
            f"Ingestie voor '{doc_type}' is nog niet beschikbaar (fase P2 van PLAN_WEBAPP_V2.md)."
        )
    except Exception as e:
        state.update(doc_id, status="error", stage="error", progress=0, error=str(e))
