"""Image → canonical Markdown (PLAN_WEBAPP_V2.md §3.1 / §4.2).

PIL opens the file (validity + EXIF orientation fix), re-encodes as PNG and
sends it to the vision model; the result is one ``## Page 1`` section — the
same contract as a 1-page PDF (zero chunker changes).
"""
from __future__ import annotations

import io
from pathlib import Path

from PIL import Image, ImageOps

from .prompts import PAGE_PROMPT
from .vlm import describe_image


def build_image_markdown(path: Path, source_name: str, title: str, language: str = "nl") -> str:
    """Open → orient → VLM → ``# title`` + header + one ``## Page 1`` section."""
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        elif img.mode == "L":
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        description = describe_image(buf.getvalue(), "image/png", PAGE_PROMPT)

    lines = [
        f"# {title}",
        "",
        f"source:   {source_name}",
        "type:     image",
        "pages:    1",
        f"language: {language}",
        "",
        "## Page 1",
        description.strip(),
        "",
    ]
    return "\n".join(lines).rstrip() + "\n"
