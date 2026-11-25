"""Media preparation for the v2 pipeline (PLAN_WEBAPP_V2.md §4.3 / §5.1).

FFmpeg is the only heavy dependency (C7 — media prep only, no models). All
functions are deterministic and raise a typed :class:`MediaError` with a
clear Dutch message on failure — the ingestion orchestrator turns that into
the manifest error.

Timestamps: explicit scene-change detection (ffmpeg ``select`` + ``showinfo``)
defines the scene boundaries first — the video is cut into those pieces and
each scene is then processed (one representative frame per scene → one VLM
call). A scene run is ``[cut_i, cut_{i+1})`` where ``cut_0 = 0`` and the last
scene ends at the duration. Scene boundaries are never shifted by anything
else.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path


class MediaError(RuntimeError):
    """Media preparation failed (ffprobe/ffmpeg/scene detection/frame extraction)."""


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
    width = height = None
    for s in streams:
        if s.get("codec_type") == "video":
            try:
                width = int(s.get("width") or 0) or None
                height = int(s.get("height") or 0) or None
            except Exception:
                width = height = None
            break
    return {"has_video": has_video, "has_audio": has_audio, "duration_s": duration_s,
            "width": width, "height": height}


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


def detect_scene_cuts(path: Path | str, threshold: float) -> list[float]:
    """Explicit scene-change detection (ffmpeg ``select`` + ``showinfo``).

    Returns the cut timestamps in seconds — the start time of each new scene.
    Cuts closer than 0.5 s apart are merged (the same physical cut detected
    twice). A static video yields no cuts.
    """
    try:
        out = subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-i", str(path),
                "-vf", f"select='gt(scene,{threshold})',showinfo",
                "-vsync", "vfr", "-f", "null", "-",
            ],
            capture_output=True, text=True, timeout=1800,
        )
    except Exception as e:
        raise MediaError(f"ffmpeg kon de scènedetectie niet uitvoeren: {type(e).__name__}") from e
    if out.returncode != 0:
        raise MediaError(f"ffmpeg kon de scènedetectie niet uitvoeren: {out.stderr.strip()[:200]}")

    cuts: list[float] = []
    for m in re.finditer(r"pts_time:([0-9.]+)", out.stderr or ""):
        try:
            cuts.append(float(m.group(1)))
        except Exception:
            continue
    cuts = sorted(set(round(c, 3) for c in cuts))

    merged: list[float] = []
    for c in cuts:
        if merged and c - merged[-1] < 0.5:
            continue  # same physical cut, detected twice
        merged.append(c)
    return merged


def build_scenes(path: Path | str, threshold: float, duration_s: float) -> list[dict]:
    """Cut the video into scenes at explicit frame-change boundaries.

    Returns ``[{start_s, end_s}]`` — one scene per run of frames with similar
    content, from 0 to ``duration_s``. A video with no detected cuts yields a
    single scene.
    """
    if duration_s <= 0:
        duration_s = 0.0
    cuts = [c for c in detect_scene_cuts(path, threshold) if 0.0 < c < duration_s]
    boundaries = [0.0] + cuts + [duration_s] if duration_s > 0 else [0.0, 0.0]
    scenes: list[dict] = []
    for i in range(len(boundaries) - 1):
        start, end = boundaries[i], boundaries[i + 1]
        if end > start:
            scenes.append({"start_s": start, "end_s": end})
        elif i == 0 and not scenes:
            # degenerate/unknown duration — still yield one scene so the block exists
            scenes.append({"start_s": 0.0, "end_s": max(duration_s, 0.0)})
    if not scenes:
        scenes.append({"start_s": 0.0, "end_s": max(duration_s, 0.0)})
    return scenes


def split_wav_windows(wav_path: Path | str, out_dir: Path | str, window_s: int = 60) -> list[dict]:
    """Split a WAV into fixed ``window_s``-second windows for per-window ASR.

    The ASR endpoint rejects very large single payloads (HTTP 413), so long
    audio is transcribed window by window — each window is offset back by its
    ``start_s`` by the caller. Returns ``[{start_s, end_s, path}]``.
    """
    import math

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav_path = Path(wav_path)
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_format", "-print_format", "json", str(wav_path)],
            capture_output=True, text=True, timeout=60,
        )
        duration = float((json.loads(out.stdout).get("format") or {}).get("duration") or 0.0)
    except Exception:
        duration = 0.0
    n_windows = max(1, math.ceil(duration / window_s)) if duration > 0 else 1
    windows: list[dict] = []
    for i in range(n_windows):
        start = i * window_s
        end = min(duration, (i + 1) * window_s)
        out_path = out_dir / f"window_{i:04d}.wav"
        try:
            r = subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-ss", str(start), "-t", str(end - start),
                    "-i", str(wav_path), "-c:a", "pcm_s16le", str(out_path),
                ],
                capture_output=True, text=True, timeout=300,
            )
        except Exception as e:
            raise MediaError(f"ffmpeg kon het audio-venster {i + 1}/{n_windows} niet extraheren: {type(e).__name__}") from e
        if r.returncode != 0 or not out_path.exists():
            raise MediaError(f"ffmpeg kon het audio-venster {i + 1}/{n_windows} niet extraheren: {r.stderr.strip()[:200]}")
        windows.append({"start_s": start, "end_s": end, "path": out_path})
    return windows


def extract_scene_frame(path: Path | str, t_s: float, out_path: Path | str, width: int) -> Path:
    """Extract one frame at ``t_s``, scaled to ``width`` px wide."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        out = subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-ss", str(max(t_s, 0.0)),
                "-i", str(path), "-frames:v", "1",
                "-vf", f"scale={int(width)}:-2", "-q:v", "3", str(out_path),
            ],
            capture_output=True, text=True, timeout=120,
        )
    except Exception as e:
        raise MediaError(f"ffmpeg kon het frame niet extraheren (t={t_s:.1f}s): {type(e).__name__}") from e
    if out.returncode != 0 or not out_path.exists():
        raise MediaError(
            f"ffmpeg kon het frame niet extraheren (t={t_s:.1f}s): {out.stderr.strip()[:200]}"
        )
    return out_path


