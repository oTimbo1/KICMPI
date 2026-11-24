"""Versioned converter prompts (PLAN_WEBAPP_V2.md §5.1 / TOOLING_SELECTION §3.9).

Converter prompts are fixed and versioned so ingestion is reproducible. The
prompts are shared verbatim between the PDF vision path and the image path
(same "document page" role). The frame prompt keeps the original language of
any text verbatim and asks for the scene/layout description in Dutch.
"""
from __future__ import annotations

#: Bump this when a prompt changes — recorded in the Markdown header so
#: ingestion results can be traced back to the exact prompt that produced them.
PROMPT_VERSION = "v2.1"

#: PDF pages + images (both are "one document page" from the VLM's point of view)
PAGE_PROMPT = (
    "Convert this document page to clean Markdown: transcribe all text and code "
    "verbatim, describe figures/diagrams/tables, keep the reading order."
)

#: Video frames
FRAME_PROMPT = (
    "Transcribe all visible text verbatim (keep the original language); "
    "briefly describe the scene/layout in Dutch."
)
