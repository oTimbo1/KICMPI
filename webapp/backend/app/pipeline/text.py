"""Text (TXT/MD) → canonical Markdown (PLAN_WEBAPP_V2.md §3.1 / §4.2).

No model call: the header block + the file content verbatim. If the content
has no canonical section structure of its own (``## Page N`` or ``## [ts – ts]``),
it is wrapped as one ``## Page 1`` section so the chunker always has a
boundary to split on.
"""
from __future__ import annotations

import re
from pathlib import Path


_HEADER_RE = re.compile(r"^## (?:Page \d+|\[)", re.MULTILINE)


def build_text_markdown(path: Path, source_name: str, title: str, language: str = "nl") -> str:
    raw = path.read_bytes()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError:
        content = raw.decode("latin-1")

    lines = [
        f"# {title}",
        "",
        f"source:   {source_name}",
        "type:     text",
        f"language: {language}",
        "",
    ]
    content = content.strip()
    if _HEADER_RE.search(content):
        lines.append(content)
    else:
        lines.append("## Page 1")
        lines.append(content)
    return "\n".join(lines).rstrip() + "\n"
