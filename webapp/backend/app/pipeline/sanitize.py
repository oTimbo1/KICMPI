"""Deterministic post-processing of VLM page output.

The vision model transcribes page text reliably, but its raw output has four
recurring defects (systematically observed across the ingested corpus):

1. **Fabricated image embeds** — ``![alt](https://via.placeholder.com/…)`` and
   friends. The model cannot know real URLs, and this pipeline never serves
   images for Markdown, so embed *targets* are always dead. The *alt text*,
   however, often carries the only transcription of logos, client names and
   figure labels — in a RAG corpus proper nouns beat noise concerns, so
   meaningful alt text is kept as prose. Only pure generic descriptors
   ("Logo", "Original image 3", single-letter badges) are dropped.
2. **HTML comments** (``<!-- Image: … -->``) used as a sink for figure
   descriptions — invisible when rendered, yet still chunked. Descriptive
   comments are unwrapped into visible prose; coordinate/bbox-only comments are
   noise and removed.
3. **Degeneration loops** on dense pages (word clouds, wide tables, map
   legends): a token, line, n-gram or whole block repeated until the token cap
   truncates the page. Detected and cut with an honest placeholder — a loop
   must never poison a whole document. Three detectors, cheapest first:
   identical line runs → identical token/n-gram runs → arbitrary-period block
   repetition (an 81-token city cycle, for example).
4. **Conversion meta-noise** — ``*Note: the image is not included…*``,
   ``**Page Number**: 8``, prompt-echo blocks ("Table Description: Not
   applicable"), ``## Reading Order`` trails.

The sanitizer is deliberately conservative: it removes unhostable artifacts and
cuts loops, but never rewrites transcribed text. Prompt-level guards
(``prompts.py``) are the first line of defence; this module is the guarantee.
"""
from __future__ import annotations

import re

#: A run of this many consecutive identical lines is a degeneration loop.
_LINE_RUN = 8
#: A run of this many consecutive identical tokens / n-grams is a loop.
_TOKEN_RUN = 12
#: n-gram widths checked for consecutive repetition (e.g. "4.1 mm," ×N).
_NGRAMS = (4, 3, 2, 1)
#: Block-periodicity detector: blocks of _PERIOD_MIN_BLOCK.._PERIOD_MAX_BLOCK
#: tokens repeated back-to-back (e.g. a 27-bullet city cycle ×8, or a 200-token
#: figure description ×4). A loop is _PERIOD_REPS repetitions — but only when
#: the block is substantial (_MIN_BLOCK_TRIPLE), or 2 repetitions of a large
#: block (_MIN_BLOCK_PAIR): a verbatim 64+ token repeat is degenerate on any
#: real slide, while two identical short table rows in a legitimate confusion
#: matrix or action list must survive.
_PERIOD_MIN_BLOCK = 8
_PERIOD_MAX_BLOCK = 256
_PERIOD_REPS = 3
_MIN_BLOCK_TRIPLE = 24
_MIN_BLOCK_PAIR = 64

#: pure generic alt-text descriptors ("Logo", "Original image 3",
#: "Ground truth 1") carry no information; everything else survives as prose
_NOISE_ALT_RE = re.compile(
    r"^(?:"
    r"(?:logos?|logotypes?|images?|imgs?|fotos?|photos?|pictures?|afbeeldingen?|"
    r"illustraties?|illustrations?|icons?|iconen?|graphics?|screenshots?|"
    r"schermafdrukken?|charts?|diagrams?|graphs?|grafieken?|tables?|tabellen?|"
    r"figures?|figuren?|plots?|videos?|films?)\s*[0-9ivx]*"
    r"|(?:original|sample|example|voorbeeld|test|train|validation|predicted)"
    r"\s+(?:images?|imgs?|fotos?|photos?|pictures?|afbeeldingen?|screenshots?|"
    r"figures?|figuren?|plots?|charts?|diagrams?|tables?|tabellen?)\s*[0-9ivx]*"
    r"|ground[ _-]?truth\s*[0-9ivx]*"
    r")!?$",
    re.IGNORECASE,
)
_SINGLE_CHAR_RE = re.compile(r"[A-Za-z][+-]?")

_PLACEHOLDER = "(pagina-uitvoer afgebroken — herhaling gedetecteerd)"
_EMPTY_PLACEHOLDER = "(geen bruikbare inhoud — afbeeldingsverwijzingen verwijderd)"

_IMG_EMBED_RE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
_IMG_BROKEN_RE = re.compile(r"!\[([^\]]*)\]")
#: unterminated "![…" artifacts — the model merges an embed and a comment
#: ("![Image description: … -->"); the prose inside is kept
_UNTERM_IMG_RE = re.compile(r"!\[\s*([^\]\n]*?)\s*(?:-->)?\s*(?=$|\n)", re.MULTILINE)
#: redundant figure labels once the alt/prose is visible
_IMG_LABEL_RE = re.compile(
    r"^(image description|image|diagram|figure|figuur|photo|picture|afbeelding|"
    r"footer|header)\s*:\s*",
    re.IGNORECASE,
)
_HTML_COMMENT_RE = re.compile(r"<!--(.*?)-->", re.DOTALL)
_FENCE_LINE_RE = re.compile(r"^\s*```", re.MULTILINE)
_BBOX_RE = re.compile(r"\(\s*\d+\s*,\s*\d+\s*,")

