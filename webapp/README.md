# KicMPi RAG System — concept web app (v2)

A working concept of a **RAG (Retrieval-Augmented Generation) knowledge assistant for KicMPi**:
upload a PDF, video, audio, image or text → watch it get **converted → chunked → embedded → stored**
in Qdrant → ask a Dutch query → retrieve chunks **with scores, source, page or timestamp** → get a
grounded **AI summary** with citations (degrades gracefully when a model is not connected).

**Where this project sits:** this repository is the RAG-system component of the KicMPi × Data Science
project. It is built *alongside* the data science work (the CRISP-DM iterations documented in the
project report) and serves two purposes:

1. **Proof & evaluation base** — a running system that the report's results (retrieval quality,
   chunking/experimentation, evaluation metrics) can point to, and that we keep iterating on.
2. **Concept for the client** — a small branded web app (Dutch UI, KicMPi branding) that shows how
   such a knowledge assistant could work inside KicMPi's environment.

It is therefore **not a one-off demo**: expect continuous, mostly data-science-driven iteration.
See `docs/KICMPI_STYLE_GUIDE.md` (branding), `model-servers/MODELS.md` (model-system side) and the
repository root's `README.md` (the wider project).

- **Language:** Dutch UI
- **Stack:** React + Vite + Tailwind (served by nginx) · Python FastAPI · Qdrant — all in Docker
- **Models run OUTSIDE the app** on the project's model system (same LAN), named by **function**:
  embedding (8081), summary (8082), visual-to-text (8084), audio-to-text (8083, Lemonade serving
  whisper-large-v3). The two Qwen roles currently share one set of Qwen3-VL-8B weights — servers
  are reached **only via IP:port** over OpenAI-compatible endpoints, entered once in the app's
  **Settings tab**. No model weights in the app, no GPU needed on the app host, **data never
  leaves our own infrastructure** (AVG: an important requirement for KicMPi).

---

## 1. Architecture

```
                          APP HOST (Docker)
┌────────────────────────────────────────────────────────────────────────┐
│  Browser (any LAN device) ── http://<host-ip>:8090 ──────────┐         │
│                                                              │         │
│  ┌─────────────── DOCKER COMPOSE (net: kicmpi-rag) ───────────────┐   │
│  │ ┌──────────────┐  /api proxy  ┌──────────────────┐   ┌───────┐ │   │
│  │ │ FRONTEND     │ ───────────► │ BACKEND          │──►│QDRANT │ │   │
│  │ │ nginx:alpine │              │ python:3.12      │   │:6333  │ │   │
│  │ │ + React SPA  │              │ FastAPI :8000    │   │ vol:  │ │   │
│  │ └──────────────┘              │ + FFmpeg (media) │   │qdrant │ │   │
│  │      :80 (host: 8090)         │ vol: uploads/    │   └───────┘ │   │
│  │                               │ vol: config/     │             │   │
│  └───────────────────────────────┼──────────────────┘             │   │
│                                  │ OpenAI-compatible HTTP         │   │
│            (IP:port — .env defaults or the app's Settings tab)    │   │
└──────────────────────────────────┼─────────────────────────────────┘
        ┌───────────────┬───────────────┬───────────────┬───────────┐
        ▼               ▼               ▼               ▼           │
   embedding :8081   summary :8082  visual-to-text :8084  audio-to-text :8083 │
        MODEL SYSTEM (192.168.69.11 — same LAN)                      │
└───────────────────────────────────────────────────────────────────┘
```