def _mean_abs_diff(img_a: Path, img_b: Path) -> float:
    """Mean absolute pixel difference (0–255) between two same-size images."""
    from PIL import Image, ImageChops

    with Image.open(img_a) as a, Image.open(img_b) as b:
        a = a.convert("L")
        b = b.convert("L")
        if a.size != b.size:
            b = b.resize(a.size)
        diff = ImageChops.difference(a, b)
        hist = diff.histogram()
        return sum(i * hist[i] for i in range(256)) / (a.width * a.height)


def pick_scene_frames(path: Path | str, start_s: float, end_s: float,
                      out_dir: Path | str, index: int, width: int,
                      diff_threshold: float = 25.0) -> list[tuple[float, Path]]:
    """Extract the representative frame(s) of a scene.

    Two frames are sampled (at 50 % and 95 % of the scene) and compared. If
    they are nearly identical (a static slide), only the midpoint frame is
    kept — one VLM call per scene. If they differ strongly (motion, or a fade
    inside the scene), both frames are kept — one visual entry per frame — so
    transient content (a lower-third, an end-credits card) is not lost.

    Returns ``[(t_s, frame_path), ...]`` (one or two entries).
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    duration = max(end_s - start_s, 0.1)
    mid_t = start_s + duration * 0.5
    end_t = start_s + duration * 0.95
    mid_path = out_dir / f"scene_{index:04d}_mid.jpg"
    end_path = out_dir / f"scene_{index:04d}_end.jpg"
    extract_scene_frame(path, mid_t, mid_path, width)
    try:
        extract_scene_frame(path, end_t, end_path, width)
        if _mean_abs_diff(mid_path, end_path) < diff_threshold:
            end_path.unlink(missing_ok=True)
            return [(mid_t, mid_path)]
    except MediaError:
        # the end sample failed — keep just the midpoint frame
        end_path.unlink(missing_ok=True)
        return [(mid_t, mid_path)]
    return [(mid_t, mid_path), (end_t, end_path)]
