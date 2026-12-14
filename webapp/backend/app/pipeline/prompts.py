"""Versioned converter prompts (TOOLING_SELECTION_AND_PIPELINE.md §3.9).

Converter prompts are fixed and versioned so ingestion is reproducible. The
prompts are shared verbatim between the PDF vision path and the image path
(same "document page" role). The frame prompt keeps the original language of
any text verbatim and asks for the scene/layout description in Dutch.
"""
from __future__ import annotations

#: Bump this when a prompt changes — recorded in the Markdown header so
#: ingestion results can be traced back to the exact prompt that produced them.
PROMPT_VERSION = "v2.2"

#: PDF pages + images (both are "one document page" from the VLM's point of view).
#: v2.2: the conversion guards (no URLs/embeds/comments/meta-notes, illegible
#: text marked instead of guessed, Dutch figure prose) address the systematic
#: defects observed in v2.1 output; ``pipeline/sanitize.py`` enforces them
#: deterministically as a second line of defence.
PAGE_PROMPT = (
    "Convert this document page to clean Markdown: transcribe all text and code "
    "verbatim, describe figures/diagrams/tables in prose (in Dutch), keep the "
    "reading order. Never output image links, URLs, file names, image embeds, "
    "HTML comments, or notes about the conversion itself. If text is illegible, "
    "mark it as (onleesbaar) instead of guessing."
)

#: Video frames
FRAME_PROMPT = (
    "Transcribe all visible text verbatim (keep the original language); "
    "briefly describe the scene/layout in Dutch."
)