#: lines that are pure conversion meta-noise. "Note:" lines are only removed
#: when they talk about the conversion (image/markdown/…) — a slide that
#: legitimately starts a footnote with "Note:" is real content and stays.
_META_LINE_RES = (
    re.compile(
        r"^\s*[*_]*\s*Note\s*[*_]*\s*[:.].*\b(image|images|markdown|conversion|placeholder|embed|embeds|link|links|URL)\b",
        re.IGNORECASE,
    ),
    re.compile(r"^\s*[*_]*\s*(Page Number|Pagina)\s*[*_]*\s*:?\s*\d*\s*[*_]*\s*$", re.IGNORECASE),
    re.compile(r"^\s*\*\*(Table|Diagram|Code|Image)\s+Description\*\*\s*:\s*(Not applicable|None|No\b)", re.IGNORECASE),
    re.compile(r"^\s*\*Gradient:.*\*\s*$"),
)
_READING_ORDER_RE = re.compile(r"^#{1,3}\s*Reading Order\s*$", re.IGNORECASE)


def sanitize_page_output(text: str) -> str:
    """Clean one VLM page response: cut loops → strip meta/embeds/comments →
    balance code fences. Never raises; never rewrites real transcription."""
    if not text or not text.strip():
        return text
    text = _neutralize_repetition(text)
    text = _strip_meta_noise(text)
    text = _unwrap_html_comments(text)
    text = _strip_image_embeds(text)
    text = _balance_fences(text)
    if not text.strip():
        return _EMPTY_PLACEHOLDER
    return text


# ── loop detection ────────────────────────────────────────────────────────────

def _neutralize_repetition(text: str) -> str:
    """Remove degeneration repetitions while preserving real content.

    Semantics (uniform for all three detectors): keep the FIRST unit of the
    run (it may correspond to real slide content — e.g. the first pass of a
    map legend), drop the repeated units, and keep whatever follows the run.
    If the run consumed the rest of the page (the classic token-cap loop,
    possibly ending mid-token), the tail is replaced with an honest
    placeholder instead. Re-scans after each hit (loop → content → loop)."""
    for _ in range(8):
        hit = _find_line_run(text) or _find_token_run(text) or _find_periodic_run(text)
        if hit is None:
            return text
        start, unit_end, run_end = hit
        head, unit, tail = text[:start], text[start:unit_end], text[run_end:]
        trailing = tail.strip()
        # a run that ate the page ends in nothing — or in the fragment of a
        # token the cap cut mid-word ("…verst"). Real trailing content
        # contains a line break or is a substantial passage.
        eof_like = "\n" not in trailing and len(trailing) < 40
        if eof_like:
            kept = (head + unit).rstrip()
            return f"{kept}\n\n{_PLACEHOLDER}\n" if kept else f"{_PLACEHOLDER}\n"
        if tail and not tail[:1].isspace() and unit and not unit[-1:].isspace():
            tail = " " + tail
        text = head + unit + tail
    return text


def _find_line_run(text: str) -> tuple[int, int, int] | None:
    """First run of >= _LINE_RUN consecutive identical non-empty lines
    (empty table rows, repeated blocks). Returns (run_start, first_unit_end,
    run_end) char offsets, or None."""
    lines = text.split("\n")
    offsets: list[int] = []  # char offset of each line start
    pos = 0
    for ln in lines:
        offsets.append(pos)
        pos += len(ln) + 1
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        j = i
        while j + 1 < len(lines) and lines[j + 1].strip() == stripped:
            j += 1
        if j - i + 1 >= _LINE_RUN:
            run_start = offsets[i]
            unit_end = offsets[i] + len(lines[i])
            run_end = offsets[j + 1] if j + 1 < len(lines) else len(text)
            return run_start, unit_end, run_end
        i = j + 1
    return None


