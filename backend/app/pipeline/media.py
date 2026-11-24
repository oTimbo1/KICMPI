"""Media preparation for the v2 pipeline (PLAN_WEBAPP_V2.md §4.3 / §5.1).

FFmpeg is the only heavy dependency (C7 — media prep only, no models). All
functions are deterministic and raise a typed :class:`MediaError` with a
clear Dutch message on failure — the ingestion orchestrator turns that into
the manifest error.

Timestamps: with a fixed ``fps``, frame *i* (0-based) corresponds to video
time ``i / fps`` seconds. Dedup never shifts timestamps: a run of near-
identical frames keeps the *first* frame's time as the block start.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


class MediaError(RuntimeError):
    """Media preparation failed (ffprobe/ffmpeg/dedup)."""


def probe(path: Path | str) -> dict:
    """Return ``{has_video, has_audio, duration_s}`` via ffprobe."""
    try:
        out = subprocess.run(
            [
                "ffprobe", "-v", "error", "-print_format", "json",
                "-show_format", "-show_streams", str(path),
            ],
            capture_output=True, text=True, timeout=120,
        )
    except Exception as e:
        raise MediaError(f"ffprobe kon het bestand niet uitvoeren: {type(e).__name__}") from e
    if out.returncode != 0:
        raise MediaError(f"ffprobe kon het bestand niet lezen: {out.stderr.strip()[:200]}")
    try:
        info = json.loads(out.stdout)
    except Exception as e:
        raise MediaError("ffprobe-output kon niet worden gelezen.") from e

    streams = info.get("streams") or []
    has_video = any(s.get("codec_type") == "video" for s in streams)
    has_audio = any(s.get("codec_type") == "audio" for s in streams)
    try:
        duration_s = float((info.get("format") or {}).get("duration") or 0.0)
    except Exception:
        duration_s = 0.0
    return {"has_video": has_video, "has_audio": has_audio, "duration_s": duration_s}


def extract_audio_16k(in_path: Path | str, out_path: Path | str) -> Path:
    """16 kHz mono WAV (PCM s16le) — what the ASR endpoint expects."""
    out_path = Path(out_path)
    try:
        out = subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(in_path),
                "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(out_path),
            ],
            capture_output=True, text=True, timeout=600,
        )
    except Exception as e:
        raise MediaError(f"ffmpeg kon het audiospoor niet extraheren: {type(e).__name__}") from e
    if out.returncode != 0 or not out_path.exists():
        raise MediaError(f"ffmpeg kon het audiospoor niet extraheren: {out.stderr.strip()[:200]}")
    return out_path


def extract_frames(in_path: Path | str, out_dir: Path | str, fps: float) -> list[dict]:
    """Extract sampled frames (1280px-wide JPEG) → ``[{path, t_s}]``.

    Frame *i* (0-based) maps to video time ``i / fps`` seconds (deterministic —
    no estimation, PLAN §4.3).
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    # clear stale frames from a previous run of the same work dir
    for stale in out_dir.glob("frame_*.jpg"):
        stale.unlink()

    try:
        out = subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(in_path),
                "-vf", f"fps={fps},scale=1280:-2",
                "-q:v", "3", str(out_dir / "frame_%04d.jpg"),
            ],
            capture_output=True, text=True, timeout=900,
        )
    except Exception as e:
        raise MediaError(f"ffmpeg kon de frames niet extraheren: {type(e).__name__}") from e
    if out.returncode != 0:
        raise MediaError(f"ffmpeg kon de frames niet extraheren: {out.stderr.strip()[:200]}")

    frames = []
    for i, path in enumerate(sorted(out_dir.glob("frame_*.jpg"))):
        frames.append({"path": path, "t_s": round(i / fps, 3)})
    if not frames:
        raise MediaError("ffmpeg heeft geen frames kunnen extraheren uit het videobestand.")
    return frames


def dedup_frames(frames: list[dict], threshold: int) -> list[dict]:
    """Deduplicate consecutive near-identical frames (pHash, Hamming ≤ threshold).

    A run of near-identical frames keeps the *first* frame's time as the
    block start (PLAN §4.3/§4.4). Returns ``[{path, t_s}]`` — the kept frames
    with their own (unshifted) timestamps.
    """
    import imagehash
    from PIL import Image

    kept: list[dict] = []
    anchor_hash = None
    for fr in frames:
        try:
            with Image.open(fr["path"]) as img:
                h = imagehash.phash(img.convert("RGB"))
        except Exception as e:
            raise MediaError(f"pHash kon niet worden berekend voor {fr['path'].name}: {e}") from e
        if anchor_hash is None or h - anchor_hash > threshold:
            kept.append(fr)
            anchor_hash = h
    return kept
