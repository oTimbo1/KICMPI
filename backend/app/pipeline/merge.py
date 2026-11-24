"""Merge: deterministic Markdown assembly (PLAN_WEBAPP_V2.md §4.2 / §4.4).

Video: one ``## [start – end]`` block per unique frame (after dedup); start =
the frame's video time, end = next block's start (or duration). Each block has
``### Visual`` (the VLM output for that frame) and ``### Spoken`` (the ASR lines
whose midpoint falls inside the window, each line keeping its own inline
timestamp). If a window has no speech, ``### Spoken`` is omitted.

Audio: fixed 30 s windows, ``### Spoken`` only, same inline line timestamps.

Both share the header block (``source:`` / ``type:`` / ``duration:`` /
``language:``) and the exact ``[hh:mm:ss – hh:mm:ss]`` en-dash format so the
chunker (P4) can parse both uniformly.
"""
from __future__ import annotations

import math

DASH = "–"  # en dash (U+2013) — the canonical contract character


def fmt_ts(seconds: float) -> str:
    """``hh:mm:ss`` (the canonical timestamp format)."""
    s = int(round(seconds))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{sec:02d}"


def _header(meta: dict, type_: str, pages: int | None = None) -> list[str]:
    lines = [
        f"# {meta['title']}",
        "",
        f"source:   {meta['source']}",
        f"type:     {type_}",
    ]
    if type_ in ("video", "audio"):
        lines.append(f"duration: {fmt_ts(meta['duration_s'])}")
    elif pages is not None:
        lines.append(f"pages:    {pages}")
    lines.append(f"language: {meta['language']}")
    lines.append("")
    return lines


def _spoken_lines(segments: list[dict]) -> list[str]:
    return [
        f"[{fmt_ts(s['start_s'])} {DASH} {fmt_ts(s['end_s'])}] {s['text']}"
        for s in segments
    ]


def build_video_markdown(meta: dict, frames: list[dict], segments: list[dict]) -> str:
    """frames: ``[{t_s, description}]`` (unique, after dedup); segments: ``[{start_s, end_s, text}]``."""
    lines = _header(meta, "video")
    for i, fr in enumerate(frames):
        start = fr["t_s"]
        end = frames[i + 1]["t_s"] if i + 1 < len(frames) else meta["duration_s"]
        spoken = [
            s for s in segments
            if start <= (s["start_s"] + s["end_s"]) / 2 < end
        ]
        lines.append(f"## [{fmt_ts(start)} {DASH} {fmt_ts(end)}]")
        lines.append("### Visual")
        lines.append(fr["description"].strip())
        if spoken:
            lines.append("### Spoken")
            lines.extend(_spoken_lines(spoken))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_audio_markdown(meta: dict, segments: list[dict], window_s: int = 30) -> str:
    """Fixed ``window_s`` (default 30 s) windows, ``### Spoken`` only."""
    duration = meta["duration_s"]
    n_windows = max(1, math.ceil(duration / window_s)) if duration > 0 else 1
    lines = _header(meta, "audio")
    for i in range(n_windows):
        start = i * window_s
        end = min(duration, (i + 1) * window_s)
        spoken = [
            s for s in segments
            if start <= (s["start_s"] + s["end_s"]) / 2 < end
        ]
        lines.append(f"## [{fmt_ts(start)} {DASH} {fmt_ts(end)}]")
        if spoken:
            lines.append("### Spoken")
            lines.extend(_spoken_lines(spoken))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
