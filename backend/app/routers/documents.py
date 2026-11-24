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

import shutil
from .. import state, store
from ..config import (
    TYPE_EXTENSIONS,
    allowed_language,
    env,
    upload_limit_mb,
)
from ..pipeline.chunking import chunk_markdown
from ..pipeline.embedding import embed
from ..pipeline.media import (
    extract_audio_16k,
    extract_frames,
    dedup_frames,
    probe,
)
from ..pipeline.merge import build_audio_markdown, build_video_markdown
from ..pipeline.pdf import extract_markdown
from ..pipeline.image import build_image_markdown
from ..pipeline.text import build_text_markdown
from ..pipeline.asr import transcribe
from ..pipeline.vlm import describe_image
from ..pipeline.prompts import FRAME_PROMPT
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
        shutil.rmtree(work, ignore_errors=True)
    state.remove(doc_id)
    return {"ok": True, "doc_id": doc_id}


# ── background ingestion ──────────────────────────────────────────────────────


def _work_dir(doc_id: str) -> Path:
    return _uploads_dir() / f"{doc_id}_work"


def _segment_dicts(segments: list) -> list[dict]:
    """Convert ASR Segment objects to plain dicts for the merge step."""
    return [{"start_s": s.start_s, "end_s": s.end_s, "text": s.text} for s in segments]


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


def _describe_frames(uniq: list[dict], doc_id: str, p_from: int, p_to: int) -> list[dict]:
    """Visual-lane VLM calls with live detail ("frames: x/y") and a per-frame
    failure note (a stuck frame must not kill the ingestion). If EVERY frame
    fails, the vision endpoint is down — the ingestion must fail (§5.5)."""
    total = len(uniq)
    frames: list[dict] = []
    failed = 0
    for i, fr in enumerate(uniq):
        try:
            description = describe_image(fr["path"].read_bytes(), "image/jpeg", FRAME_PROMPT)
        except Exception as e:
            failed += 1
            description = f"(beschrijving mislukt: {e})"
        frames.append({"t_s": fr["t_s"], "description": description})
        pct = p_from + int((i + 1) / max(total, 1) * (p_to - p_from))
        state.update(doc_id, status="describing", stage="describing", progress=pct, detail=f"frames: {i + 1}/{total}")
    if failed == total:
        raise RuntimeError(
            "Het visie-model is niet bereikbaar — controleer het adres in Instellingen."
        )
    return frames