def _find_token_run(text: str) -> tuple[int, int, int] | None:
    """First run of >= _TOKEN_RUN consecutive repetitions of a 1–4 token n-gram
    (word loops, "4.1 mm,"-style multi-token loops, inline "| | | |" runs).
    Returns (run_start, first_unit_end, run_end) char offsets, or None."""
    toks = [(m.group(0), m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    seq = [t[0] for t in toks]
    n_tok = len(seq)
    for n in _NGRAMS:
        if n_tok < n * _TOKEN_RUN:
            continue
        i = 0
        while i + n * _TOKEN_RUN <= n_tok:
            gram = seq[i : i + n]
            reps = 1
            while (
                i + (reps + 1) * n <= n_tok
                and seq[i + reps * n : i + (reps + 1) * n] == gram
            ):
                reps += 1
            if reps >= _TOKEN_RUN:
                end = _absorb_partial(seq, i + reps * n, seq[i : i + n])
                return toks[i][1], toks[i + n - 1][2], toks[end - 1][2]
            i += n * reps
    return None


def _find_periodic_run(text: str) -> tuple[int, int, int] | None:
    """First repetition of an arbitrary-length block: the smallest period
    p (_PERIOD_MIN_BLOCK.._PERIOD_MAX_BLOCK tokens) whose block appears
    back-to-back _PERIOD_REPS times (or twice when p >= _MIN_BLOCK_PAIR).
    Returns (run_start, first_unit_end, run_end) char offsets, or None."""
    toks = [(m.group(0), m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    seq = [t[0] for t in toks]
    n_tok = len(seq)
    for p in range(_PERIOD_MIN_BLOCK, min(_PERIOD_MAX_BLOCK, n_tok // 2) + 1):
        limit = n_tok - 2 * p
        i = 0
        while i <= limit:
            # cheap prefilter before the (longer) slice comparisons
            if seq[i] == seq[i + p] and seq[i : i + p] == seq[i + p : i + 2 * p]:
                block = seq[i : i + p]
                reps = 2
                while i + (reps + 1) * p <= n_tok and seq[i + reps * p : i + (reps + 1) * p] == block:
                    reps += 1
                if not (reps >= _PERIOD_REPS and (reps >= 4 or p >= _MIN_BLOCK_TRIPLE)
                        or (reps == 2 and p >= _MIN_BLOCK_PAIR)):
                    i += 1
                    continue
                end = _absorb_partial(seq, i + reps * p, block)
                return toks[i][1], toks[i + p - 1][2], toks[end - 1][2]
            i += 1
    return None


def _absorb_partial(seq: list[str], end: int, unit: list[str]) -> int:
    """Extend a run end over a trailing *partial* repetition of ``unit``.

    The token cap cuts degeneration mid-unit (e.g. ``"verwerking`` missing its
    closing quote), leaving fragments that the repetition counter never sees.
    Absorbing them keeps the loop tail out of the "real content" check."""
    n_tok = len(seq)
    for k in range(min(len(unit) - 1, n_tok - end), 0, -1):
        if seq[end : end + k] == unit[:k]:
            return end + k
    return end


# ── artifact stripping ────────────────────────────────────────────────────────

def _embed_to_prose(m: re.Match) -> str:
    """Keep alt text as prose — it is often the only transcription of a logo,
    client name or figure label. Drop pure generic descriptors."""
    alt = _IMG_LABEL_RE.sub("", m.group(1).strip())
    if not alt or _NOISE_ALT_RE.match(alt) or _SINGLE_CHAR_RE.fullmatch(alt):
        return ""
    return alt


def _strip_image_embeds(text: str) -> str:
    """Remove image embeds — every URL target is fabricated (the pipeline hosts
    no images for Markdown). Substantial alt text survives as prose."""
    text = _IMG_EMBED_RE.sub(_embed_to_prose, text)
    text = _IMG_BROKEN_RE.sub(_embed_to_prose, text)  # bracket-only artifacts
    text = _UNTERM_IMG_RE.sub(_embed_to_prose, text)  # "![… -->" artifacts
    # collapse lines left empty by embed removal
    text = re.sub(r"^[ \t]*\n", "\n", text, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", text)


def _unwrap_html_comments(text: str) -> str:
    """Turn ``<!-- … -->`` into visible prose: descriptive comments are kept
    (they were real figure descriptions, just invisible); bbox/coordinate-only
    comments are noise and removed."""

    def _replace(m: re.Match) -> str:
        inner = m.group(1).strip()
        if not inner or _BBOX_RE.search(inner):
            return ""
        # labels like "Image:" / "Diagram:" are redundant once visible
        inner = _IMG_LABEL_RE.sub("", inner)
        return inner

    return _HTML_COMMENT_RE.sub(_replace, text)


def _strip_meta_noise(text: str) -> str:
    """Drop conversion meta-noise lines and trailing "## Reading Order" sections."""
    lines = text.split("\n")
    out: list[str] = []
    in_reading_order = False
    for ln in lines:
        if _READING_ORDER_RE.match(ln):
            in_reading_order = True  # the trail runs to the end of the page
            continue
        if in_reading_order:
            continue
        if any(r.match(ln) for r in _META_LINE_RES):
            continue
        out.append(ln)
    return "\n".join(out)


def _balance_fences(text: str) -> str:
    """Close an odd number of ``` fences so one stray fence cannot swallow the
    rest of the page (observed: 10 pages hidden inside a single open fence)."""
    if len(_FENCE_LINE_RE.findall(text)) % 2 == 1:
        return text.rstrip("\n") + "\n```\n"
    return text