**Markdown is the only format downstream.** Every source is converted to one canonical Markdown
file (`# title` + `source:`/`type:`/`duration:`/`pages:`/`language:` header block + `## Page N`
sections for PDF/image/text, or `## [hh:mm:ss – hh:mm:ss]` time blocks for video/audio) before
chunking; from chunking onward the system deals with Markdown only. The complete pre-chunking
Markdown of every ingested file is kept on the uploads volume as `{doc_id}.md` and reachable
through the API and the UI: `GET /api/documents/{id}/markdown` (download, named after the
original file), the **Taken** page (click the `.md` line under a stored file → overlay with the
content + **Downloaden** button) and `GET /api/documents/markdown-all` (one zip with every
translated Markdown + a `manifest.json` mapping entries back to their jobs). These files are the
feature side of the supervised classification dataset (tagged files ↔ translated Markdown).

**The video dual pipeline** (the core of v2):

```
upload mp4
  │
  ├─ ffprobe (has_video? has_audio? duration? width?)
  │
  ├─ AUDIO LANE (if has_audio)                    ├─ VISUAL LANE (if has_video)
  │  ffmpeg -vn -ac 1 -ar 16000 → WAV 16k        │  ffmpeg select='gt(scene,T)' → cut times
  │  split into 60 s windows                      │  build scenes [cut_i, cut_{i+1})
  │  POST {ASR}/v1/audio/transcriptions per        │  per scene: sample 50 % + 95 % frames
  │  window → segments (offset by window start)    │  (2 frames if they differ strongly)
  │                                               │  POST {VLM}/v1/chat/completions per frame
  │                                               │  (base64 image, fixed prompt) → description
  └────────────┬──────────────────────────────────┘
               ▼
        MERGE (deterministic) → canonical Markdown (one file)
               ▼
   chunk → embed → Qdrant
```

Both lanes run **sequentially inside the job** (audio first — its segments are needed for the
merge); sync is enforced by the merge, not by parallelism. **Time-stamps are defined first**:
fixed windows of `VIDEO_WINDOW_S` (default 30 s, matches the audio lane) are defined before
any content is processed — the video is cut into those pieces. Each window's `### Visual`
section holds one bare `[start – end]` range line + VLM description per scene whose midpoint
falls in the window (a window may contain multiple visuals). Each window's `### Spoken` section
holds **every ASR line whose time range overlaps the window** (a line spanning a boundary
appears in both windows — no speech is lost at window edges), each line keeping its own inline
timestamp. If a window has no speech, `### Spoken` is omitted.

Explicit frame-change detection (ffmpeg `select='gt(scene,T)'`, threshold `VIDEO_SCENE_THRESHOLD`,
default 0.4) defines the scenes first — every (major) frame-change starts a new scene. A static
slide produces one frame; a heterogeneous scene (motion, or a fade inside the scene — e.g. the
white-out into the end credits) produces two frames (50 % + 95 %), both described, so transient
content (lower-thirds) and end-of-scene content (credits card) are not lost. Frames are sent to
the VLM at `min(source_width, FRAME_WIDTH)` (default 1920 px — never upscaled beyond the source).
Long audio is split into 60 s windows before transcription (the ASR endpoint rejects very large
single payloads — HTTP 413); segment timestamps are offset by the window start.

| Source | Pipeline | Markdown contract |
|---|---|---|
| **PDF** | PyMuPDF renders each page (150 DPI) → VLM per page | `## Page N` sections (vision-only, Q2) |
| **Image** | PIL open + orientation fix → VLM | one `## Page 1` section |
| **Text** | header block + verbatim content | `## Page 1` if no canonical headers of its own |
| **Audio** | FFmpeg → 16 kHz mono WAV → 60 s windows → ASR per window | fixed 30 s `## [ts – ts]` windows, `### Spoken` only |
| **Video** | FFmpeg → WAV + scenes → ASR + VLM → merge | fixed `VIDEO_WINDOW_S` (30 s) `## [ts – ts]` blocks, `### Visual` (multiple visuals) + `### Spoken` (all overlapping lines) |

**Partial-failure policy (never half-index a document):**

- Video **without audio track** → visual-only Markdown (no `### Spoken`), manifest note
  `geen audiotrack gevonden`.
