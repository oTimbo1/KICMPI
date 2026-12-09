"""App configuration: environment defaults + runtime overrides.

Two layers (see PLAN_WEBAPP_V1.md §3.1 / §5.1):
  1. **env defaults** — from the process environment (docker compose / .env).
  2. **runtime overrides** — set through the app's Settings tab, persisted to
     ``{CONFIG_DIR}/settings.json`` on the `config` Docker volume, effective
     immediately (no restart). ``None`` on PUT resets a key to its env default.

Precedence: settings.json > environment.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict


class EnvDefaults(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # app / network
    app_port: int = 8090
    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "kicmpi_documents"

    # model endpoints (defaults — overridable at runtime via Settings tab)
    # 🔒 Port 8080 on the model system is reserved (pre-existing non-RAG
    # service) — never use it.

    # Qdrant dashboard (built into the Qdrant container, published on the host,
    # see docker-compose.yml). Empty = the frontend derives it from the app's
    # own host + port 6333; set it here (or in the Settings tab) to override.
    qdrant_dashboard_url: str = ""
    embedding_base_url: str = "http://192.168.69.20:8081"
    embedding_model: str = "bge-m3"
    embed_dims: int = 1024
    summary_base_url: str = "http://192.168.69.20:8082"
    summary_model: str = "qwen3-8b"
    vlm_base_url: str = "http://192.168.69.20:8084"
    vlm_model: str = "qwen3-vl-8b"
    asr_base_url: str = "http://192.168.69.20:8083"
    asr_model: str = "Whisper-Large-v3"

    # behaviour
    embed_mock: bool = False

    # ── v2 media pipeline ────────────────────────────────────────────────
    # Video time-stamps: fixed windows (seconds) defined first — the video is
    # cut into those pieces before any content is processed (design model).
    video_window_s: int = 30
    # Explicit scene-change detection threshold (ffmpeg select/scene) —
    # scenes with a change score above this are cut; one representative frame
    # per scene is sent to the VLM.
    video_scene_threshold: float = 0.4
    # Frame width (px) for the per-scene representative frame sent to the VLM.
    # The pipeline never upscales beyond the source resolution (see the
    # orchestrator) — the effective width is min(source_width, frame_width).
    frame_width: int = 1920
    # PDF page render DPI (PyMuPDF)
    pdf_render_dpi: int = 150
    # Fallback ASR language (per-upload dropdown overrides it, §6)
    asr_lang: str = "nl"
    # Per-role HTTP timeouts (seconds)
    asr_timeout_s: int = 1800
    vlm_timeout_s: int = 120
    # VLM response cap — bounds non-terminating generation under heavy
    # model-system load (e.g. 60/64 GB unified memory on the Strix Halo).
    # Normal answers are ~200–500 tokens; 2048 tokens at ~39 t/s ≈ 55 s,
    # comfortably inside the 120 s timeout. Never truncates a healthy
    # response (see PLAN §12.3).
    vlm_max_tokens: int = 2048

    # per-type upload limits (MB) — v1's single 25 MB limit is superseded (§4.6)
    upload_max_mb_pdf: int = 100
    upload_max_mb_image: int = 100
    upload_max_mb_audio: int = 512
    upload_max_mb_video: int = 5120
    upload_max_mb_text: int = 25

    # local paths (Docker volumes)
    uploads_dir: str = "/data/uploads"
    config_dir: str = "/data/config"

    # ── translated-markdown dataset store ─────────────────────────────────
    # Every ingested file's full KicMPi Markdown (pre-chunking) is saved here
    # as {translated_dir}/{hh-mm_dd-mm-yy}/{original filename}.md — in Docker
    # this path is bind-mounted to webapp/data/ on the host (see
    # docker-compose.yml), making the files the feature side of the
    # supervised classification dataset.
    translated_dir: str = "/data/translated"
    # Timezone used for the per-ingest timestamp folder name.
    translated_tz: str = "Europe/Amsterdam"


env = EnvDefaults()

#: Keys that may be overridden at runtime (Settings tab → settings.json)
OVERRIDABLE: tuple[str, ...] = (
    "embedding_base_url",
    "embedding_model",
    "summary_base_url",
    "summary_model",
    "vlm_base_url",
    "vlm_model",
    "asr_base_url",
    "asr_model",
    "embed_mock",
    "qdrant_dashboard_url",
)


class SettingsStore:
    """Runtime overrides, persisted to ``{CONFIG_DIR}/settings.json``."""

    def __init__(self, path: Path):
        self._path = path
        self._lock = threading.Lock()
        self._overrides: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if self._path.exists():
            try:
                data = json.loads(self._path.read_text(encoding="utf-8"))
                self._overrides = {k: v for k, v in data.items() if k in OVERRIDABLE}
            except Exception:
                self._overrides = {}

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._path.with_name(self._path.name + ".tmp")
        tmp.write_text(json.dumps(self._overrides, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self._path)

    def get(self, key: str) -> Any:
        """Effective value: override if present, else the env default."""
        with self._lock:
            if key in self._overrides:
                return self._overrides[key]
            return getattr(env, key)

    def update(self, patch: dict[str, Any]) -> None:
        """Apply a partial update (None = reset to env default) and persist."""
        with self._lock:
            changed = False
            for key, value in patch.items():
                if key not in OVERRIDABLE:
                    continue
                if value is None:
                    if key in self._overrides:
                        self._overrides.pop(key)
                        changed = True
                elif self._overrides.get(key) != value:
                    self._overrides[key] = value
                    changed = True
            if changed:
                self._save()


settings = SettingsStore(Path(env.config_dir) / "settings.json")


def effective() -> dict[str, Any]:
    """All effective settings (overrides on top of env defaults)."""
    return {key: settings.get(key) for key in OVERRIDABLE}


def norm_url(url: str | None) -> str:
    """Normalise a user-entered endpoint URL (Settings tab is a UI-only surface,
    so be forgiving about pasted paths like ``…/v1/models``)."""
    url = (url or "").strip().rstrip("/")
    for suffix in ("/v1/models", "/v1/embeddings", "/v1/chat/completions", "/v1"):
        if url.endswith(suffix):
            return url[: -len(suffix)]
    return url


# ── v2 media-pipeline helpers ────────────────────────────────────────────────

#: Upload-type allow-lists (extensions). The canonical ``type`` per upload.
TYPE_EXTENSIONS: dict[str, tuple[str, ...]] = {
    "pdf": (".pdf",),
    "video": (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"),
    "image": (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tiff", ".tif"),
    "audio": (".wav", ".mp3", ".m4a", ".ogg", ".flac"),
    "text": (".txt", ".md"),
}

#: Canonical extension for a type (used to name the stored original).
TYPE_DEFAULT_EXTENSION: dict[str, str] = {
    "pdf": ".pdf",
    "video": ".mp4",
    "image": ".png",
    "audio": ".wav",
    "text": ".txt",
}

#: Per-type upload limit (MB) from env/defaults — the v1 single limit is gone.
def upload_limit_mb(doc_type: str) -> int:
    key = f"upload_max_mb_{doc_type}"
    return int(getattr(env, key))


def allowed_language(value: str | None) -> str | None:
    """Validate a per-upload ASR/header language (nl/en/de/fr)."""
    v = (value or "").strip().lower()
    return v if v in ("nl", "en", "de", "fr") else None
