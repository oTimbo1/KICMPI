"""Vision model client — OpenAI-compatible multimodal chat completions.

Protocol client, not "the Qwen3-VL client" (C6): takes the base URL + model
name from the effective settings, POSTs a base64 data URL, retries twice on
transport errors, and raises a typed :class:`VisionError` that the ingestion
orchestrator turns into the Dutch manifest message.
"""
from __future__ import annotations

import base64
import re
import time

import httpx

from ..config import settings
from .sanitize import sanitize_page_output


class VisionError(RuntimeError):
    """The vision endpoint is unreachable/misconfigured/failed."""


def _base_url() -> str:
    return str(settings.get("vlm_base_url") or "").rstrip("/")


def _model() -> str:
    return str(settings.get("vlm_model") or "")


def _timeout() -> float:
    try:
        return float(settings.get("vlm_timeout_s"))
    except Exception:
        return 120.0


def _strip_outer_fence(text: str) -> str:
    """The VLM often wraps its whole output in a single ```markdown fence —
    strip it (deterministic formatting normalization, not a model special-case).
    Handles 3+ backtick wrappers (````markdown occurs when the page itself
    contains code blocks); the closing fence must match the opening width."""
    t = text.strip()
    m = re.match(r"^(`{3,})(?:markdown|md|text)?[^\S\n]*\n(.*?)\n\1$", t, re.DOTALL)
    if m:
        return m.group(2).strip()
    return t


def describe_image(image_bytes: bytes, mime: str, prompt: str) -> str:
    """Send one image + fixed prompt to the vision endpoint → description text."""
    base = _base_url()
    model = _model()
    if not base or not model:
        raise VisionError("Geen visie-URL geconfigureerd — instel via het tab Instellingen.")

    data_url = f"data:{mime};base64,{base64.b64encode(image_bytes).decode('ascii')}"
    # Cap response length to bound non-terminating generation (e.g. under
    # heavy model-system load).  Normal answers are ~200–500 tokens;
    # 2048 at ~39 t/s ≈ 55 s, well inside the 120 s timeout.
    body = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
        "temperature": 0.2,
        "max_tokens": int(settings.get("vlm_max_tokens")),
    }

    last_err: Exception | None = None
    for attempt in range(3):  # initial try + 2 retries
        try:
            with httpx.Client(timeout=_timeout()) as http:
                resp = http.post(f"{base}/v1/chat/completions", json=body)
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    text = (data["choices"][0]["message"].get("content") or "").strip()
                except Exception as e:
                    raise VisionError("Het visie-model gaf een onverwacht antwoord.") from e
                if not text:
                    raise VisionError("Het visie-model gaf een leeg antwoord.")
                # deterministic output cleaning (loop cut, fabricated image
                # embeds, HTML comments, meta-noise, fence balance) — see
                # sanitize.py for what and why
                return sanitize_page_output(_strip_outer_fence(text))
            # non-200: do not retry on client errors (4xx) — retrying won't help
            if 400 <= resp.status_code < 500:
                raise VisionError(
                    f"Het visie-model gaf een fout op {base}: HTTP {resp.status_code} ({resp.text[:200]})"
                )
            raise VisionError(f"Het visie-model gaf een fout op {base}: HTTP {resp.status_code}")
        except httpx.HTTPError as e:
            last_err = e
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise VisionError(
                "Het visie-model is niet bereikbaar — controleer het adres in Instellingen."
            ) from e
    raise VisionError(
        "Het visie-model is niet bereikbaar — controleer het adres in Instellingen."
    ) from last_err
