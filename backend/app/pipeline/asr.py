"""Audio model client — OpenAI-compatible /v1/audio/transcriptions.

Protocol client, not "the whisper client" (C6): takes the base URL + model
name from the effective settings, posts the 16 kHz mono WAV (multipart),
retries twice on transport errors, and raises a typed :class:`AudioError`
that the ingestion orchestrator turns into the Dutch manifest message.

The response is consumed in the OpenAI verbose_json shape:
``{text, language, duration, segments: [{start, end, text, …}]}`` — segment
``start``/``end`` in **seconds** (floats). If an endpoint ever returns only
``text``, the client degrades to one un-timed segment — ingestion still
works, timestamps degrade (protocol-level fallback, not a model special-case).
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import httpx

from ..config import settings


class AudioError(RuntimeError):
    """The audio endpoint is unreachable/misconfigured/failed."""


@dataclass
class Segment:
    start_s: float
    end_s: float
    text: str


def _base_url() -> str:
    return str(settings.get("asr_base_url") or "").rstrip("/")


def _model() -> str:
    return str(settings.get("asr_model") or "")


def _timeout() -> float:
    try:
        return float(settings.get("asr_timeout_s"))
    except Exception:
        return 1800.0


def transcribe(wav_path: Path | str, lang: str) -> list[Segment]:
    """Transcribe a 16 kHz mono WAV → timed segments (seconds, float)."""
    base = _base_url()
    model = _model()
    if not base or not model:
        raise AudioError("Geen audio-URL geconfigureerd — instel via het tab Instellingen.")

    wav_path = Path(wav_path)
    if not wav_path.exists():
        raise AudioError("Het audiobestand is niet beschikbaar.")

    last_err: Exception | None = None
    for attempt in range(3):  # initial try + 2 retries (PLAN §4.5)
        try:
            with open(wav_path, "rb") as f:
                resp = httpx.post(
                    f"{base}/v1/audio/transcriptions",
                    files={"file": (wav_path.name, f, "audio/wav")},
                    data={
                        "model": model,
                        "language": lang,
                        "response_format": "verbose_json",
                    },
                    timeout=_timeout(),
                )
            if resp.status_code == 200:
                break
            if 400 <= resp.status_code < 500:
                raise AudioError(
                    f"Het audio-model gaf een fout op {base}: HTTP {resp.status_code} ({resp.text[:200]})"
                )
            raise AudioError(f"Het audio-model gaf een fout op {base}: HTTP {resp.status_code}")
        except httpx.HTTPError as e:
            last_err = e
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise AudioError(
                "Het audio-model is niet bereikbaar — controleer het adres in Instellingen."
            ) from e
    else:
        raise AudioError(
            "Het audio-model is niet bereikbaar — controleer het adres in Instellingen."
        ) from last_err

    try:
        data = resp.json()
    except Exception as e:
        raise AudioError("Het audio-model gaf een onverwacht antwoord.") from e

    segments: list[Segment] = []
    raw_segments = data.get("segments")
    if isinstance(raw_segments, list) and raw_segments:
        for s in raw_segments:
            try:
                text = (s.get("text") or "").strip()
                if not text:
                    continue
                segments.append(
                    Segment(
                        start_s=float(s.get("start") or 0.0),
                        end_s=float(s.get("end") or 0.0),
                        text=text,
                    )
                )
            except Exception:
                continue
    if not segments:
        # protocol-level fallback: a single un-timed segment
        text = (data.get("text") or "").strip()
        if text:
            segments = [Segment(start_s=0.0, end_s=float(data.get("duration") or 0.0), text=text)]
        else:
            raise AudioError("Het audio-model gaf een leeg antwoord.")
    return segments