- "Video" that is **audio-only** (mp4 with no video stream) → handled as the audio pipeline.
- Vision endpoint down/unreachable → the whole ingestion fails **before chunking** with a clear
  Dutch error (`Het visie-model is niet bereikbaar — controleer het adres in Instellingen`).
  Same for the audio lane on audio/video. A *single* page/frame that fails transiently gets an
  honest placeholder note in the Markdown and ingestion continues — but if **every** page/frame
  fails, the endpoint is down and the ingestion fails.
- The per-doc work dir (`{doc_id}_work/`) is kept on error (debuggability), removed on success.

**Chunker v2:** time blocks `## [ts – ts]` are first-class boundaries (next to `## Page N`);
media blocks are never merged across boundaries; a block ≤ 350 words is emitted as-is; oversized
blocks split at **visual-entry and `### Spoken` line boundaries** (each entry is an atomic unit;
each sub-chunk re-headed with a real timestamp range taken from the first/last unit it contains).
PDF blocks keep the v1 behaviour (regression-identical).
Payload per chunk: `{chunk_id, doc_id, source, title, type, page?, start?, end?, chunk_index,
language, chunk_markdown}` — `page` for pdf/image/text, `start`/`end` (int seconds) for video/audio.

| Service | Runs | Host port | Notes |
|---|---|---|---|
| `frontend` | nginx + built React SPA | **`0.0.0.0:8090`** | proxies `/api/*` → `backend:8000` |
| `backend` | FastAPI + pipeline (+ FFmpeg) | — (internal) | volumes: `uploads`, `config` |
| `qdrant` | `qdrant/qdrant` | **`0.0.0.0:6333`** | volume: `qdrant_storage` (persists); built-in **dashboard + REST API** |

> **Qdrant dashboard** (project-internal tooling): `http://<host-ip>:6333/dashboard` shows the
> collection, points, payloads and vector search — the direct way to inspect what the pipeline
> stored. The **Qdrant status dot in the app's header opens it in a new tab**. This is a concept,
> not a production system: keep both ports on the project LAN only.

🔒 **Port policy (model system):** port **8080 is reserved** (a pre-existing non-RAG service)
and must **never** be used by the RAG system. RAG ports there: **8081** embedding,
**8082** summary, **8083** audio-to-text (Lemonade Server), **8084** visual-to-text.

## 2. Prerequisites

