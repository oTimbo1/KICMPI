"""Grounded summary via the summary LLM (text-only role of Qwen3-VL-8B on llama.cpp).

Best-effort by design: any failure yields ``status: "error: …"`` (or
``"unconfigured"``) and **never blocks chunk retrieval**.

Grouped input (see ``docs/SEARCH_GROUPING.md``): the retrieved chunks are
grouped by original file before they reach the model, and the prompt
states this explicitly. Passages under one heading are *one* source
document (report, presentation, recording, …) — the model must not count
them as separate documents or events. The summary is fluent prose, not a
per-file bullet list, with inline citations.

Qwen3 is a "thinking" model; ``chat_template_kwargs.enable_thinking = false``
is sent (ignored by non-Qwen3 llama.cpp servers) so the demo gets short, fast,
grounded answers instead of burning max_tokens on hidden reasoning.
"""
from __future__ import annotations

from typing import Any

import httpx

from ..config import settings

SYSTEM_PROMPT = (
    "Beantwoord de vraag uitsluitend op basis van de meegegeven passages. "
    "De passages zijn gegroepeerd per origineel bestand. Alle passages onder "
    "één kopje komen uit datzelfde ene bestand: behandel ze als één bron, "
    "niet als meerdere aparte documenten, rapporten, presentaties, "
    "bijeenkomsten of gebeurtenissen. Eén bestand kan meerdere passages "
    "bevatten over verschillende onderdelen of onderwerpen van dat ene "
    "bestand — vat zo'n bestand dan één keer samen, in plaats van elke "
    "passage apart te tellen. Verschillende bestanden kunnen over "
    "dezelfde zaak gaan, maar veronderstel dat niet automatisch: vermeld "
    "een verband alleen als de passages dat ondersteunen, en wees voorzichtig "
    "als dat onzeker is. Schrijf een beknopt, vloeiend antwoord van maximaal "
    "8 zinnen — geen opsomming per bestand en geen herhaling van dezelfde "
    "informatie. Onderbouw elke bewering met een bronvermelding "
    "in de tekst, in de vorm [bestandsnaam, p. N] of [bestandsnaam, p. N–M] "
    "voor PDF/afbeeldingen/tekst, of [bestandsnaam, mm:ss–mm:ss] voor "
    "video/audio — gebruik de bestandsnaam en het paginabereik of tijdstip "
    "dat bij de passage staat vermeld. Schrijf altijd de werkelijke "
    "bestandsnaam in de bronvermelding, nooit het woord 'bestandsnaam' "
    "zelf. Als de passages het antwoord niet bevatten, zeg dan expliciet "
    "dat er in het corpus geen antwoord gevonden is."
)

TIMEOUT_S = 120.0
MAX_TOKENS = 1200
GROUP_MAX_TOKENS = 500  # per-file summary on expand: short by design
TEMPERATURE = 0.2

NO_CHUNKS_ANSWER = (
    "In het corpus zijn geen relevante passages gevonden voor deze vraag, "
    "dus er is geen antwoord beschikbaar."
)

NO_GROUP_ANSWER = (
    "Dit bestand bevat geen passages die relevant zijn voor deze vraag."
)

# Per-file summary (Zoeken [3]): generated lazily when a search result is
# expanded. Same grounding rules, but scoped to the one file — never
# claims about the corpus as a whole.
SYSTEM_PROMPT_GROUP = (
    "Vat samen wat dit ene bestand zegt over de vraag, uitsluitend op basis "
    "van de meegegeven passages uit dat bestand. Schrijf een beknopt, "
    "vloeiend antwoord van 2-4 zinnen over dit bestand alleen — maak geen "
    "beweringen over andere bestanden of het corpus als geheel. Onderbouw "
    "elke bewering met een bronvermelding in de tekst, in de vorm "
    "[bestandsnaam, p. N] of [bestandsnaam, p. N–M] voor PDF/afbeeldingen/"
    "tekst, of [bestandsnaam, mm:ss–mm:ss] voor video/audio — gebruik de "
    "bestandsnaam en het paginabereik of tijdstip dat bij de passage staat "
    "vermeld. Schrijf altijd de werkelijke bestandsnaam in de "
    "bronvermelding, nooit het woord 'bestandsnaam' zelf. Als de passages "
    "van dit bestand het antwoord niet bevatten, zeg dan expliciet dat dit "
    "bestand hier niets over zegt."
)

