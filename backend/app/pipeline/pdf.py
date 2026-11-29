"""PDF → canonical Markdown — vision path only (PLAN_WEBAPP_V2.md §3.1 / §4.2).

Every page is rendered to an image (PyMuPDF, ``PDF_RENDER_DPI``) and sent to
the vision model; the result is assembled as ``## Page N`` sections —
byte-identical to v1's contract. The v1 text-layer extractor is removed:
PDF ingestion requires the vision model, and if it is down the upload fails
before chunking with a clear Dutch error (never a silent fallback, Q2).
"""
from __future__ import annotations

from pathlib import Path

import fitz  # PyMuPDF

from ..config import settings
from .prompts import PAGE_PROMPT
from .vlm import VisionError, describe_image


def extract_markdown(pdf_path: Path, source_name: str, title: str, language: str = "nl",
                    on_page=None) -> str:
    """Render each page → VLM → ``## Page N`` sections. Raises VisionError.

    ``on_page(i, total)`` is called after each page (progress reporting)."""
    dpi = int(settings.get("pdf_render_dpi") or 150)
    doc = fitz.open(pdf_path)
    try:
        pages: list[tuple[int, str]] = []
        failed = 0
        total = len(doc)
        for i, page in enumerate(doc, start=1):
            pix = page.get_pixmap(dpi=dpi)
            try:
                description = describe_image(pix.tobytes("png"), "image/png", PAGE_PROMPT)
            except VisionError as e:
                # transient single-page failure: keep an honest placeholder and
                # continue — but if EVERY page failed the endpoint is down and the
                # ingestion must fail (§5.5 — never half-index a document)
                failed += 1
                pages.append((i, f"(beschrijving mislukt: {e})"))
                continue
            pages.append((i, description))
            if on_page:
                on_page(i, total)
        if failed == len(pages):
            raise VisionError(
                "Het visie-model is niet bereikbaar — controleer het adres in Instellingen."
            )
    finally:
        doc.close()

    lines = [
        f"# {title}",
        "",
        f"source:   {source_name}",
        "type:     pdf",
        f"pages:    {len(pages)}",
        f"language: {language}",
        "",
    ]
    for i, description in pages:
        lines.append(f"## Page {i}")
        lines.append(description.strip())
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
