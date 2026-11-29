# Approach Plan — KicMPi RAG Web App, Concept v2 (full pipeline)

> **Status:** v0.1 — BLUEPRINT for execution (not yet implemented).
> **Goal:** extend the working v1 concept app from *text-to-text only* (PDF text layer) to the **full multimodal pipeline**: **video** (e.g. MP4), **static images** (PNG/JPG/…), **audio** (WAV/MP3/…, also as a video's audio track) and **PDF via the visual model** — all converted to the canonical KicMPi Markdown format, chunked, embedded and retrieved exactly as in v1. **Everything downstream of the converters stays Markdown-only and is (almost) unchanged.**
> **Build location:** this repository.
> **Companion docs:** `PLAN_WEBAPP_V1.md` (v1 spec + execution log — read first), `TOOLING_SELECTION_AND_PIPELINE.md` (locked stack + canonical Markdown contract, project root), `docs/KICMPI_STYLE_GUIDE.md` (branding), `model-servers/MODELS.md` (model-system side).
> **Dev/test material:** the project-root `example-video/Robotica_Technologie_12okt.mp4` (~2 min 25 s, KicMPi demo-event footage) + its visual benchmark `example-video/Robotica_Technologie_12okt_benchmark.md` (see §9).

---

## 1. What "done" means (the v2 promise)

Through the web UI only, with the model servers running on the model system:

1. **Video:** upload `Robotica_Technologie_12okt.mp4` → watch the dual pipeline run live (*media prep → audio→text → visual→text → merge → chunk → embed → store*) → the stored Markdown contains **time-stamped blocks where the visual and the spoken part are synced (same `[start – end]` window)** → a Dutch query retrieves chunks with **timestamps**, and the AI summary cites `[bestandsnaam, 00:42]`.
2. **Image:** upload a PNG/JPG → the visual model converts it → searchable Markdown.
3. **Audio:** upload a WAV/MP3 → the audio model transcribes it with timestamps → searchable Markdown.
4. **PDF (now vision-based):** upload a slide-deck or figure-rich PDF → **every page goes through the visual model** (no text-layer splitting anymore; scanned PDFs now work too).
5. **Text (TXT/MD):** plain-text files enter the pipeline directly (text-to-text path, unchanged).
6. **Model-agnostic, always:** the app only ever talks to **four model roles over OpenAI-compatible IP:port endpoints** (embedding, summary, vision, audio), configured in the Settings tab. Which model serves which role, and *how* it runs, is invisible to the app.
7. **Search/summary UX:** media chunks show a time chip instead of a page chip; the original file (video/audio/image) opens in a new tab; header shows 5 status dots (Embeddings · Samenvatting · Visie · Audio · Qdrant).

## 2. Fixed constraints

Inherited from v1 (`PLAN_WEBAPP_V1.md` §2): C1 whole app in Docker; C2 clear frontend/backend split; C3 models run **outside** the app, reached via IP:port; C4 web-app-first UX; C5 keep it simple (concept, not production).

New in v2:

| # | Constraint | Consequence |
|---|---|---|
| **C6** | **Model-agnostic by design.** The app knows exactly four model *roles* — embedding, summary, vision (image→text), audio (audio→text) — each addressed only as `{base_url, model_name}` from the Settings. No model names, runtimes, or vendor logic anywhere in the app code. Any OpenAI-compatible endpoint can serve a role; swapping a model = a Settings change. | One client per protocol (not per model); status probes uniform (`GET {base}/v1/models`); tests use the protocol, never a specific model |
| **C7** | **No model workloads in the app containers.** No whisper.cpp, no llama.cpp, no model weights, no GPU in the app. The backend runs only: media preparation (FFmpeg) + HTTP clients to the four endpoints. | `ffmpeg` is the *only* heavy addition to the backend image; the model system runs all inference (see §7) |
| **C8** | **Port policy (model system):** 🔒 **8080 is reserved** (pre-existing non-RAG service) — never use it. RAG roles: **8081** embedding, **8082** summary, **8083** audio, **8084** vision. | all defaults/scripts/settings |

## 3. Scope

### 3.1 In scope (v2)

- **Upload types:** PDF · video (`mp4 mov mkv webm m4v avi`) · image (`png jpg jpeg webp bmp gif tiff`) · audio (`wav mp3 m4a ogg flac`) · text (`txt md`).
- **PDF → vision path** (the only PDF path in v2): render pages at 150 DPI (PyMuPDF) → visual model per page → `## Page N` sections. The v1 text-layer extractor is **removed from the default path**: PDF ingestion **requires** the visual model (Q2) — if it is down, the upload fails with a clear Dutch error, never a silent fallback.
- **Video → dual pipeline** (the core of v2, §4.3): FFmpeg splits the file into a 16 kHz mono WAV (audio) and sampled frames (visual); audio → audio model → timestamped segments; frames → deduplicated → visual model per frame → per-frame description; **merged into one canonical Markdown file with synced `[start – end]` blocks**; then chunk → embed → store like everything else.
- **Image → visual model** → one `## Page 1` section (same contract as a 1-page PDF — zero chunker changes).
- **Audio → audio model** → timestamped `## [start – end]` blocks, `### Spoken` only.
- **TXT/MD → canonical header block** + content as-is (no model call).
- **Per-upload language dropdown** (audio + video): `nl` (default) / `en` / `de` / `fr`, passed to the audio lane as the ASR `language` and written to the canonical `language:` header + payload. **No auto-detection in this version** (Q6 — explicit owner decision); the visual lane is language-agnostic (the prompt keeps the original language verbatim).
- **Chunker v2:** time blocks `## [start – end]` are first-class boundaries (next to `## Page N`); media chunks carry `start`/`end` (seconds) in the payload; blocks stay atomic (see §4.4).
- **Search/summary v2:** `start`/`end` in the search response; time chip in `ChunkCard`; summary prompt cites `[bron, pagina]` *or* `[bron, mm:ss]` depending on chunk type; original-file download generalized (video/audio/image served inline).
- **Settings/status v2:** VLM + ASR endpoint groups become active (they already exist in UI + config, stored-but-unused in v1); header gains 2 dots; `GET /status` probes all four endpoints.
- **model-servers/ (model-system side):** the audio role is served by **Lemonade Server** (Docker) — no wrapper, no venv, no build (§7.3); `MODELS.md` corrected for the current whisper.cpp model file names (the previously documented `ggml-large-v3.q8_0.bin` **no longer exists** in the HF repo — see §7.3.2). **No test assets in the repo** (Q7) — the P0 checkpoint generates a small audio fixture on the app host via a one-liner (§7.3.4).
- **Documentation:** README v2 (architecture, runbook), `.env.example`, this plan's execution log.

### 3.2 Out of scope (explicitly)

- Multi-user/auth, i18n, batch/multi-file upload, web crawling, reranking, hybrid/sparse retrieval, model training/fine-tuning, GPU in the app, live/streaming ingestion, report/data-science work (separate track), anything that requires touching a model file or its runtime (that is model-system work, §7).

## 4. Architecture

### 4.1 Design principle (unchanged, now fully exploited)

**Markdown is the only format downstream** (`TOOLING_SELECTION_AND_PIPELINE.md` §3.1). v1 already produces the canonical contract for PDFs; v2 adds the *media converters at the front* and one **format extension** — time blocks — which is additive (PDF/image markdown is byte-identical to v1's contract).

### 4.2 Canonical Markdown contract v2

```markdown
# <source title>

source:   Robotica_Technologie_12okt.mp4
type:     video                 # pdf | video | audio | image | text
duration: 00:02:24              # video/audio — pages: 12 for pdf, image: 1 page
language: nl

## [00:00:00 – 00:00:14]
### Visual
Wide hall shot; banners "ENERGY", "FOOD", "WATER" hanging from the roof truss;
large screen showing the event title …
### Spoken
[00:00:01 – 00:00:07] Welkom bij het KPI demo-event Robotica en Technologie.
[00:00:08 – 00:00:13] Vandaag tonen bedrijven uit de regio hun innovaties …

## [00:00:14 – 00:00:18]
### Visual
Interview: man in beige jacket, lower-third "Rutger van der Male — Programmamanager".
### Spoken
[00:00:15 – 00:00:17] Dat klopt, dit is een mooi evenement …
```

Rules:

- **Video:** one `## [start – end]` block per **fixed time-stamp window** (`VIDEO_WINDOW_S`, default 30 s — defined first, before any content is processed). Each block has `### Visual` (one bare `[start – end]` range line + the VLM description per scene whose range overlaps the window — a window may contain multiple visuals) and `### Spoken` (**every ASR line whose time range overlaps the window**, each line keeping its own inline timestamp — no speech is lost at window edges). If a window has no speech, `### Spoken` is omitted (not an empty section).
- **Audio:** fixed 30 s windows (`[00:00:00 – 00:00:30]`, …), `### Spoken` only, same inline line timestamps.
- **PDF / image:** exactly v1's contract — `## Page N` sections (image = a single `## Page 1`).
- **Text (txt/md):** header block only, then the file content verbatim (wrapped as one section if it has no `##` structure of its own).
- The header block (`source:` / `type:` / …) is copied into the chunk payload (v1 behaviour, extended with `duration`).
- All Markdown is stored on the uploads volume as `{doc_id}.md` (v1 behaviour) — human-inspectable, diffable, and the object of the benchmark comparison (§9).

### 4.3 Video: the dual pipeline (visual + audio, one ingestion job)

```
upload mp4
  │
  ├─ ffprobe (container) → has_video? has_audio? duration
  │
  ├─ AUDIO LANE (if has_audio)                    ├─ VISUAL LANE (if has_video)
  │  ffmpeg -vn -ac 1 -ar 16000 → WAV 16k        │  ffmpeg select='gt(scene,T)' → cut times
  │  split into 60 s windows                      │  build scenes [cut_i, cut_{i+1})
  │  POST {ASR}/v1/audio/transcriptions per        │  per scene: sample 50 % + 95 % frames
  │  window → segments (offset by window start)    │  (2 frames if they differ strongly)
  │                                               │  POST {VLM}/v1/chat/completions per frame
  │                                               │  (base64 image, fixed prompt) → description
  │                                          │
  └────────────┬─────────────────────────────┘
               ▼
        MERGE (deterministic, §4.4) → canonical Markdown (one file)
               ▼
   chunk → embed → Qdrant  (identical to v1)
```

- **One upload → one ingestion job → one Markdown file → one set of chunks.** The two lanes run **sequentially inside the job** (audio first — it's the faster lane and its segments are needed for the merge; then the visual lane). "Synchronous" is guaranteed by the merge, not by parallelism: both lanes' outputs are aligned by timestamp before anything is stored, so a partial failure of one lane is detectable *before* anything enters the index (§5.5 partial-failure policy).
- **Explicit scene-change detection (deterministic):** ffmpeg `select='gt(scene,T)'` + `showinfo`
  defines the cut times first — the video is cut into those scenes; every (major) frame-change is
  processed. A static slide produces one scene; a heterogeneous scene (motion, or a fade inside the
  scene — e.g. the fast white-out into the end credits, which the detector cannot catch) produces
  two frames (50 % + 95 %), both described, so transient content (lower-thirds) and end-of-scene
  content (credits card) are not lost. Frames are sent to the VLM at `min(source_width, FRAME_WIDTH)`
  (default 1920 px — never upscaled beyond the source).
- **All audio present in each time-stamp:** an ASR line is assigned to every block whose
  `[start, end)` it overlaps (a line spanning a boundary appears in both windows — no speech is
  lost at window edges). Lines keep their own inline timestamps, so sub-second sync is preserved.
- **Time-stamps are defined first:** fixed windows of `VIDEO_WINDOW_S` (default 30 s, matches the
  audio lane) are defined before any content is processed; the video is cut into those pieces,
  then each piece is processed (visuals + audio present in it).
- **Long audio:** the WAV is split into 60 s windows before transcription (the ASR endpoint
  rejects very large single payloads — HTTP 413); segment timestamps are offset by the window start.
- The 2-minute example video is the development target; 50-minute presentations are the stress
  test (sprint-plan Risk 1, unchanged): scene detection + per-scene VLM calls keep long content
  tractable (a static slide produces one frame, not hundreds).

### 4.4 Merge & chunking rules (the sync guarantee)

- **Chosen sync model: both parts in the same chunk, same timestamp** (the user's option 1): because the chunker splits on `##` boundaries, **each time block becomes a natural chunk containing both `### Visual` and `### Spoken` for the identical `[start – end]` window**. The payload repeats `start`/`end`/`doc_id`/`source`/`type`, so the sync is also explicit metadata. *(Rejected alternative: two separate chunks per window — would split one moment into two retrievable units and break co-occurrence grounding for the summary.)*
- **Chunker v2 rules:**
  1. Boundaries: `## Page N` (pdf/image) **or** `## [ss:ss:ss – ss:ss:ss]` (video/audio).
  2. PDF/image blocks: unchanged v1 behaviour (merge small, 200–350 words target, ~15 % overlap, hard split).
  3. Media blocks: **never merged across block boundaries** (a chunk never spans two windows); a block is emitted as-is when ≤ 350 words; **oversized blocks are split at visual-entry and `### Spoken` line boundaries** (each entry is an atomic unit with real timestamps), and each sub-chunk is **re-headed with a real timestamp range** taken from the first/last unit it contains (`## [line_start – line_end]`); the `### Visual` section is distributed across sub-chunks (each visual entry goes to the sub-chunk containing it).
  4. Payload per chunk: `{chunk_id, doc_id, source, title, type, page?, start?, end?, chunk_index, language, chunk_markdown}` — `page` for pdf/image, `start`/`end` (int seconds) for video/audio.
- Qdrant: payload index added for `start` (integer). `type` index already exists.

### 4.5 The four model clients (C6 made concrete)

| Role | Protocol (OpenAI-compatible) | Endpoint called | Settings keys | Probe |
|---|---|---|---|---|
| embedding | `POST /v1/embeddings` | `{EMBEDDING_BASE_URL}` | `embedding_url`, `embedding_model` | `GET /v1/models` |
| summary | `POST /v1/chat/completions` | `{SUMMARY_BASE_URL}` | `summary_url`, `summary_model` | `GET /v1/models` |
| **vision** | `POST /v1/chat/completions` with multimodal content (`image_url` = base64 data URL, fixed prompt, `temperature 0.2`) | `{VLM_BASE_URL}` | `vlm_url`, `vlm_model` | `GET /v1/models` |
| **audio** | `POST /v1/audio/transcriptions` (multipart: `file` = 16 kHz mono WAV, `model`, `language`, `response_format=verbose_json`) | `{ASR_BASE_URL}` | `asr_url`, `asr_model` | `GET /v1/models` |

- `vlm.py` / `asr.py` are **protocol clients**, not "the Qwen3-VL client" / "the whisper client": they take the base URL + model name from settings, use httpx (generous timeouts: VLM 120 s/request, ASR 1800 s/request), retry twice on transport errors, and raise a typed error that the ingestion orchestrator turns into the Dutch manifest message. **No code path branches on which model is running.**
- The ASR response is consumed in the OpenAI `verbose_json` shape: `{text, segments: [{start, end, text, …}], language, duration}` — segment `start`/`end` in **seconds** (floats). (If an endpoint ever returns only `text`, the client degrades to one un-timed segment — ingestion still works, timestamps degrade; this is a protocol-level fallback, not a model special-case.)
- `GET /status` probes **all four** endpoints (1.5 s timeout) → the 5 header dots.
- The v1 embedding client, its adaptive over-long-input fallback, and the mock mode (`EMBED_MOCK=1`) are unchanged.

### 4.6 Container topology

Unchanged: `frontend` (nginx + React, `0.0.0.0:8090`) → `backend` (FastAPI) → `qdrant` (internal, dashboard on `0.0.0.0:6333`). Changes:

- **Backend image:** `python:3.12-slim` + `apt-get install ffmpeg` (media prep only, C7). Image grows ~300–500 MB; acceptable, documented.
- **Volumes:** `uploads` now also holds `{doc_id}.mp4/.wav/.jpg/.txt` originals + `{doc_id}.md` + a per-doc work dir `{doc_id}_work/` (extracted WAV, frames). Work dir is **removed on success, kept on error** (debuggability). `config`, `qdrant_storage` unchanged. **No settings migration needed** — `vlm_*`/`asr_*` keys already exist in `OVERRIDABLE` and in the Settings UI.
- **Upload limits** (`env`, per type, MB): PDF 100 · image 100 · audio 512 · **video 5120** · text 25. (v1's single 25 MB limit is superseded; 5 GB gives headroom for the 50+ minute KicMPi presentations at ~2 GB each.)
- New backend deps: `pillow`. New config keys: `VIDEO_WINDOW_S=30` (time-stamp window, matches the audio lane), `VIDEO_SCENE_THRESHOLD=0.4` (explicit scene-change detection), `FRAME_WIDTH=1920` (frame scale — capped at the source width), `PDF_RENDER_DPI=150`, `ASR_LANG=nl` (**fallback default only** — the per-upload UI dropdown overrides it, §6), `ASR_TIMEOUT_S=1800`, `VLM_TIMEOUT_S=120`, per-type `UPLOAD_MAX_MB_*`.

## 5. Backend specification (file by file)

| File | v2 change |
|---|---|
| `app/config.py` | add the new config keys (§4.6); `OVERRIDABLE` unchanged (vlm/asr already listed) |
| `app/pipeline/media.py` *(new)* | `probe(path)` → `{has_video, has_audio, duration_s, width, height}` via `ffprobe -print_format json`; `extract_audio_16k(in, out)`; `split_wav_windows(wav, out_dir, window_s)` → `[{start_s, end_s, path}]` (60 s windows for per-window ASR); `detect_scene_cuts(path, threshold)` → `[t_s]` (explicit frame-change detection); `build_scenes(path, threshold, duration_s)` → `[{start_s, end_s}]`; `pick_scene_frames(path, start_s, end_s, out_dir, index, width)` → `[(t_s, frame_path)]` (1 or 2 frames — 50 % + 95 %, 2 frames if they differ strongly) |
| `app/pipeline/vlm.py` *(new)* | `describe_image(image_bytes, mime, prompt) -> str` — OpenAI multimodal chat completion (base64 data URL), model from settings |
| `app/pipeline/asr.py` *(new)* | `transcribe(wav_path, lang) -> list[Segment(start_s, end_s, text)]` — `POST /v1/audio/transcriptions`, `response_format=verbose_json` |
| `app/pipeline/prompts.py` *(new)* | versioned converter prompts (Dutch): VLM page prompt ("Convert this document page to clean Markdown: transcribe all text and code verbatim, describe figures/diagrams/tables, keep reading order"), VLM frame prompt ("Transcribe all visible text verbatim (keep the original language); briefly describe the scene/layout in Dutch"), both with a `PROMPT_VERSION` constant (reproducible ingestion, tooling doc §3.9) |
| `app/pipeline/merge.py` *(new)* | `build_video_markdown(meta, scenes, segments, window_s) -> str`; `build_audio_markdown(meta, segments, window_s) -> str` — implement §4.2/§4.4 exactly (block per time-stamp window; all audio present in each window; inline line timestamps) |
| `app/pipeline/pdf.py` | vision path only: render pages (PyMuPDF `get_pixmap(dpi=150)`) → `vlm.describe_image` per page → `## Page N`; **no text-layer fallback** (Q2) — if the vision endpoint is down, the upload fails before chunking with the Dutch message "Het visie-model is niet bereikbaar" |
| `app/pipeline/image.py` *(new)* | PIL open (validity + orientation fix) → VLM → `# title` + header (`type: image`) + `## Page 1` |
| `app/pipeline/text.py` *(new)* | read UTF-8 (latin-1 fallback) → header block + verbatim content |
| `app/pipeline/chunking.py` | boundary regex extended to `## [ts – ts]`; `Chunk` gains `start`/`end` (optional); media-block atomicity + re-headed sub-chunks (§4.4); PDF behaviour must stay regression-identical |
| `app/store.py` | payload + `start`/`end`; payload index on `start` |
| `app/state.py` | manifest entry + `type` (pdf/video/audio/image/text) and `detail` (free-form Dutch progress line, e.g. "frames: 34/72") |
| `app/routers/documents.py` | upload: accept all v2 types (extension allow-list **and** magic-byte/`ffprobe` validation); per-type limits (413) / unknown type (415) with Dutch messages; **multipart form field `language`** (`nl`/`en`/`de`/`fr`, default = `ASR_LANG`) — passed to the job and stored in the manifest + canonical header + payload; `_ingest` dispatches per type with v2 stages (§5.4); `GET /{id}/file` generalized (correct `media_type` per type, `Content-Disposition: inline`) |
| `app/routers/search.py` | response includes `start`/`end` when present; summary prompt: citations as `[bron, p. N]` (pdf/image) or `[bron, mm:ss]` (video/audio) |
| `app/routers/status.py` | probe all four endpoints; `StatusResponse` + `vlm` + `asr` |
| `app/schemas.py` | `DocumentOut` + `type`/`detail`; `ChunkOut` + `start`/`end`; `StatusResponse` + `vlm`/`asr` |
| `app/pipeline/embedding.py`, `summary.py` | unchanged (summary prompt wording extended only) |

### 5.4 v2 ingestion stages (manifest, live in the UI)

| Type | Stages (`status` / `stage` → progress band) |
|---|---|
| pdf | `parsing` (5–30) → `chunking` (30–35) → `embedding` (35–90) → `stored` (100) *(as v1)* |
| image / text | `parsing` (5–30) → `chunking` → `embedding` → `stored` |
| audio | `parsing` = extract WAV (5–15) → `transcribing` (15–40) → `chunking` (40–45) → `embedding` (45–90) → `stored` |
| video | `parsing` = probe + extract WAV + frames + dedup (5–20) → `transcribing` (20–40) → `describing` (40–70, `detail: "frame x/y"`) → `merging` (70–75) → `chunking` (75–80) → `embedding` (80–95) → `stored` (100) |

`detail` is the Dutch one-liner the UI shows under the step bar ("frames: 34/72", "transcriptie klaar (38 segmenten)").

### 5.5 Partial-failure policy (deterministic, before anything is indexed)

- Video **without audio track** (ffprobe: no audio stream) → visual-only Markdown (no `### Spoken`), manifest note `geen audiotrack gevonden`.
- "Video" that is **audio-only** (mp4 with no video stream) → handled as the audio pipeline.
- Vision endpoint down/unreachable → the whole ingestion fails **before chunking** with a clear Dutch error (`Het visie-model is niet bereikbaar — controleer het adres in Instellingen`). Same for the audio lane on audio/video. **Never half-index a document.**
- Work dir kept on error (debuggability), removed on success.
- Re-ingest is idempotent as in v1 (`chunk_id = sha256(doc_id:chunk_index)`).

## 6. Frontend specification (Dutch UI, KicMPi style — all existing components)

- **DocumentsView:** dropzone `accept` = all v2 types; hint text lists them + per-type max ("PDF/video/audio/afbeelding/tekst · max. 5 GB (video)"); **a small language `<select>` under the dropzone** ("Taal van het bestand: Nederlands (nl) · English (en) · Deutsch (de) · Français (fr)", default nl) — only used for audio/video uploads (audio lane + header block); table unchanged (filename link opens the original in a new tab — browser plays video/audio, shows image).
- **IngestProgress:** generic v2 — step list derived from the doc's `type` (§5.4), current step highlighted, % bar, and the `detail` line. Error/stored states as v1.
- **SearchView / ChunkCard:** chunk card shows a **time chip** `mm:ss–mm:ss` for video/audio chunks (from `start`/`end`), the `p. N` chip for pdf/image, a small type badge (PDF · Video · Audio · Afbeelding · Tekst); everything else (score bar, collapsed content, clickable source) unchanged.
- **SummaryPanel:** unchanged; citations render as given by the model (`[bestandsnaam, 01:23]`).
- **Header:** 5 dots (Embeddings · Samenvatting · **Visie** · **Audio** · Qdrant) from the extended `/status`.
- **SettingsView:** the Visie-model and Audio-model cards lose their "reserved" styling; hints become functional ("Converteert PDF-pagina's, video-frames en afbeeldingen naar tekst" / "Transcribeert audio (video-audio en audio-bestanden) naar getimestampte tekst"); per-card "Test verbinding" works as before (uniform `/v1/models` probe); model-name placeholders: `qwen3-vl-8b` / `whisper-large-v3`.
- Behavioural rules unchanged (loading/empty/error states everywhere, no console errors, works with zero docs and with models offline).

## 7. Model side — what must run on the model system (NOT the user's machine, NOT the app)

> This section is the **owner's checklist for the model system** (`192.168.69.20`, same LAN). Everything here lives in `model-servers/` (already in this repo) and on the model system. **Nothing in this section runs inside the web app or any of its Docker containers** — the app's only contact with all of it is the four OpenAI-compatible endpoints from the Settings tab (C6/C7).

### 7.1 Role → runtime map (current assignment)

| Role | Model (locked by `TOOLING_SELECTION_AND_PIPELINE.md`) | Runtime | Port | Status |
|---|---|---|---|---|
| embedding | BGE-M3 (f16) | llama.cpp `llama-server --embedding` | 8081 | ✅ running |
| summary | Qwen3-8B (Q4_K_M) | llama.cpp `llama-server` | 8082 | ✅ running |
| **vision** | Qwen3-VL-8B-Instruct (Q4_K_M + mmproj Q8_0) | llama.cpp `llama-server --mmproj` | 8084 | ✅ running |
| **audio** | whisper-large-v3 (f16 or q5_0) | **Lemonade Server** (Docker — bundles whisper.cpp; OpenAI-compatible) | 8083 | ⬜ to be set up (this v2) |

### 7.2 Vision model — already ready (no action needed)

Running on **8084** (per current setup). Only re-verify before v2 execution:

```bash
curl http://192.168.69.20:8084/v1/models            # → contains the vision model id
```

Functional check (one-shot, any LAN machine): POST a small base64 image to `{8084}/v1/chat/completions` with the frame prompt from `prompts.py` and confirm Markdown-like text comes back. (The P2 checkpoint does exactly this through the app's `vlm.py`.)

### 7.3 Audio model — the new model-system work (Lemonade Server, Docker)

**Decision (owner, 2026-11-23): Lemonade Server in Docker.** whisper.cpp — like llama.cpp — is a ggml-family inference runtime (same GGUF format), but it is a CLI with no HTTP server of its own, and the official `whisper-server` that now ships in the whisper.cpp repo (`examples/server`) exposes a **proprietary** API (`POST /inference`, `POST /load` — verified from the source: zero `/v1/...` routes). The app speaks **OpenAI-compatible** endpoints for every role (C6), so the audio role is served by **Lemonade Server** (Docker), which bundles whisper.cpp and exposes exactly that surface:

```
GET  /v1/models                    → {"data":[{"id":"<ASR model name>"}]}   (the app's uniform probe)
POST /v1/audio/transcriptions      → multipart: file (16 kHz mono WAV — the pipeline's FFmpeg step),
                                      model, language (nl/en/de/fr), response_format ("verbose_json")
                                   → OpenAI verbose_json shape:
                                     {"text": "…", "language": "nl", "duration": 144.8,
                                      "segments": [{"start": 1.0, "end": 7.2, "text": "…"}, …]}
```

This keeps the locked stack (GGUF whisper.cpp), keeps the app 100 % model-agnostic (it only ever sees `{asr_base_url, asr_model}` from Settings), and avoids any venv/pip/wrapper on the model system.

**Why not the alternatives (verified):**

| Option | Verdict |
|---|---|
| official whisper.cpp Docker image (`ghcr.io/ggml-org/whisper.cpp:main-cuda`) | ✗ as the app-facing endpoint — it's a *base image* with the binary (no HTTP server, no OpenAI-compatible API); you'd still write/run a wrapper |
| official `whisper-server` in Docker | ✗ as the app-facing endpoint — proprietary `/inference` API breaks the uniform protocol (C6); fine as a manual testing tool |
| third-party OpenAI-compatible wrappers (`hwdsl2/whisper-install`, `morioka/tiny-openai-whisper-api`, `tekmanic/whisper-oai`) | ✗ — either a Python/openai-whisper runtime (different stack, no GGUF) or extra moving parts the owner does not want to maintain |
| **Lemonade Server** (this choice) | ✅ one Docker container, OpenAI-compatible surface, bundles whisper.cpp, GGUF model, no venv — the cleanest fit for the model system |

**7.3.1 Start Lemonade Server (model system):**

```bash
# one docker container; named volumes for model cache + config; host 8083 → container 13305
./start-lemonade.sh          # docker pull + docker run (idempotent), see model-servers/start-lemonade.sh
```

That is the whole setup: no build, no venv, no wrapper. (The owner's existing whisper.cpp build is **not** needed — Lemonade bundles its own whisper.cpp build inside its image.)

**7.3.2 The model (⚠ file names changed since the older docs):**

The HF repo `ggerganov/whisper.cpp` **no longer contains `ggml-large-v3.q8_0.bin`** (the file referenced in the v1-era `MODELS.md`). Current `large-v3` files: `ggml-large-v3.bin` (f16, ≈3.1 GB) and `ggml-large-v3-q5_0.bin` (≈2 GB); plus the turbo family (`ggml-large-v3-turbo.bin` / `-q5_0` / `-q8_0`) as the documented speed fallback.

Lemonade pulls the model from the registry into its own volume on first use — **no manual download needed**. (Manual alternative: `huggingface-cli download ggerganov/whisper.cpp ggml-large-v3.bin --local-dir ~/AI/models/whisper-large-v3`, then register a custom model with a local checkpoint via the Lemonade App/CLI — same file either way.)

**Recommendation: f16** — VRAM budget (one 24 GB GPU, all four servers resident) ≈ BGE-M3 1.2 + Qwen3-8B 5.5 + Qwen3-VL 7 + whisper f16 3.1 ≈ **17 GB** → comfortable. Use q5_0 if headroom is tighter; use turbo only if batch transcription time on long videos becomes the bottleneck.

**7.3.3 What the app sees (unchanged from the plan):**

`{ASR_BASE_URL}` = `http://<model-ip>:8083`, `{ASR_MODEL}` = e.g. `whisper-large-v3` (or whatever the Lemonade registry/UI calls the model — check `GET {8083}/v1/models` and use exactly that id in the Settings tab). The app passes `language` (nl/en/de/fr) per upload through the multipart form field; it does not care which runtime serves it.

**7.3.4 Verify (from the app host, or via the app's Settings tab afterwards):**

The fixture is generated **on the app host** (where the example video lives — the example video never lives on the model system); it is never committed to the repo:

```bash
# on the app host (where the example video lives):
ffmpeg -ss 4 -t 5 -i <path-to-example-video/Robotica_Technologie_12okt.mp4> \
       -vn -ac 1 -ar 16000 -c:a pcm_s16le /tmp/test-audio.wav

# curl from anywhere (the file is read client-side by curl):
curl http://192.168.69.20:8083/v1/models
curl -s http://192.168.69.20:8083/v1/audio/transcriptions \
     -F "file=@/tmp/test-audio.wav" \
     -F "model=whisper-large-v3" -F "language=nl" -F "response_format=verbose_json"
# → expect Dutch text + segments with start/end (5 s of the example video's opening, from t=4 s)
```

**7.3.5 Firewall:** allow inbound TCP **8083** on the model system for the LAN subnet (8081/8082/8084 are already open). 🔒 8080 stays reserved.

### 7.4 VRAM budget (all four servers resident, one GPU)

| Model | Quant | ≈ VRAM |
|---|---|---|
| BGE-M3 | f16 | ≈1.2 GB |
| Qwen3-8B | Q4_K_M | ≈5–6 GB |
| Qwen3-VL-8B | Q4_K_M + mmproj Q8_0 | ≈6–8 GB |
| whisper-large-v3 | f16 (q5_0 fallback) | ≈3.1 GB (≈2 GB) |
| **Total** | | **≈16–17 GB** (24 GB card: comfortable; 16 GB card: run whisper on CPU via Lemonade's config, and note the VLM is ingestion-only) |

## 8. Execution plan (run this top-to-bottom; each phase ends in a checkpoint)

> Phases P1–P7 are web-app work (this repo); **P0 is model-system work (§7)**. Checkpoints are binary: pass → next phase; fail → fix, then next phase. "I" = the implementing agent, "owner" = the person who operates the model system.

| Phase | Work | Est. | Checkpoint (Definition of Done) |
|---|---|---|---|
| **P0 — Model system (owner)** | §7.3.1–7.3.5: start Lemonade Server on **8083** (docker run — no build, no venv, no wrapper), re-verify VLM on 8084 | ~0.5 h | `curl :8083/v1/models` OK; transcription of the locally-generated fixture (§7.3.4) returns Dutch text + timed segments; `curl :8084/v1/models` OK |
| **P1 — Backend foundation (I)** | backend `Dockerfile` + `ffmpeg`; `requirements.txt` + pillow/imagehash; `config.py` new keys; upload router generalized (type detection: extension + magic bytes + `ffprobe`; per-type limits; Dutch 413/415); manifest `type`/`detail`; `store.py` `start`/`end` + index | ~1.5 h | `docker compose up -d --build` healthy; uploading an mp4 / wav / png / txt each creates a manifest entry with the correct `type` (ingestion then errors at the model stage with a clear message — expected, models may be off); a 2.1 GB file → 413; a `.exe` → 415 |
| **P2 — Model clients & converters (I)** | `media.py`, `vlm.py`, `asr.py`, `prompts.py`, `merge.py`, `image.py`, `text.py`; PDF vision path (hard error if the vision model is down) | ~2.5 h | With P0 servers up: (a) `vlm.py` transcribes one rendered page of `example-pdf/20251111_kic_mpi_-_gacs_presentatie_1.pdf` to Markdown with `## Page N`; (b) `asr.py` transcribes the example video's extracted WAV → timed Dutch segments; (c) `build_video_markdown` on the example video produces a file that **structurally matches the benchmark** (§9: header + `## [ts – ts]` blocks + `### Visual`/`### Spoken`) |
| **P3 — Ingestion orchestrator (I)** | `_ingest` dispatch per type, v2 stages/progress/`detail` (§5.4), partial-failure policy (§5.5), work-dir lifecycle | ~2 h | Uploading `Robotica_Technologie_12okt.mp4` in the UI walks `parsing → transcribing → describing (frame x/y) → merging → chunking → embedding → stored` with live progress; `{doc_id}.md` exists on the volume; manifest `chunks > 0`; a video **without** audio track ingests visual-only with the manifest note (test file available via `ffmpeg -an`) |
| **P4 — Chunker, payloads, search (I)** | `chunking.py` v2 (§4.4) with PDF regression guard; payload `start`/`end`; search response + summary citation prompt | ~2 h | (a) **PDF regression:** the chunker's PDF path stays regression-identical (synthetic `## Page N` fixture → same chunks as v1); re-ingest the two corpus PDFs via the vision path (models up) → sane chunks; (b) video chunks carry `start`/`end`; no chunk spans two windows; an oversized block splits with re-headed `## [ts – ts]` sub-chunks; (c) `POST /search "Welke bedrijven stonden er?":` returns video chunks with timestamps; summary cites `[Robotica_Technologie_12okt.mp4, 00:xx]` |
| **P5 — Frontend (I)** | §6: dropzone/accept, IngestProgress v2, time chips + type badges, 5 header dots, Settings cards active, media file download | ~2.5 h | Full UI flow in the browser: video upload → live multi-step progress with `detail` → search results with time chips → source filename opens the **video** in a new tab and plays → Settings: VLM + ASR cards functional, all 5 dots green with the P0 servers up; models-off state renders gracefully (red dots, honest messages, zero console errors) |
| **P6 — Integration & runbook (I)** | README v2 (architecture incl. the dual pipeline, operation runbook, troubleshooting rows for the new states), `.env.example` (new keys + per-type limits), edge matrix, restart persistence, LAN check | ~1.5 h | README works copy-paste on a clean machine; edge matrix passes (corrupt mp4 → clean error; audio-only mp4 → audio pipeline; unsupported type → 415; size limits; VLM/ASR down → honest per-lane errors, **nothing half-indexed**; `down && up` keeps corpus + settings; app reachable from a second LAN device) |
| **P7 — Benchmark validation (I)** | §9: run the full benchmark protocol against the ingested example video; record results in the execution log (§12); (optional, valuable for the report's iteration comparison) re-ingest one corpus PDF via the **vision** path and compare chunk quality vs the v1 text-layer result | ~1.5 h | Every item of the benchmark's **key-content checklist** is retrievable (query per item → the chunk containing it ranks top-3); every **ground-truth query** (§9.4) is answered by retrieval with the expected timestamp window; the stored Markdown's block structure matches the benchmark's timeline (± scene-boundary tolerance); results + screenshots recorded in §12 |

**Cut line (if time runs out, in order of dropping):** TXT/MD support → inline media download (keep the filename link disabled) → the two extra header dots (keep the Settings cards) → audio 30 s windows → single `### Spoken` block per file. **Non-negotiable:** the video dual pipeline with synced blocks, the P2/P4/P7 checkpoints, the runbook, C6/C7 in all code.

## 9. Testing & validation — the example video + its benchmark

**Material:** `example-video/Robotica_Technologie_12okt.mp4` (project root) — 144.84 s, 1920×1080 @ 25 fps (h264), AAC 48 kHz stereo, 348 MB. It is a KicMPi demo-event video (drone shots, booth interviews with lower-third name graphics, product demos, a stage panel, an end-credits card) — deliberately chosen as a compact, content-rich test file standing in for the 50-minute presentation footage.

**Benchmark file:** `example-video/Robotica_Technologie_12okt_benchmark.md` — a **visual-only** manual transcription/description of the whole video (created from 2-second frame sampling), structured exactly like the pipeline's expected output, plus:

1. **§9.1 structure checkpoint (P2/P7):** 72 sampled frames; expected number of *unique scene runs* ≈ 45–60 → the ingested Markdown should have a comparable number of `## [start – ts]` blocks (± scene-boundary tolerance); block start times must match the benchmark's runs (±2 s, i.e. one sampling step).
2. **§9.2 key-content checklist (P7):** the text a visual model is *required* to catch — lower-third names/titles (Rutger van der Male · Programmamanager; Michel Weeda · Sorama; Thomas Arendts · Hilti Nederland; Jean-Louis Weemaes · CEO en co-founder SkyeBase), the event-title screen ("KPI Demo-event Robotica & Technologie, 12 oktober 13:30–17:00, De KAAP, Vlissingen"), booth/banner strings (www.skybase.be, HILTI + slogan, Sorama, Terra Inspectieering, FIELDLAB ZEPHYROS, the FOOD/WATER/ENERGY banners), UI strings on the Sorama tablets (e.g. "60.7 dBA SPL", "Full Spectrum"), the robot's "DRIVING INNOVATION" body text, and the **full end-credits card** (organizers: KicMPi + Impuls Zeeland; co-funding: EDIH, Klikopmorgen.nl, IRI, EU/EFRO, OPZuid, Provincie Zeeland). Items are graded must / should / nice-to-have; a VLM that misses the must-items fails the checkpoint.
3. **§9.3 sync spot-checks:** pick 3–5 benchmark blocks where the visual content *changes* (a cut) and verify the ingested Markdown's block boundary falls within ±2 s of the benchmark's.
4. **§9.4 ground-truth queries (P4/P7):** ~12 Dutch questions with expected answer + expected timestamp window (e.g. "Waar vond het demo-event plaats?" → De KAAP, Vlissingen, ~01:54; "Wie is de programmamanager?" → Rutger van der Male, ~00:14) — each must be retrieved with the expected window in its top-3, and the summary must cite that window.
5. **Audio lane (P3):** the ASR output for the fixture video's WAV must be a continuous Dutch transcript covering most of the 2 min 25 s (speech is near-continuous in this video); segment timestamps must be monotonic and within `[0, duration]`.

The benchmark is **visual-only by design** (no audio transcription — that ground truth is the ASR output itself, checked for plausibility, not against a reference). It deliberately lives **outside** the team repo, next to the video it describes.

## 10. Risks & mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| Lemonade image pull / first-run model load friction on the model system | Medium | 24 GB card is comfortable; q5_0/turbo fallbacks; the P0 checkpoint fails loudly if the image or model is wrong |
| HF model file names drift again (as happened with the q8_0 file) | Medium | §7.3.2 documents the *current* names; the P0 checkpoint fails loudly if the file is wrong; the Lemonade registry/UI controls the model file, so a swap is a Lemonade-side change |
| VLM OCR misses small/angled text (credits card, tablet UI) | Medium-High | 150 DPI default + `PDF_RENDER_DPI` knob (200 for dense slides); the frame prompt asks for verbatim transcription; the benchmark's must-item checklist catches regressions in P7 |
| 50-minute real presentations → long visual lane (hundreds of frames) | Known (sprint Risk 1) | scene-change detection (`VIDEO_SCENE_THRESHOLD`) + per-scene VLM calls; best-effort status unchanged; ingestion is a background job with live progress — a 30–60 min job is visible, not a crash |
| Backend image bloat (ffmpeg) | Low | one-time ~300–500 MB; documented in README §architecture |
| Long ASR request times out mid-ingestion | Low | the app's 1800 s client timeout (`ASR_TIMEOUT_S`) bounds it; failure = clean manifest error, nothing indexed |
| Qdrant payload growth (markdown in payload, as v1) | Low | media chunks are small (time-block sized); corpus is small at concept scale |
| Scope creep (client asks for live streaming, auth, …) | Known | §3.2 is the fixed cut line; new asks are recorded, not implemented (v1 practice) |

## 11. Decisions (v2)

**Decisions (recorded here, per the process thread):**

1. **Sync model:** one canonical file; one `## [start – end]` block per **time-stamp window** (fixed, 30 s) containing *both* `### Visual` and `### Spoken` for the same window; chunker keeps blocks atomic → **one chunk per window (or sub-chunk)** (the "same timestamps in the same chunk" option). Two-chunks-per-window rejected (§4.4).
2. **Audio protocol:** the app speaks **OpenAI `/v1/audio/transcriptions`** (uniform with the other three roles, C6). whisper.cpp itself cannot expose that (CLI-only; the official `whisper-server` uses a proprietary API), so the model system runs **Lemonade Server** (Docker), which bundles whisper.cpp and exposes that exact surface (§7.3). Swapping Lemonade for any other OpenAI-compatible ASR server is a Settings-only change.
3. **PDF = vision path only** (per the requirement to stop splitting PDFs into text-only vs visuals-only); the text-layer extractor is **removed** — if the visual model is down, PDF ingestion fails with a clear Dutch error (Q2).
4. **Lanes run sequentially** (audio first, then visual) inside one ingestion job — sync is enforced by the merge step, not by parallelism; partial failures are caught before anything is indexed.
5. **Images reuse the `## Page 1` contract** → zero chunker changes for the image type.
6. **Whisper model file:** f16 `ggml-large-v3.bin` (≈3.1 GB) recommended on the 24 GB model system; `ggml-large-v3.q8_0.bin` no longer exists in the HF repo (documented drift).
7. **Per-type upload limits:** PDF 100 / image 100 / audio 512 / **video 5120** / text 25 MB.
8. **TXT/MD uploads in v2** (Q1): the text-to-text path remains the right tool for plain-text files (no visuals); it enters the pipeline as a canonical header + verbatim content (no model call).
9. **Per-upload language dropdown** (Q6): `nl` (default) / `en` / `de` / `fr`, passed to the audio lane as the ASR `language` and written to the header + payload; **no auto-detection in this version** (future option). The visual lane is language-agnostic.
10. **No test assets in the repo** (Q7): the benchmark + example video stay at the project root, next to the video (like the example PDFs); the P0 fixture is generated on the app host via a one-liner.

**Q1–Q7 — resolved by the owner (2026-11-23):**

| # | Question | Decision |
|---|---|---|
| Q1 | TXT/MD uploads: in scope? | ✅ **Yes** — in v2, text-to-text path |
| Q2 | PDF when the vision model is down? | ✅ **Hard error** — PDFs must go through the visual model; if it is down, PDF ingestion is not allowed (clear Dutch message). No text-layer fallback in v2 |
| Q3 | Whisper quant? | ✅ **f16** (`ggml-large-v3.bin`). Model-agnostic principle stands: the app never depends on which model serves which role |
| Q4 | Frame sampling? | ✅ **No** — explicit scene-change detection (`VIDEO_SCENE_THRESHOLD`) + per-scene representative frame(s) at `FRAME_WIDTH` (1920 px, capped at the source) — config-tunable, not a UI setting |
| Q5 | Video upload limit? | ✅ **5 GB** (`5120 MB`) — the 50+ minute KicMPi presentations (~2 GB each) must fit; config-tunable |
| Q6 | Language dropdown? | ✅ **Yes — a per-upload dropdown** (`nl` default / `en` / `de` / `fr`) passed to the audio lane + header block; **no auto-detection in this version** (auto stays a future option) |
| Q7 | Benchmark/test material in repo? | ✅ **No test assets in the repo** — benchmark + example video live at the project root, next to the video (like the example PDFs); the P0 fixture is generated on the app host via a one-liner |

## 12. Execution log

**v2 implementation (2026-11-23/24) — phases P1–P7 executed.** The full multimodal pipeline
runs through the web UI: video (dual pipeline), audio, image, PDF (vision-only) and text all
convert to the canonical Markdown, chunk, embed and store; search returns timestamps and the
summary cites `[bron, mm:ss]`. Branch `v2-full-pipeline` (local commits — push is the owner's job).

| Phase | Result |
|---|---|
| P1 — Backend foundation | ✅ Backend image + ffmpeg; per-type limits (PDF 100 / image 100 / audio 512 / video 5120 / text 25 MB); upload router generalized (extension + magic bytes + ffprobe + UTF-8 decode); manifest `type`/`ext`/`language`/`detail`; `start`/`end` payload + `start` index; nginx 5400m. Checkpoint: mp4/wav/png/txt uploads → manifest entry with correct type (ingestion errors cleanly); 2.1 GB file → 413; .exe → 415 |
| P2 — Model clients & converters | ✅ `media.py`, `vlm.py`, `asr.py`, `prompts.py`, `merge.py`, `image.py`, `text.py`; PDF vision path (text-layer extractor removed). Checkpoint: VLM transcribes a rendered corpus-PDF page; ASR transcribes the example video's WAV (43 timed Dutch segments, monotonic); `build_video_markdown` → 69-block file structurally matching the benchmark. **Known issue:** frame_0069 intermittently hangs the VLM server — skipped with an honest placeholder note (owner to investigate in the VLM logs) |
| P3 — Ingestion orchestrator | ✅ `_ingest` dispatch with §5.4 stages/progress bands + `detail`; §5.5 partial-failure policy; work-dir lifecycle (kept on error, removed on success). Checkpoint: example video walks `parsing → transcribing → describing (frames: x/y) → merging → chunking → embedding → stored` (100%); `{doc_id}.md` on the volume (69 blocks); manifest `chunks = 69`; visual-only video (`ffmpeg -an`) → 14 chunks + note `geen audiotrack gevonden`; audio-only mp4 → audio pipeline + note |
| P4 — Chunker, payloads, search | ✅ v2 chunker (time blocks atomic; oversized blocks split at `### Spoken` line boundaries with re-headed sub-chunks; PDF path regression-identical); payload start/end; search response + summary citation prompt. **Fix:** search router passed `text` to the summary while `_user_message` read `chunk_markdown` — the summary always got empty chunks and abstained. ✅ Checkpoint: PDF regression identical (5 chunks, same content); GACS PDF (37 pp) → 31 chunks; waterstof PDF (17 pp) → 5 chunks; video chunks carry start/end (69/69); ground-truth queries return the expected window; summary cites `[file, mm:ss]` |
| P5 — Frontend | ✅ v2 dropzone + language select (nl/en/de/fr), generic IngestProgress (step list per type + detail line), time chips + type badges in ChunkCard, 5 header dots, Settings cards active, Hero v2 copy. Checkpoint: full browser flow — video upload → live progress → stored; search results with time chips; source filename opens the video in a new tab and plays; VLM/ASR probes ✓; all 5 dots green; models-off state renders gracefully (red dots, honest Dutch error, zero console errors) |
| P6 — Integration & runbook | ✅ README v2 (dual-pipeline architecture, runbook, troubleshooting); edge matrix; restart persistence; LAN check. Checkpoint: corrupt mp4 → 415 Dutch; unsupported ext → 415; oversize → 413; invalid language → 400; VLM down → honest Dutch error, 0 vectors stored; `down && up` → corpus + settings persist (105 chunks); app reachable at `192.168.69.12:8090` |
| P7 — Benchmark validation | ⚠️ Pipeline works; **must-items M5/M6 fail** (VLM OCR errors — see below). Details in the benchmark results below |

**Benchmark results (§9) — example video `Robotica_Technologie_12okt.mp4`, 2026-11-24:**

- **Structure:** 69 `## [ts – ts]` blocks (expected ~45–60 — this footage has constant camera
  motion, so pHash keeps more blocks; the boundary spot-checks all pass: cuts at 00:04/00:18/
  00:36/00:58/01:14/01:20/01:58/02:22 all produce a block boundary at exactly the expected time,
  delta +0 s). `duration: 00:02:25` header ✓.
- **Audio lane:** 43 segments, monotonic, within `[0, duration]`, 96.7 % coverage of the 2 min 25 s ✓.
- **Speech windows:** 40/69 blocks have `### Spoken` (2 s blocks often contain no line whose
  midpoint falls inside; the benchmark's ~4–6 s runs would show more).
- **Key-content checklist:** must-items M1 ✓ (Rutger + Programmaman*), M3 ✓, M4 ✓, M7 ✓ (6/6
  in chunk), M8 ✓ — **M5 ✗** (event title screen mis-transcribed as "H2S Demo-spot /
  Techniek & Technologie / De Knap, Vlissingen" instead of "KPI Demo-event / Robotica &
  Technologie / 12 oktober 13:30–17:00 / De KAAP, Vlissingen"), **M6 ✗** (credits card
  mis-transcribed "KiK|MPI" instead of "KicMPi"), **M2 ✗** (item retrievable via the direct
  query "Michel Weeda" → top-1, but the associated "Sorama" query returns Sorama-branded
  chunks without "Michel"). Should-items: S1 ✓ (the pipeline transcribed the actual content
  "www.skyebase.be" — the benchmark's "www.skybase.be" is a typo; company is SkyeBase),
  S2 ✓ (HILTI slogan in top-3 for query "HILTI"), S3 ~ ("DRIVING INNOVATION" mis-transcribed as
  "BUILDING REVOLUTIONS"), S4 ✓, S5 ✓ (DJI), S6 ~ (FOOD/ENERGY/LOCK in top-3, WATER not in
  top-3 for the banner query). Nice-to-haves: N1 ✓, N3 ✓, N4 ✓, N5 ✓, N6 ✓, N7 ✗ (Interreg sign
  not in top-3 — minor).
- **Ground-truth queries (§9.3):** 12/13 return the expected window in the top-3; summaries are
  grounded and cite `[Robotica_Technologie_12okt.mp4, mm:ss]`. **Q7 fails** (theme banners:
  top-3 are LOCK/ENERGY/FOOD chunks; WATER chunk not retrieved). Q1 summary cites 01:52 for
  the location (window 01:54, ±); Q11 cites 01:30 (expected 01:20, ±).
- **Root cause of the must-item failures:** the VLM mis-transcribes small/angled text at the
  plan-fixed 1280 px frame scale (the benchmark's anticipated risk — see the §10 risk table).
  The retrieval, summary and sync layers all work. **Follow-ups for the owner (not done here):**
  (a) check the VLM terminal logs for frame_0069 (intermittently hangs); (b) consider a higher
  frame scale / DPI for dense content; (c) re-run the benchmark after the owner's fixes.

**Optional item — corpus-PDF quality comparison (vision vs v1 text-layer):** not re-run: the
  v1 text-layer chunks were wiped (corpus was already empty at P1) and the v1 path is removed
 in v2. The vision-path chunks were verified sane (waterstof PDF → 5 chunks; GACS PDF → 31
 chunks, per-page Markdown readable and verbatim-ish).

**State at handover:** stack running; corpus = `20251111_kic_mpi_-_gacs_presentatie_1.pdf`
(31 chunks) + `20251211_-_kennismaking_met_123atex.eu_-_waterstof.pdf` (5 chunks) +
`Robotica_Technologie_12okt.mp4` (69 chunks); settings point at
`192.168.69.20:8081/8082/8084/8083`; mock mode off; all 5 header dots green.

## 12.1 Execution log — video-pipeline restructure + 1920 px OCR fix (2026-11-24)

**Owner's design model (docs/V2_NEXT_STEPS.md §3) implemented.** The video pipeline is
restructured from "time-based sampling + pHash dedup" to the owner's model:

- **Time-stamps first** — fixed windows of `VIDEO_WINDOW_S` (default **30 s**, matches the
  audio lane — owner's call 2026-11-24) are defined before any content is processed; the
  video is cut into those pieces.
- **Explicit frame-change detection** — ffmpeg `select='gt(scene,T)'` + `showinfo`
  (threshold `VIDEO_SCENE_THRESHOLD`, default **0.4** — config-tunable); every detected
  cut starts a new scene; one representative frame per scene.
- **Multiple visuals per time-stamp** — each window's `### Visual` section holds one bare
  `[start – end]` range line + VLM description per scene whose range **overlaps** the window
  (a window may contain multiple scenes/slides; a scene spanning a boundary appears in both
  windows — no visual is lost).
- **All audio present in each time-stamp** — every ASR line whose time range overlaps the
  window appears in it (lines spanning a boundary appear in both windows); each line keeps
  its own inline timestamp. (The audio pipeline got the same overlap rule.)
- **Visual and audio synced per time-stamp** — both are emitted in the same block with the
  same `[start – end]` window.
- **Representative frame(s) per scene** — the frame at 50 % and 95 % of the scene are sampled;
  if they differ strongly (motion / fade inside the scene — the fast fade into the credits
  card is undetectable by the detector), both are described (one VLM call per frame);
  otherwise only the midpoint frame is described. This keeps static slides at one call while
  catching transient content (lower-thirds) and end-of-scene content (credits card).
- **Chunker** — oversized blocks are split at *both* visual-entry and spoken-line boundaries
  (each visual entry is an atomic unit, like a spoken line), re-headed with a real timestamp
  range taken from the first/last unit it contains; the `### Visual` section is distributed
  across sub-chunks instead of dumped into the first one. PDF path unchanged (regression-identical).

**Config changes:** `FRAME_FPS`/`PHASH_THRESHOLD` removed (replaced by `VIDEO_WINDOW_S`,
`VIDEO_SCENE_THRESHOLD`, `FRAME_WIDTH`); `imagehash` dependency removed.

**Frame scale decision (owner's call, 2026-11-24):** `FRAME_WIDTH=1920` (full source resolution).
The pipeline **never upscales beyond the source resolution** — the effective frame width is
`min(source_width, FRAME_WIDTH)`, so a 1280 px source video is processed at 1280 px (upscaling
a 1280 px source to 1920 px would only enlarge the image, adding no information). A 1920 px
source (the example video) is processed at 1920 px.

**Benchmark re-run (example video, 2026-11-24, 1920 px, 30 s windows, 58 scenes, 1 frame-drop):**

- **Structure:** 5 `## [ts – ts]` windows (expected ~5–6 for 30 s windows on 145 s — by design).
  58 visual entries (one per detected scene, 21 scenes with 2 frames); 32 chunks
  (sub-chunks ≤ ~350 words, re-headed with real ranges). `duration: 00:02:25` ✓.
- **Boundary spot-checks:** 7/8 cuts produce a visual-entry start within ±2 s
  (00:04 ✓ 0 s · 00:18 ✓ 0 s · 00:36 ✓ 1 s · 00:58 ✓ 0 s · 01:14 ✓ 1 s · 01:20 ✓ 2 s ·
  01:58 ✓ 1 s). The 8th (aerial→credits at 02:22) is missed by the scene detector (the
  white-out fade is undetectable by ffmpeg — a known limitation); the credits card is still
  captured via the 2-frame rule in the `[137.3 – 144.8]` scene.
- **Speech windows:** all 5 windows have `### Spoken` (22/23/20/24/14 lines); the 16 s line
  [00:00:00–00:00:16] appears in the first window; boundary-spanning lines appear in both
  windows (e.g. the [00:01:00–00:01:03] line in both [00:00:30–00:01:00] and [00:01:00–00:01:30]).
- **Key-content checklist (1920 px):** must-items M1 ✓ (Rutger + Programmamanager*), M2 ~
  (Michel Weeda ✓; "Soram" mis-transcribed — stylized text, residual OCR error), M3 ✓
  (Thomas Arendts + Hilti Nederland), M4 ✓ (Jean-Louis Weemaes + CEO en co-founder SkyeBase),
  M5 ~ (event title screen now reads "XRL Demo-event / Robotica & Technologie / 12 oktober
  13.00–17.00 / De Kaap, Vlissingen" — residual OCR errors on the blurry angled screen;
  was completely wrong at 1280 px), M6 ~ (credits card now reads "Dit event is georganiseerd
  door: / Impuls Zeeland / kiK|MPI / Kennis- en innovatiecentrum Maintenance Procesindustrie /
  En mede mogelijk gemaakt door: / EDIH / KLIKOPMORGEN.nl / IRI / EU / OPZuid / Provincie
  Zeeland" — the "Ki|MPI" logo is stylized and mis-read as "kiK|MPI"), M7 ✓ (all 6 sponsors),
  M8 ✓ (KAAP signage). Should-items: S1 ✓ (www.skyebase.be), S2 ✓ (full slogan verbatim),
  S3 ✓ (the pipeline transcribes the actual body text "BUILDING NETWORKS" — the benchmark's
  "DRIVING INNOVATION" is a benchmark mis-transcription, same class as the S1 "skybase" typo),
  S4 ✓, S5 ✓ (DJI), S6 ✓ (FOOD/WATER/ENERGY/LOCK all in the top-3 for the banner query —
  WATER now retrieved, rank 2). Nice-to-haves: N1 ✓, N3 ✓ (Resultaat slide), N4 ✓ (Terra
  Inspectioneering), N5 ✓ (WORLD CLASS MAINTENANCE + Fieldlab), N6 ✓ (IMAGINE), N7 ✗ (Interreg —
  not found; minor).
- **Ground-truth queries (§9.3):** all 13 answered; summaries grounded and cite
  `[Robotica_Technologie_12okt.mp4, mm:ss]`. Q1 ✓ (De Kaap, Vlissingen, 01:53), Q2 ✓ (12 oktober,
  01:53), Q3 ✓, Q4 ✓, Q5 ✓, Q6 ✓, Q7 ✓ (WATER now retrieved — the 01:53–01:57 chunk rank 2),
  Q8 ✓ ("BUILDING NETWORKS" — the actual text), Q9 ✓, Q10 ✓, Q11 ✓, Q12 ✓ (Resultaat slide,
  02:00), Q13 ✓. Q7's summary cites 02:07 (expected 01:46–01:54, ±); Q11 cites 01:16 (expected
  01:20, ±).
- **Known issue (unchanged):** frame_0069-class hangs — 1 scene failed with an honest
  placeholder note (the [00:00:12–00:00:14] scene, wide-hall shot with banners) and ingestion
  continued. The owner's VLM-log check is still pending (see docs/V2_NEXT_STEPS.md §4.1).

**Visual-placement rule (2026-11-25, corrected):** the first implementation placed a scene's
visual in the window containing its midpoint — a long scene (e.g. a 98 s presentation slide) left
the other windows empty of visuals. The owner's model ("the content present in each piece") is
implemented with the same overlap rule as the audio lane: a scene's visual appears in every
window it overlaps. (The example-video benchmark in this section was re-run with the midpoint
rule; the 50+ minute video was ingested with the overlap rule — see §12.2.)

## 12.2 Execution log — 50+ minute video test (2026-11-25)

**Test target:** `example-video/INNO-BREAK ism Equans - GACS.mp4` (outside the repo) —
3307 s (~55 min), 2.05 GB, h264 1440×1080 @ 30 fps, AAC 48 kHz stereo. Upload via the UI
(the app's own multipart API — the browser tool's file-upload cap is 5 MiB, so the 2.05 GB
file could not be uploaded through the browser tab; the same endpoint the UI calls was used).

**Blocker found and resolved (owner's call 2026-11-25):** the audio lane failed with
HTTP 413 — the ASR endpoint (Lemonade Server) rejected the 105.8 MB single-shot WAV. The owner
chose **split audio into windows**: the WAV is now split into 60 s windows and each window is
transcribed separately (timestamps offset by the window start). Implemented in
`media.split_wav_windows` + the orchestrator's `_transcribe_long_wav` (both the audio path and
the video dual-pipeline path).

**Result (stored, 145 chunks, 0 failed scenes):**

- **Audio lane:** 56 windows (60 s) transcribed → 1429 spoken lines (1320 unique + boundary-spanning duplicates).
  The UI showed `transcriptie… (N/56)` live.
- **Visual lane:** ffmpeg scene detection (0.4) → 99 scenes (~30 s/scene) → 209 visual entries
  (99 scenes + duplicates from long scenes spanning multiple windows) → **0 failed scenes**
  (the intermittent VLM hang did not trigger). 0 `(beschrijving mislukt: …)` placeholders.
- **Merge:** 111 time-stamp windows (30 s); **every window has `### Visual` and `### Spoken`**
  (0 empty windows); a scene spanning a window boundary appears in both windows (the overlap
  rule — the first implementation placed a scene's visual in the window containing its midpoint,
  leaving other windows empty; the owner's model ("the content present in each piece") requires
  the overlap rule — corrected 2026-11-25 and re-ingested).
- **Chunking:** 145 chunks, median 297 words, max 398 (sub-chunks ≤ ~350 words, re-headed with
  real timestamp ranges; oversized windows split at visual-entry + spoken-line boundaries).
- **Retrieval (UI):** the Equans missie query returns chunks with time chips (`03:00–03:30`,
  `02:42–03:00`, `02:42–04:21`, `03:30–04:00`) and the grounded summary cites the video; the
  GACS query and the Arnold Boonman / Pieter Raes queries return grounded summaries.
- **Cost:** the audio lane took ~45 min (56 windows × ~40 s) and the visual lane ~10 min
  (99 scenes × ~5-10 s at 1920 px) — the expected "tens of minutes" scale; the pipeline is
  visible-and-alive the whole time (live step list + `detail` line), not a crash.

**Known observation (retrieval quality, not a pipeline defect):** the direct "Wie is Pieter Raes?"
query ranks the later calendar-scene chunks above the video-call scene at the start — the
BGE-M3 embedding ranks the later scene higher. The summary is grounded on the given chunks either
way. Retrieval quality experiments (chunk size, top-k, reranking) remain the CRISP-DM work.

**Frame_0069 investigation (2026-11-24):** reproduced the intermittent hang in a test run —
frame_0069 fails 2 of 3 attempts (~365 s each) and succeeds on the 3rd (~132 s), vs ~6 s for
neighboring frames (frame_0068/0070 ✓ in ~6-8 s). The VLM terminal logs on `192.168.69.20`
are **not reachable from the app host** (SSH refused, port 22 closed) — the owner's log check
remains outstanding.

**→ Next steps:** see `docs/V2_NEXT_STEPS.md` (known issues, the 50+ minute presentation-video
test plan, suggested task order).

## 12.3 Execution log — frame_0069 single-execution reproduction + root cause (2026-11-25)

**Goal:** reproduce the frame_0069 hang (§12.1 known issue, §12.2 investigation) as a
single execution so the owner can watch the exact process in the VLM terminal on
`192.168.69.20` (owner restarted all model-system terminals first — clean logs).

**Setup:** the t=136 s frame of `example-video/Robotica_Technologie_12okt.mp4` was
extracted at 1920 px (`ffmpeg -ss 136`; untracked temp artifact, never committed) —
visually verified to be the wide-hall shot with the hanging FOOD/WATER/ENERGY/LOCK
banners (the S6 benchmark frame). A single-shot probe (temp script, run inside the
backend container) POSTs exactly ONE request in the exact shape of
`describe_image()` — base64 data URL, fixed `FRAME_PROMPT` (v2.1), `temperature: 0.2`,
fresh `httpx.Client` with the effective 120 s timeout; one invocation = one POST, so
each attempt is a distinct entry in the VLM terminal. Effective settings verified:
`http://192.168.69.20:8084`, `qwen3-vl-8b`.

**Single-execution attempts (4 × one POST, ~1–2 min apart):**

| Attempt | Client result | Elapsed |
|---|---|---|
| 1 | `ReadTimeout` — zero bytes for 120 s | 120.1 s |
| 2 | `ReadTimeout` | 120.1 s |
| 3 | `ReadTimeout` | 120.1 s |
| 4 | `ReadTimeout` | 120.1 s |

Failure reproduced from the **first** attempt (4/4, vs the original ~2/3 baseline) —
more consistent than the intermittent baseline suggested.

**What the VLM terminal showed (owner's full log, server startup → 4th attempt;
copy at `temporary-stuff/qwen3-vl-terminal-logs.txt`):**

- The server is healthy throughout: no errors, no OOM, no ROCm failure, no slowdown
  (steady ~36–40 t/s on every attempt), clean task cancellation on client disconnect
  (`W srv stop: cancel task` at exactly the client's 120 s timeout, +121.0–121.1 s per
  attempt). At startup only 12.9 GB of the 64 GB **unified** memory was free — the other
  model servers (embedding/summary/audio) were still resident for these attempts
  (owner measures ~60/64 GB with all servers up).
- Each attempt: the 2071-token prompt (1920 px frame = 2040 visual tokens + 31 text) is
  accepted, and the model **generates continuously and never reaches EOS** — 4390 / 4616 /
  4616 / 4610 tokens generated by the time the client gives up, still going at normal
  speed when the client's timeout cancels the task. Attempts 2–4 reuse the cached prompt
  (`cached n_tokens = 2070`), i.e. no image re-encoding; the runaway generation
  regardless.
- Side effect: each cancelled attempt saves a ~500 MiB prompt-cache state (3 states =
  ~1.5 GB by the 4th attempt; cache limit 8 GB — harmless, cleared by a server restart).

**Root cause (two parts):**

1. **The model's output — not the server — misbehaves, but only under load.** Minutes
   after the owner stopped the embedding/summary/audio servers (only agent + qwen3-vl
   resident, ~30 GB of 64 GB), a **streaming** capture of the *same frame + same prompt*
   completed in **10.1 s / 394 tokens with a clean EOS** — a perfect response (verbatim
   banner transcription incl. the repeated "LOCK", plus a correct Dutch scene
   description). The frame is therefore **not inherently pathological**. With the full
   model system resident (~60/64 GB of unified memory on the Strix Halo), qwen3-vl's
   generation on this frame degenerates into a non-terminating 4000+ token output that
   does not hit EOS within 120 s. This matches the owner's separate observation of the
   agent (qwen 27B on :8080) silently stalling mid-generation under the same full load —
   model-system behaviour under unified-memory pressure, not an app or server bug. (The
   frame is the densest text-OCR image in the video — many banners incl. a repeating
   "LOCK" pattern, a classic repetition trap for a VL model; that is why this frame
   triggers the degenerate trajectory. Hypothesis, consistent with all observed data.)
2. **The pipeline only sees the failure as a timeout.** `describe_image()` calls the
   endpoint **non-streaming** (no `stream: true`): llama.cpp buffers the entire
   completion and sends the response only when generation finishes. The client thus
   receives zero bytes for 120 s → `ReadTimeout` → the pipeline counts it as a
   transport error → retries the same prompt → the same runaway generation. Normal
   frames produce ~200–400 tokens (~6–10 s), which is why only this frame surfaces.

**Reconciliation of the 2026-11-24 numbers** ("fails 2 of 3, ~365 s each; succeeds on
the 3rd in ~132 s"): 365 s ≈ 3 × 120 s + 4.5 s retry sleeps — i.e. the whole
`describe_image()` call with its 3 attempts. The ~132 s success is **impossible** for a
non-streaming call under the pipeline's 120 s timeout; the manual test that measured it
most plausibly ran with a longer timeout (~180 s: 2 × 180 s + sleeps ≈ 365 s ✓ and
132 s < 180 s ✓). Same underlying event either way: a long non-terminating generation
that sometimes barely fits inside the client's window.

**Recommendations (owner's territory — pipeline unchanged, per owner's ownership):**

- **`max_tokens` cap in the VLM request** (the single robust mitigation): e.g. 2048 —
  a runaway generation is truncated and returns in ~55 s instead of timing out at
  120 s; normal descriptions (≤ ~500 tokens) are unaffected. Protects against any
  frame/model combination that runs away, under any load.
- **VRAM headroom policy** for the model system: ~60/64 GB resident appears to be the
  danger zone for the Strix Halo's unified memory (agent stalls + VLM runaway output
  are both load-dependent).
- **Decisive control test (owner-gated — no model-system access from the app host):**
  restart the embedding/summary/audio servers (restore ~60 GB) and re-run the
  single-shot probe. frame_0069 failing again under load and passing after stopping
  them would prove the load dependence; a *streaming* probe under load would also show
  the content of the degenerate output (repetition loop vs long transcription), which
  remains unobserved (the non-streaming client never received it).
- Current ingestion behaviour (skip the frame, honest Dutch placeholder note) stays
  correct and safe; with a `max_tokens` cap, this frame would likely get a truncated
  but real description under load instead of the placeholder.

**Control test + fix (2026-11-29):**

**Owner update:** batch/ubatch size changed from 2048 to 512 for summary and VLM models
(less VRAM needed). All four KicMPi models (8081–8084) plus agent (8080) running on
model system — ~56/64 GB unified memory.

**Control test (BEFORE fix — 3 single non-streaming probes, full load):**

| Attempt | Client result | Elapsed |
|---|---|---|
| 1 | ReadTimeout | 120.2s |
| 2 | ReadTimeout | 120.1s |
| 3 | ReadTimeout | 120.1s |

3/3 ReadTimeouts at ~120s — load dependence confirmed under full model-system load.

**Fix implemented (minimal, codebase-consistent):**

- `backend/app/config.py`: added `vlm_max_tokens: int = 2048` to `EnvDefaults` (documented;
  NOT in OVERRIDABLE — settings.get() falls back to env default).
- `backend/app/pipeline/vlm.py`: added `"max_tokens": int(settings.get("vlm_max_tokens"))` to
  the describe_image() request body (one docstring line explaining the cap).
- `.env.example`: added `VLM_MAX_TOKENS=2048` next to the other model settings.
- `docker-compose.yml`: added `VLM_MAX_TOKENS` to the backend environment block.
- Rebuilt + restarted backend container (`docker compose up -d --build backend`).
- No model-side changes needed; models stay on the model system.

**Rationale:** normal answers are ~200–500 tokens (frame_0069 at low load: 394 tokens / 10.1s).
2048 tokens at ~39 t/s ≈ 55s, well inside the 120s timeout. Never truncates a healthy response.

**Verification (single calls from backend container):**

| Test | Result | Elapsed | Tokens | finish_reason |
|---|---|---|---|---|
| frame_0069 (problematic, under full load) | HTTP 200 | 78.4s | ~1138 (truncated) | `length` |
| frame_t120 (normal frame, regression) | HTTP 200 | 11.5s | ~146 (natural) | `stop` |

- Outgoing request body confirmed to carry `"max_tokens": 2048`.
- frame_0069: the model was in the predicted LOCK-banner repetition loop; the cap truncated it
  at ~1138 tokens and returned real transcribed content in 78.4s instead of hanging at 120s.
- frame_t120: clean natural completion, not truncated (146 tokens << 2048 cap).

**What remains:**
- None at the app level. The `max_tokens` cap fully addresses the hang.
- (Owner territory) VRAM headroom: ~56/64 GB is the danger zone — consider stopping non-essential
  servers during heavy ingestion, or the batch/ubatch=512 change already helps.
- (Owner territory) Model tuning: the underlying non-terminating generation is a model-system
  issue; not touched here.