def _ingest(doc_id: str, filename: str, doc_type: str, language: str, ext: str) -> None:
    """Background ingestion (v2, §5.4): parsing → transcribing/describing →
    merging → chunking → embedding → stored. Stage/progress/detail are written
    to the manifest after each step so the UI can poll at 1–2 s. Partial
    failures are caught before anything is indexed (§5.5: never half-index).
    The per-doc work dir is kept on error (debuggability), removed on success."""
    d = _uploads_dir()
    src = d / f"{doc_id}{ext}"
    md_path = d / f"{doc_id}.md"
    work_dir = _work_dir(doc_id)
    title = Path(filename).stem
    note: str | None = None

    try:
        if not src.exists():
            raise RuntimeError("Het geüploade bestand is niet meer beschikbaar.")

        # ── parsing / converter (type-specific stages) ──
        state.update(doc_id, status="parsing", stage="parsing", progress=5, detail=None)
        if doc_type == "pdf":
            def _on_page(i: int, n: int) -> None:
                state.update(doc_id, progress=5 + int(i / max(n, 1) * 25), detail=f"pagina {i}/{n}")

            markdown = extract_markdown(src, source_name=filename, title=title, language=language, on_page=_on_page)
            state.update(doc_id, progress=30, detail="markdown klaar")
        elif doc_type == "image":
            markdown = build_image_markdown(src, source_name=filename, title=title, language=language)
            state.update(doc_id, progress=30)
        elif doc_type == "text":
            markdown = build_text_markdown(src, source_name=filename, title=title, language=language)
            state.update(doc_id, progress=30)
        # (pdf/image/text: parsing 5–30)
        elif doc_type == "audio":
            work_dir.mkdir(parents=True, exist_ok=True)
            wav = extract_audio_16k(src, work_dir / "audio.wav")
            state.update(doc_id, status="transcribing", stage="transcribing", progress=15, detail="transcriptie…")
            segments = _segment_dicts(transcribe(wav, language))
            state.update(doc_id, progress=40, detail=f"transcriptie klaar ({len(segments)} segmenten)")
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
                state.update(doc_id, status="transcribing", stage="transcribing", progress=15, detail="transcriptie…")
                segments = _segment_dicts(transcribe(wav, language))
                state.update(doc_id, progress=40, detail=f"transcriptie klaar ({len(segments)} segmenten)")
                markdown = build_audio_markdown(meta, segments)
                note = "geen beeldspoor gevonden — verwerkt als audio"
            elif not info["has_audio"]:
                # visual-only video (§5.5)
                frames = extract_frames(src, work_dir / "frames", float(env.frame_fps))
                uniq = dedup_frames(frames, int(env.phash_threshold))
                state.update(doc_id, status="describing", stage="describing", progress=20, detail=f"frames: 0/{len(uniq)}")
                frames_desc = _describe_frames(uniq, doc_id, 20, 70)
                markdown = build_video_markdown(meta, frames_desc, [])
                note = "geen audiotrack gevonden"
            else:
                # dual pipeline: audio first (its segments are needed for the merge)
                wav = extract_audio_16k(src, work_dir / "audio.wav")
                frames = extract_frames(src, work_dir / "frames", float(env.frame_fps))
                uniq = dedup_frames(frames, int(env.phash_threshold))
                state.update(doc_id, status="transcribing", stage="transcribing", progress=20, detail="transcriptie…")
                segments = _segment_dicts(transcribe(wav, language))
                state.update(doc_id, progress=40, detail=f"transcriptie klaar ({len(segments)} segmenten)")
                state.update(doc_id, status="describing", stage="describing", progress=40, detail=f"frames: 0/{len(uniq)}")
                frames_desc = _describe_frames(uniq, doc_id, 40, 70)
                markdown = build_video_markdown(meta, frames_desc, segments)
        else:
            raise RuntimeError(f"Onbekend type: {doc_type}")

        md_path.write_text(markdown, encoding="utf-8")

        # ── merging (video only) ──
        if doc_type == "video":
            state.update(doc_id, status="merging", stage="merging", progress=70, detail=note or "markdown klaar")

        # ── chunking ──
        state.update(doc_id, status="chunking", stage="chunking", progress=_chunking_start(doc_type), detail=note or "markdown klaar")
        chunks = chunk_markdown(markdown, doc_id)
        if not chunks:
            raise RuntimeError("Geen chunks kunnen worden gegenereerd uit de tekst.")
        state.update(doc_id, progress=_chunking_end(doc_type), detail=f"{len(chunks)} chunks")

        # ── embedding ──
        state.update(doc_id, status="embedding", stage="embedding", progress=_embedding_start(doc_type))
        total = len(chunks)

        def _progress(done: int, n: int) -> None:
            state.update(doc_id, progress=_embedding_start(doc_type) + int(done / max(n, 1) * (_embedding_end(doc_type) - _embedding_start(doc_type))))

        vectors = embed([c.chunk_markdown for c in chunks], on_progress=_progress)

        # ── stored ──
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
        store.upsert_chunks(doc_id, payload_chunks, vectors)
        state.update(
            doc_id,
            status="stored",
            stage="stored",
            progress=100,
            chunks=len(chunks),
            error=None,
            detail=note or "Opgeslagen",
        )
        # cleanup work dir on success
        if work_dir.exists():
            shutil.rmtree(work_dir, ignore_errors=True)
    except Exception as e:
        state.update(
            doc_id,
            status="error",
            stage="error",
            progress=0,
            error=str(e),
        )
