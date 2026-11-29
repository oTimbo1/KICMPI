"""Structure-aware chunking of canonical Markdown (PLAN v2 §4.4 / §5.4).

Boundaries (first-class, next to each other):
  * ``## Page N``        — pdf/image/text (unchanged v1 behaviour)
  * ``## [ss:ss:ss – ss:ss:ss]`` — video/audio time blocks

Rules:
  * PDF/image: v1 behaviour, regression-identical (merge small sections up to
    ~256–350 words, ~15 % overlap, hard split on sentences).
  * Media blocks: NEVER merged across block boundaries; a block is emitted as-is
    when ≤ MAX_TOKENS words; oversized blocks are split at ``### Spoken`` line
    boundaries (lines are the atomic unit with real timestamps), and each
    sub-chunk is re-headed with a real timestamp range taken from the first/last
    line it contains. The ``### Visual`` text goes to the first sub-chunk.

Each chunk keeps its Markdown (including any ``## …`` headers it spans), its
first page number or time range, and a deterministic
``chunk_id = sha256(doc_id:chunk_index)`` (idempotent re-ingest).
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

MIN_TOKENS = 200
MAX_TOKENS = 350
OVERLAP_FRACTION = 0.15
MIN_OVERLAP_WORDS = 20

# Note: "tokens" in the plan (256–512) are counted here as whitespace-split
# words (deterministic, per PLAN v1 §5.4). Dutch text runs ≈1.3–1.4 BGE-M3
# tokens per word, so 200–350 words ≈ 280–480 real tokens — inside the
# 256–512-token band AND inside the llama.cpp physical-batch limit (512
# tokens) of the embedding server on the model system.

_PAGE_RE = re.compile(r"^## Page (\d+)\s*$", re.MULTILINE)
_TIME_RE = re.compile(
    r"^## \[(\d{2}:\d{2}:\d{2}) – (\d{2}:\d{2}:\d{2})\]\s*$", re.MULTILINE
)
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")
_LINE_TS_RE = re.compile(r"^\[(\d{2}:\d{2}:\d{2}) – (\d{2}:\d{2}:\d{2})\]\s*(.+)$")
_VISUAL_RANGE_RE = re.compile(r"^\[(\d{2}:\d{2}:\d{2}) – (\d{2}:\d{2}:\d{2})\]\s*$")


def _ts_to_s(ts: str) -> int:
    h, m, s = ts.split(":")
    return int(h) * 3600 + int(m) * 60 + int(s)


def _s_to_ts(s: int) -> str:
    h, rem = divmod(int(round(s)), 3600)
    m, sec = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{sec:02d}"


@dataclass
class Chunk:
    doc_id: str
    chunk_index: int
    chunk_markdown: str
    page: int | None = None
    start: int | None = None
    end: int | None = None

    @property
    def chunk_id(self) -> str:
        return hashlib.sha256(f"{self.doc_id}:{self.chunk_index}".encode("utf-8")).hexdigest()

    @property
    def words(self) -> int:
        return len(self.chunk_markdown.split())


# ── block parsing ────────────────────────────────────────────────────────────

def _parse_blocks(markdown: str) -> list[dict]:
    """Split canonical Markdown into ``[{kind: 'page'|'time', page?, start?, end?, body}]``.

    A block is the text between a ``## …`` boundary and the next boundary (or
    the end of the document). The document header block (source:/type:/…) is
    not part of the chunks.
    """
    matches = []
    for m in _PAGE_RE.finditer(markdown):
        matches.append((m.start(), m.end(), "page", int(m.group(1)), None, None))
    for m in _TIME_RE.finditer(markdown):
        matches.append((m.start(), m.end(), "time", None, _ts_to_s(m.group(1)), _ts_to_s(m.group(2))))
    matches.sort(key=lambda x: x[0])

    blocks: list[dict] = []
    for idx, (start, end, kind, page, ts_start, ts_end) in enumerate(matches):
        body_start = end
        body_end = matches[idx + 1][0] if idx + 1 < len(matches) else len(markdown)
        body = markdown[body_start:body_end].strip()
        if not body:
            continue
        blocks.append({"kind": kind, "page": page, "start": ts_start, "end": ts_end, "body": body})
    return blocks


# ── PDF/image (v1 behaviour — regression-identical) ───────────────────────────

def _units(blocks: list[dict]) -> list[tuple[int, str, bool]]:
    """Flat list of (page, block_text, is_first_block_of_page)."""
    units: list[tuple[int, str, bool]] = []
    for b in blocks:
        if b["kind"] != "page":
            continue
        blocks_in_page = [blk.strip() for blk in re.split(r"\n\s*\n", b["body"]) if blk.strip()]
        for j, block in enumerate(blocks_in_page):
            units.append((b["page"], block, j == 0))
    return units


def _wc(parts: list[str]) -> int:
    return sum(len(p.split()) for p in parts)


def _sentences(text: str) -> list[str]:
    return [s for s in _SENT_SPLIT.split(text) if s.strip()]


def _last_paragraph(text: str) -> str:
    """Last blank-line block of a chunk, without a leading page header."""
    blocks = [b for b in text.rstrip().split("\n\n") if b.strip()]
    if not blocks:
        return ""
    lines = blocks[-1].splitlines()
    if lines and lines[0].startswith("## Page"):
        lines = lines[1:]
    return "\n".join(lines).strip()


def _carry_sentences(chunk_text: str) -> str:
    """~15 % trailing-sentence overlap for the next chunk."""
    budget = int(len(chunk_text.split()) * OVERLAP_FRACTION)
    if budget < MIN_OVERLAP_WORDS:
        return ""
    last = _last_paragraph(chunk_text)
    sentences = _sentences(last)
    carry: list[str] = []
    used = 0
    for s in reversed(sentences):
        w = len(s.split())
        if carry and used + w > budget:
            break
        carry.insert(0, s)
        used += w
        if used >= budget:
            break
    return " ".join(carry)


def _hard_split(text: str) -> list[str]:
    """Split an oversized block on sentence boundaries into ≤ MAX_TOKENS pieces."""
    if len(text.split()) <= MAX_TOKENS:
        return [text]
    pieces: list[str] = []
    cur: list[str] = []
    cur_words = 0
    for s in _sentences(text):
        w = len(s.split())
        if cur and cur_words + w > MAX_TOKENS:
            pieces.append(" ".join(cur))
            cur, cur_words = [], 0
        cur.append(s)
        cur_words += w
    if cur:
        pieces.append(" ".join(cur))
    return pieces or [text]


def _page_chunks(blocks: list[dict], doc_id: str, start_index: int) -> list[Chunk]:
    units = _units(blocks)
    if not units:
        return []

    raw: list[tuple[int, str]] = []  # (first_page, chunk_markdown)
    i, n = 0, len(units)
    carry = ""

    while i < n:
        parts: list[str] = []
        if carry:
            parts.append(carry)
            carry = ""
        first_page: int | None = None
        has_real = False

        while i < n:
            page, text, is_page_start = units[i]
            # Stop when adding this unit would exceed the max target —
            # unless the chunk has no real content yet (force it, then split).
            if has_real and _wc(parts) + len(text.split()) > MAX_TOKENS:
                break
            if first_page is None:
                first_page = page
            if is_page_start:
                parts.append(f"## Page {page}")
            parts.append(text)
            i += 1
            has_real = True
            if _wc(parts) >= MIN_TOKENS:
                break

        chunk_text = "\n\n".join(p for p in parts if p.strip()).strip()
        if not chunk_text or first_page is None:
            continue
        raw.append((first_page, chunk_text))
        carry = _carry_sentences(chunk_text)

    out: list[Chunk] = []
    for page, text in raw:
        for piece in _hard_split(text):
            out.append(
                Chunk(
                    doc_id=doc_id,
                    chunk_index=start_index + len(out),
                    page=page,
                    chunk_markdown=piece,
                )
            )
    return out


# ── media blocks (video/audio) ───────────────────────────────────────────────

def _parse_visual_entries(body: str, default_start: int, default_end: int) -> list[dict]:
    """Return ``[{start_s, end_s, text}]`` for the visual section of a time block.

    Each entry is a bare ``[start – end]`` range line followed by a (possibly
    multi-line) description. A visual section with no range lines (e.g. the
    pre-restructure format) yields a single entry covering the block's own
    range.
    """
    entries: list[dict] = []
    in_visual = False
    cur: dict | None = None

    def _flush() -> None:
        nonlocal cur
        if cur is not None:
            text = "\n".join(cur["lines"]).strip()
            if text:
                entries.append({"start_s": cur["start_s"], "end_s": cur["end_s"], "text": text})
        cur = None

    for line in body.splitlines():
        s = line.strip()
        if s == "### Visual":
            in_visual = True
            continue
        if s == "### Spoken":
            in_visual = False
            _flush()
            continue
        if not in_visual:
            continue
        m = _VISUAL_RANGE_RE.match(s)
        if m:
            _flush()
            cur = {"start_s": _ts_to_s(m.group(1)), "end_s": _ts_to_s(m.group(2)), "lines": []}
            continue
        if cur is None:
            cur = {"start_s": default_start, "end_s": default_end, "lines": []}
        cur["lines"].append(line)
    _flush()
    return entries


def _parse_spoken_lines(body: str) -> list[tuple[int, int, str]]:
    """Return ``[(start_s, end_s, text), ...]`` for the spoken section."""
    spoken: list[tuple[int, int, str]] = []
    in_visual = False
    for line in body.splitlines():
        s = line.strip()
        if s == "### Visual":
            in_visual = True
            continue
        if s == "### Spoken":
            in_visual = False
            continue
        if in_visual:
            continue
        m = _LINE_TS_RE.match(s)
        if m:
            spoken.append((_ts_to_s(m.group(1)), _ts_to_s(m.group(2)), m.group(3)))
    return spoken


def _time_chunks(blocks: list[dict], doc_id: str, start_index: int) -> list[Chunk]:
    out: list[Chunk] = []

    for b in blocks:
        body = b["body"]
        start_s, end_s = b["start"], b["end"]
        words = len(body.split())
        if words <= MAX_TOKENS:
            out.append(
                Chunk(
                    doc_id=doc_id,
                    chunk_index=start_index + len(out),
                    start=start_s,
                    end=end_s,
                    chunk_markdown=f"## [{_s_to_ts(start_s)} – {_s_to_ts(end_s)}]\n{body}",
                )
            )
            continue

        # oversized block: treat each visual entry and each spoken line as an
        # atomic unit, group them in time order into ≤ MAX_TOKENS sub-chunks.
        visual_entries = _parse_visual_entries(body, start_s, end_s)
        spoken = _parse_spoken_lines(body)
        units: list[tuple[str, int, int, str]] = [
            ("visual", v["start_s"], v["end_s"], v["text"]) for v in visual_entries
        ] + [("spoken", ls, le, lt) for ls, le, lt in spoken]
        units.sort(key=lambda u: (u[1], 0 if u[0] == "visual" else 1))
        # hard-split any oversized visual entry at sentence boundaries
        expanded: list[tuple[str, int, int, str]] = []
        for kind, us, ue, text in units:
            if kind == "visual" and len(text.split()) > MAX_TOKENS:
                for piece in _hard_split(text):
                    expanded.append(("visual", us, ue, piece))
            else:
                expanded.append((kind, us, ue, text))

        groups: list[list[tuple[str, int, int, str]]] = []
        cur: list[tuple[str, int, int, str]] = []
        cur_words = 0
        for kind, us, ue, text in expanded:
            w = len(text.split())
            if cur and cur_words + w > MAX_TOKENS:
                groups.append(cur)
                cur, cur_words = [], 0
            cur.append((kind, us, ue, text))
            cur_words += w
        if cur:
            groups.append(cur)

        for group in groups:
            g_start = group[0][1]
            g_end = group[-1][2]
            lines = [f"## [{_s_to_ts(g_start)} – {_s_to_ts(g_end)}]"]
            vis = [(us, ue, text) for kind, us, ue, text in group if kind == "visual"]
            spo = [(us, ue, text) for kind, us, ue, text in group if kind == "spoken"]
            if vis:
                lines.append("### Visual")
                for us, ue, text in vis:
                    lines.append(f"[{_s_to_ts(us)} – {_s_to_ts(ue)}]")
                    lines.append(text)
                    lines.append("")
            if spo:
                lines.append("### Spoken")
                for us, ue, text in spo:
                    lines.append(f"[{_s_to_ts(us)} – {_s_to_ts(ue)}] {text}")
            chunk_md = "\n".join(lines).strip()
            out.append(
                Chunk(
                    doc_id=doc_id,
                    chunk_index=start_index + len(out),
                    start=g_start,
                    end=g_end,
                    chunk_markdown=chunk_md,
                )
            )
    return out


def chunk_markdown(markdown: str, doc_id: str) -> list[Chunk]:
    """Split canonical Markdown into chunks (see module docstring)."""
    blocks = _parse_blocks(markdown)
    if not blocks:
        return []

    page_blocks = [b for b in blocks if b["kind"] == "page"]
    time_blocks = [b for b in blocks if b["kind"] == "time"]

    chunks: list[Chunk] = []
    chunks.extend(_page_chunks(page_blocks, doc_id, len(chunks)))
    chunks.extend(_time_chunks(time_blocks, doc_id, len(chunks)))
    # keep deterministic chunk_index order (page blocks first, then time blocks
    # are not interleaved in v2 — one document is one type — but keep stable)
    for i, c in enumerate(chunks):
        c.chunk_index = i
    return chunks
