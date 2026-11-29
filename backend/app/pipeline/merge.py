"""Merge: deterministic Markdown assembly (PLAN_WEBAPP_V2.md §4.2 / §4.4).

Video (design model, 2026-11-24): the time-stamps are defined first — fixed
windows of ``window_s`` seconds — and the video is cut into those pieces.
Every (major) frame-change is processed (one representative frame per scene →
one VLM description per scene) and every scene's visual is placed in the
window containing its midpoint. **All audio is present in each window**:
ASR lines whose time range overlaps the window appear in it, each line keeping
its own inline timestamp — no speech is lost at window edges. Visual and audio
are synced per window. Each window may contain multiple visuals (multiple
scenes).

Audio: fixed 30 s windows, ``### Spoken`` only, same inline line timestamps.

Both share the header block (``source:`` / ``type:`` / ``duration:`` /
``language:``) and the exact ``[hh:mm:ss – hh:mm:ss]`` en-dash format so the
chunker can parse both uniformly.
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


def build_video_markdown(
    meta: dict,
    scenes: list[dict],
    segments: list[dict],
    window_s: int = 30,
) -> str:
    """scenes: ``[{start_s, end_s, description}]`` (one per detected scene);
    segments: ``[{start_s, end_s, text}]``.

    One ``## [start – end]`` block per fixed window (the time-stamp). The
    ``### Visual`` section holds one bare ``[start – end]`` range line followed
    by the VLM description per scene whose midpoint falls in the window (so a
    window may contain multiple visuals). The ``### Spoken`` section holds every
    ASR line overlapping the window — no speech is lost at window edges.
    """
    duration = meta["duration_s"]
    n_windows = max(1, math.ceil(duration / window_s)) if duration > 0 else 1
    lines = _header(meta, "video")
    for i in range(n_windows):
        win_start = i * window_s
        win_end = min(duration, (i + 1) * window_s)
        # every visual present in the window appears in it — a scene spanning
        # a boundary appears in both windows (no visual is lost), the same
        # overlap rule as the audio lane
        visuals = [
            s for s in scenes
            if s["start_s"] < win_end and s["end_s"] > win_start
        ]
        spoken = [
            s for s in segments
            if s["start_s"] < win_end and s["end_s"] > win_start
        ]
        lines.append(f"## [{fmt_ts(win_start)} {DASH} {fmt_ts(win_end)}]")
        lines.append("### Visual")
        for v in visuals:
            lines.append(f"[{fmt_ts(v['start_s'])} {DASH} {fmt_ts(v['end_s'])}]")
            lines.append(v["description"].strip())
            lines.append("")
        if spoken:
            lines.append("### Spoken")
            lines.extend(_spoken_lines(spoken))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_audio_markdown(meta: dict, segments: list[dict], window_s: int = 30) -> str:
    """Fixed ``window_s`` (default 30 s) windows, ``### Spoken`` only.

    Same overlap rule as the video path: every ASR line overlapping the window
    appears in it.
    """
    duration = meta["duration_s"]
    n_windows = max(1, math.ceil(duration / window_s)) if duration > 0 else 1
    lines = _header(meta, "audio")
    for i in range(n_windows):
        start = i * window_s
        end = min(duration, (i + 1) * window_s)
        spoken = [
            s for s in segments
            if s["start_s"] < end and s["end_s"] > start
        ]
        lines.append(f"## [{fmt_ts(start)} {DASH} {fmt_ts(end)}]")
        if spoken:
            lines.append("### Spoken")
            lines.extend(_spoken_lines(spoken))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