_TYPE_LABELS = {
    "pdf": "PDF",
    "video": "video",
    "audio": "audio",
    "image": "afbeelding",
    "text": "tekst",
}


def _base_url() -> str:
    return str(settings.get("summary_base_url") or "").rstrip("/")


def _model() -> str:
    return str(settings.get("summary_model") or "")


def _fmt_mmss(s: int | float | None) -> str:
    if s is None:
        return "??:??"
    total = int(s)
    h, rem = divmod(total, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"


def _location(chunk: dict[str, Any]) -> str:
    page, page_end = chunk.get("page"), chunk.get("page_end")
    if page is not None:
        return f"p. {page}–{page_end}" if page_end and page_end != page else f"p. {page}"
    if chunk.get("start") is not None:
        return f"{_fmt_mmss(chunk.get('start'))}–{_fmt_mmss(chunk.get('end'))}"
    return "zonder locatie"


def _user_message(query: str, groups: list[dict[str, Any]]) -> str:
    lines = [f"Vraag: {query}", "", "Passages, gegroepeerd per origineel bestand:"]
    for gi, group in enumerate(groups, start=1):
        type_label = _TYPE_LABELS.get(str(group.get("type", "pdf")), str(group.get("type", "pdf")))
        lines.append(
            f"## Bestand {gi} — {group.get('source', 'onbekend')} ({type_label}, "
            f"{len(group.get('chunks', []))} passage(s))"
        )
        for ci, chunk in enumerate(group.get("chunks", []), start=1):
            lines.append(f"[{gi}.{ci}] {_location(chunk)}")
            lines.append(str(chunk.get("text", "")).strip())
            lines.append("")
    return "\n".join(lines)


def summarize(
    query: str, groups: list[dict[str, Any]], *, per_group: bool = False
) -> dict[str, Any]:
    """Return ``{"status": "ok|unconfigured|error:<msg>", "model": str|None, "text": str|None}``.

    ``text`` is non-null only when ``status == "ok"``. ``groups`` is the
    grouped, internal representation from ``routers/search.py`` (chunk
    text included); empty groups → the fixed no-answer text.
    ``per_group=True`` uses the scoped, short prompt for a single file
    (the on-expand summary of one search result).
    """
    base = _base_url()
    model = _model()
    if not base or not model:
        return {"status": "unconfigured", "model": None, "text": None}
    if not groups or not any(g.get("chunks") for g in groups):
        return {
            "status": "ok",
            "model": model,
            "text": NO_GROUP_ANSWER if per_group else NO_CHUNKS_ANSWER,
        }

    body = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT_GROUP if per_group else SYSTEM_PROMPT,
            },
            {"role": "user", "content": _user_message(query, groups)},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": GROUP_MAX_TOKENS if per_group else MAX_TOKENS,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    try:
        with httpx.Client(timeout=TIMEOUT_S) as http:
            resp = http.post(f"{base}/v1/chat/completions", json=body)
            resp.raise_for_status()
            data = resp.json()
        text = (data["choices"][0]["message"].get("content") or "").strip()
        if not text:
            return {"status": "error: leeg antwoord van het model", "model": model, "text": None}
        return {"status": "ok", "model": model, "text": text}
    except httpx.HTTPError as e:
        return {
            "status": f"error: samenvatting-model niet bereikbaar ({type(e).__name__})",
            "model": model,
            "text": None,
        }
    except Exception as e:  # defensive: never break the search response
        return {"status": f"error: {type(e).__name__}: {e}", "model": model, "text": None}