1. **Docker** + the Compose plugin on the app host.
2. **Model system** (LAN IP `192.168.69.11`) with the four model servers up — see
   `model-servers/` (function-named startup scripts `start-embedding.sh` on **8081**,
   `start-summary.sh` on **8082**, `start-visual-to-text.sh` on **8084**,
   `start-audio-to-text.sh` on **8083**, all bound `0.0.0.0`). Quick check from the app host:
   ```bash
   curl http://192.168.69.11:8081/v1/models   # embedding      → "embedding"
   curl http://192.168.69.11:8082/v1/models   # summary        → "summary"
   curl http://192.168.69.11:8084/v1/models   # visual-to-text → "visual-to-text"
   curl http://192.168.69.11:8083/v1/models   # audio-to-text  → "Whisper-Large-v3"  (Lemonade's own id)
   ```
   (or one click per model in the app's Settings tab → **Test verbinding**)
3. Host firewall: allow **inbound TCP 8090** (app) and, if you want dashboard access from other
   machines, **TCP 6333**.

## 3. Start the app

```bash
cp .env.example .env        # only if you want to override defaults (IPs, ports, …)
docker compose up -d --build
```

- First build pulls/builds ~3 images (a few minutes, incl. the backend's `ffmpeg`); afterwards
  `docker compose up -d` is fast.
- Verify: `curl http://localhost:8090/api/health` → `{"ok":true,...}` and open
  `http://<this-machine's-LAN-IP>:8090` (0.0.0.0 binding) — and
  `http://<this-machine's-LAN-IP>:6333/dashboard` for the Qdrant dashboard.
- All data lives in Docker volumes: `uploads` (originals + translated Markdown + manifest),
  `config` (settings.json), `qdrant_storage` (vectors). Restart-safe:
  `docker compose down && up -d` keeps everything (Qdrant persistence).

## 4. Configure the app

**Model endpoints** — defaults already point at `192.168.69.11:8081/8082/8084/8083`. If the
IP/port ever changes, do it **in the UI** (no file edits, no restart):

1. Open **Instellingen**.
2. Enter the model system's IP:port per model (embedding, summary, **visie**, **audio**).
3. Click **Test verbinding** per endpoint → green ✓ with latency.
4. Click **Bewaar instellingen** → header status dots update immediately. Values persist to the
   `config` volume and override the `.env` defaults.

**Qdrant dashboard URL** — same tab: leave empty to auto-derive
(`http://<app-host>:6333/dashboard`), or set an explicit URL if the port mapping differs.

**The header status dots (Embeddings · Samenvatting · Visie · Audio · Qdrant)** are your
pre-flight checklist: all green = the full pipeline is live. The **Qdrant dot is a link** to
the dashboard.

## 5. Using the app

**Documenten** — drag & drop (or click) any supported file. A **language dropdown** under the
dropzone (`Nederlands (nl)` default / English / Deutsch / Français) is used for the audio lane
and the canonical header (only for audio/video uploads). The table shows live pipeline progress
with the current stage and a Dutch detail line (e.g. `scènes: 34/58`, `transcriptie klaar (38
segmenten)`), chunk count, and status. The **filename is clickable** and opens the original
file in a new tab (video/audio play, images display, PDFs render). Delete removes the files,
the work dir and all its vectors.

**Zoeken** — Dutch query + optional document filter (retrieval depth is fixed server-side:
50 chunks, at most 10 file-groups — no top-k choice). The **AI-samenvatting appears first**
(grounded, fluent prose citing `[bestandsnaam, p. N–M]` or `[bestandsnaam, mm:ss–mm:ss]`),
below it the retrieved chunks **grouped by original file** — one expandable result per file
(rank · group score = best passage · location span · type · passage count · source file);
expanding lists each passage by location only (page range / time range + per-passage score),
linking to the original file at that page/timestamp, and generates a short per-file summary
on first expand (`POST /api/search/group-summary`). Citations in summaries render as rounded,
clickable chips that jump to the cited file. Chunk text is never shown on this page
(it stays behind the scenes: Qdrant dashboard + Taken markdown). See
`docs/SEARCH_GROUPING.md` for the design decisions.

**Instellingen** — model endpoints (see §4), dashboard URL, and **Demo-modus** (mock embeddings
— an offline development fallback only, off by default; toggling requires re-ingesting the
documents).

## 6. Operating the app

| Task | Command |
|---|---|
| Start | `docker compose up -d --build` (first time) / `docker compose up -d` |
| Logs | `docker compose logs -f backend` (or `frontend` / `qdrant`) |
| Restart everything | `docker compose down && docker compose up -d` (data persists) |
| Backend only | `docker compose restart backend` |
| Check health | `curl http://localhost:8090/api/health` |
| **Reset the whole concept** (empty corpus) | `docker compose down -v && docker compose up -d --build` |

Useful API endpoints (behind the UI):

```bash
curl http://localhost:8090/api/documents          # list docs + pipeline state
curl http://localhost:8090/api/status             # all four model endpoints + qdrant
curl -X POST http://localhost:8090/api/search \
     -H 'Content-Type: application/json' \
     -d '{"query":"Waar vond het demo-event plaats?"}'
curl -F "file=@/path/to/document.mp4" -F "language=nl" \
     http://localhost:8090/api/documents
curl -X POST http://localhost:8090/api/documents/<doc_id>/reprocess   # re-run ingestion from the stored original
curl -OJ http://localhost:8090/api/documents/<doc_id>/file   # original uploaded file
# Qdrant REST API (direct, same data the app stores):
curl http://localhost:6333/collections
```

## 7. Troubleshooting

| Symptom | Check |
|---|---|
| Red **Embeddings** dot | `curl http://<model-ip>:8081/v1/models`; correct IP in Settings tab; 🔒 never 8080 |
| Red **Samenvatting** dot (chunks still work!) | `curl http://<model-ip>:8082/v1/models`; first inference can be slow (model warm-up) — run one test search |
| Red **Visie** dot | `curl http://<model-ip>:8084/v1/models`; correct IP + model id in Settings (e.g. `visual-to-text`); a single page/frame may fail transiently — the markdown keeps an honest placeholder note |
| Red **Audio** dot | `curl http://<model-ip>:8083/v1/models`; correct IP + model id in Settings (e.g. `Whisper-Large-v3` — the exact id from `GET /v1/models`) |
| Red **Qdrant** dot | `docker compose ps`; `docker compose logs qdrant` |
| Dashboard doesn't open | Is `http://<host-ip>:6333/dashboard` reachable? Firewall TCP 6333; check the URL in the Settings tab |
| Upload rejected "Onbekend bestandstype" | Extension not in the allow-list (PDF, video, audio, afbeelding, tekst) |
| Upload rejected "geen geldig …-bestand" | Magic-byte/ffprobe check failed — file is not a valid video/audio/image/PDF |
| Upload rejected "te groot" | Per-type limits: PDF 100 MB · image 100 MB · audio 512 MB · video 5120 MB · text 25 MB (`UPLOAD_MAX_MB_*`) |
| Upload rejected "Ongeldige taal" | Language must be `nl`, `en`, `de` or `fr` |
| Doc ends in **Fout** "Het visie-model is niet bereikbaar" | Vision endpoint down/unreachable — check the Visie card in Settings; the upload is not indexed |
| Doc ends in **Fout** "Het audio-model is niet bereikbaar" | Audio endpoint down — check the Audio card in Settings; the upload is not indexed |
| Doc ends in **Fout** "Ingestie voor …" | Internal error — check `docker compose logs backend` |
| Doc ends in **Fout** "Geen chunks kunnen worden gegenereerd" | Markdown produced no boundaries (empty/corrupt converter output) — check `{doc_id}.md` on the uploads volume |
| **Work dir kept** after an error | `uploads/{doc_id}_work/` — kept for debuggability; delete the doc to remove it |
| App not reachable from LAN | Firewall: allow TCP **8090** inbound; the port is explicitly bound to `0.0.0.0` in `docker-compose.yml` |
| Slow first search | Model warm-up — normal; pre-warm with a test query |
| Toggled **Demo-modus** and results look weird | Mock vectors are keyword-ish; delete + re-upload documents after switching back to the real model |

> **Changing `EMBED_DIMS`** (vector size) requires a full reset (`down -v`), because existing
> vectors would have a different dimensionality.

## 8. Pipeline & design decisions (short)

- **Markdown is the only format downstream.** Every source is converted to one canonical
  Markdown file (`## Page N` or `## [ts – ts]` sections) before chunking; chunking, embedding,
  storage, retrieval and summary contain no source-format knowledge. Adding a new source type =
  adding a converter at the front — zero downstream changes.
- **Chunking:** structure-aware. PDF/image/text: page/paragraph boundaries, 200–350 words
  (≈280–480 real tokens), ~15 % sentence overlap (v1 behaviour, regression-identical).
  Media: time blocks atomic, oversized blocks split at `### Spoken` line boundaries with
  re-headed sub-chunks.
- **IDs:** `chunk_id = sha256(doc_id:chunk_index)` (deterministic, idempotent re-ingest); the
  Qdrant point id is its first 128 bits (UUID requirement), the full id stays in the payload.
- **Embedding:** dense, 1024-dim, cosine (currently BGE-M3 q8_0 behind the `embedding` alias).
  llama.cpp rejects single inputs longer than its physical batch with HTTP 500 — the backend
  degrades adaptively (per-text retry, recursive sentence-bounded split + L2-normalised segment
  averaging), and the startup script sets `--batch-size 8192` as the clean fix.
- **Summary:** grounded Dutch prompt over chunks **grouped by original file** (passages
  from one file = one source, summarised once; fluent prose, cite `[bron, p. N–M]` or
  `[bron, mm:ss–mm:ss]`, abstain if unknown); `temperature 0.2`, thinking disabled for
  speed. Summary failure never blocks chunk retrieval. Summary context: 32k
  (`model-servers/start-summary.sh`).
- **Settings:** env defaults + runtime overrides persisted to the `config` volume, effective
  immediately.
- **Originals kept:** the uploaded file stays at `uploads/{doc_id}{ext}`, served back
  (`Content-Disposition: inline`) so results always link to the source document.
- **Translated Markdown kept + exportable:** the complete pre-chunking Markdown of every ingested
  file stays at `uploads/{doc_id}.md` (written right after conversion); served per document via
  `GET /api/documents/{id}/markdown` (download, original filename), shown in a Taken-page overlay,
  and bulk-exported via `GET /api/documents/markdown-all` (zip + manifest.json) — the feature side
  of the supervised classification dataset. Deleting a job removes the files from disk.
- **Conversion sanitizer:** every VLM page response passes `pipeline/sanitize.py` before it joins
  the Markdown — degeneration loops are cut (with an honest Dutch placeholder), fabricated image
  embeds and conversion meta-noise are stripped, descriptive HTML comments become visible prose,
  code fences are balanced. Prompt v2.2 (`prompts.py`) guards at the source; the sanitizer is the
  deterministic guarantee. `POST /api/documents/{id}/reprocess` re-runs a job from its stored
  original after pipeline changes — id, filename and creation time are kept.

## 9. Project layout

```
.
├── README.md                  ← this file (project docs + operation runbook)
├── docker-compose.yml         ← frontend + backend + qdrant (0.0.0.0:8090, 0.0.0.0:6333)
├── .env.example               ← copy to .env to override defaults
├── docs/KICMPI_STYLE_GUIDE.md ← branding (colors, fonts, components)
├── model-servers/             ← copy to the MODEL system (scripts + MODELS.md)
├── frontend/                  ← React + Vite + Tailwind → nginx
│   ├── Dockerfile · nginx.conf · package.json · vite.config.js · tailwind.config.js
│   ├── public/kicmpi-logo.svg
│   └── src/                   ← App, api client, Header/Hero, Documenten/Zoeken/Instellingen views
└── backend/                   ← FastAPI + ingestion pipeline
    ├── Dockerfile · requirements.txt
    └── app/
        ├── main.py · config.py (env + Settings-tab overrides) · schemas.py
        ├── store.py (Qdrant) · job.py (job manifest, jobs.json) · state.py (docs state)
        ├── pipeline/  media.py · vlm.py · asr.py · prompts.py · sanitize.py · merge.py
        │            pdf.py (vision-only) · image.py · text.py
        │            chunking.py · embedding.py (real + mock) · summary.py
        └── routers/   documents.py · jobs.py · search.py · status.py (+ /probe) · settings.py
```

## 10. Roadmap (next iterations)

- **Evaluation & tuning** (the core data-science work): evaluation set + metrics, retrieval
  quality experiments (chunk size/overlap, embedding model, top-k, hybrid/sparse retrieval),
  logged per CRISP-DM iteration for the report.
- **Scene-threshold tuning** — 0.4 works for the benchmark video; a presentation may want a
  higher threshold (0.5 → fewer, coarser scenes). Owner's call per footage type.
- Web-content ingestion, metadata labelling, reranking, auth/access levels — as scope allows.
