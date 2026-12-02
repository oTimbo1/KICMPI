# KicMPi RAG v2 — handover & next steps

> **Purpose of this doc:** the v2 pipeline is built and verified — including the §3 video-pipeline
> redesign (time-stamps first, explicit frame-change detection, multiple visuals per window, all
> audio present per window). This doc records what is known-open, what is resolved, and the
> remaining work.
> **Read this first.** Do not start by re-reading the whole plan — the plan is the blueprint;
> this doc is the delta between what is built and what is wanted.

---

## 1. Current state (as of 2026-11-25)

- Stack runs in Docker on the app host (`0.0.0.0:8090`), all four model endpoints green
  (embedding `:8081`, summary `:8082`, vision `:8084`, audio `:8083` on `192.168.69.20`).
- Corpus (all ingested through the v2 UI):
  - `20251111_kic_mpi_-_gacs_presentatie_1.pdf` — PDF, vision path, 37 pages → 31 chunks
  - `20251211_-_kennismaking_met_123atex.eu_-_waterstof.pdf` — PDF, vision path, 17 pages → 5 chunks
  - `Robotica_Technologie_12okt.mp4` — video, dual pipeline (time-stamps + scenes), 1920 px → 32 chunks
  - `INNO-BREAK ism Equans - GACS.mp4` — video, dual pipeline (time-stamps + scenes, 60 s audio windows), 1920 px → 145 chunks
- Frontend: Dutch UI, all 5 header dots, v2 step lists, time chips + type badges, language dropdown.
- `PLAN_WEBAPP_V2.md` §12.1 records the restructure + benchmark re-run results.

## 2. How the video pipeline works (code-accurate, post-restructure)

1. **Upload** → validated (extension + magic bytes + ffprobe), saved to `uploads/{doc_id}{ext}`,
   manifest entry created (`type`, `language`, `detail`), background thread starts `_ingest`.
2. **Probe** (`ffprobe`) → `{has_video, has_audio, duration_s, width, height}`.
3. **Audio lane** (if `has_audio`): `ffmpeg -vn -ac 1 -ar 16000 -c:a pcm_s16le` → 16 kHz mono WAV →
   split into 60 s windows (the ASR endpoint rejects very large single payloads — HTTP 413) →
   `POST {ASR}/v1/audio/transcriptions` per window (multipart, `response_format=verbose_json`,
   `language` from the per-upload dropdown) → `[Segment(start_s, end_s, text)]` with timestamps
   offset by the window start.
4. **Visual lane** (if `has_video`): ffmpeg `select='gt(scene,VIDEO_SCENE_THRESHOLD)'` + `showinfo`
   → explicit cut times → scenes `[cut_i, cut_{i+1})` → per scene: sample the frame at 50 % and
   95 % of the scene; if they differ strongly (motion / fade inside the scene — e.g. the fast
   white-out into the end credits, which the detector cannot catch) both frames are described,
   otherwise only the midpoint frame → one `POST {VLM}/v1/chat/completions` per frame (base64
   data URL, fixed FRAME prompt, `temperature 0.2`, `FRAME_WIDTH` (1920 px) capped at the source
   width — never upscaled, 120 s timeout, 2 retries) → per-scene description.
5. **Merge** (deterministic): fixed time-stamp windows of `VIDEO_WINDOW_S` (default 30 s —
   owner's call, matches the audio lane). Each window's block has `### Visual` (one bare
   `[start – end]` range line + VLM description per scene whose midpoint falls in the window —
   a window may contain multiple visuals) and `### Spoken` (**every ASR line whose time range
   overlaps the window**, each line keeping its own inline timestamp — no speech is lost at
   window edges). If a window has no speech, `### Spoken` is omitted.
6. **Chunking** (`chunking.py`): `## [ts – ts]` blocks are first-class boundaries next to
   `## Page N`. Media blocks are **never merged**; ≤ 350 words → emitted as-is; oversized blocks
   split at **visual-entry and `### Spoken` line boundaries** (each entry an atomic unit; each
   sub-chunk re-headed with a real timestamp range; `### Visual` distributed across sub-chunks).
   Payload: `{chunk_id, doc_id, source, title, type, page?, start?, end?, chunk_index, language,
   chunk_markdown}`.
7. **Embedding** → `store.upsert_chunks` (Qdrant, cosine, `start` index) → manifest `stored` + `chunks`.

## 3. What the owner wanted vs. what the pipeline does

| # | Before | After (2026-11-24/25) |
|---|---|---|
| 1 | Blocks per unique frame (~2 s) | Fixed time-stamp windows (30 s), containing multiple visuals |
| 2 | One visual per block | Multiple visuals per window (one per scene) |
| 3 | Speech assigned by midpoint | All audio present in each window (overlap rule) |
| 4 | Time sampling + pHash dedup | Explicit scene-change detection (every slide recorded) |

## 4. Known issues (status)

### 4.1 frame_0069 intermittently hangs the VLM server
- **Symptom:** frame_0069 (t=136 s, a wide-hall shot with banners) makes the VLM server hang —
  no response after 240 s; all other frames return in ~5 s. Reproduced 2026-11-24: fails 2 of 3
  attempts (~365 s each), succeeds on the 3rd (~132 s); neighboring frames succeed in ~6-8 s.
- **Current behavior:** the frame is skipped with an honest placeholder note
  (`(beschrijving mislukt: …)`) and ingestion continues (owner decision 2026-11-24).
- **Owner's action (PENDING):** check the VLM terminal logs on `192.168.69.20` for frame_0069 —
  the VLM logs are **not reachable from the app host** (SSH refused, port 22 closed). The owner
  must check the logs and decide on a mitigation.

### 4.2 VLM OCR errors on small/angled text — RESOLVED (1920 px, owner's call 2026-11-24)
- **Root cause:** the plan-fixed 1280 px frame scale (2/3 of the source) made small text
  ~25-30 px — the VLM mis-transcribed it.
- **Fix:** `FRAME_WIDTH=1920` (full source resolution, owner's call). The pipeline never
  upscales beyond the source resolution — effective width = `min(source_width, FRAME_WIDTH)`,
  so a 1280 px source is processed at 1280 px (upscaling adds no information).
- **Result (benchmark re-run):** M5/M6 now mostly pass — the event title screen reads
  "XRL Demo-event / Robotica & Technologie / 12 oktober 13.00–17.00 / De Kaap, Vlissingen"
  (was completely wrong at 1280 px); the credits card reads "Dit event is georganiseerd door: /
  Impuls Zeeland / kiK|MPI / Kennis- en innovatiecentrum Maintenance Procesindustrie / En mede
  mogelijk gemaakt door: / EDIH / KLIKOPMORGEN.nl / IRI / EU / OPZuid / Provincie Zeeland".
  Residual errors are on genuinely-hard text (stylized logos, blurry angled screens) — see §12.1.

### 4.3 Q7 retrieval fails (theme banners) — RESOLVED
- **Symptom:** query "Welke thema-borden hangen er in de hal?" returned LOCK/ENERGY/FOOD chunks
  but never the WATER chunk.
- **Result (post-restructure + 1920 px):** the WATER chunk (01:53–01:57) is rank 2 in the top-3;
  the summary lists WATER/ENERGY/FOOD/LOCK ✓.

### 4.4 Speech windows — RESOLVED (by construction)
- **Symptom:** 40/69 blocks had `### Spoken` (2 s blocks often contained no line whose midpoint
  falls inside).
- **Result:** all 5 windows have `### Spoken` (22/23/20/24/14 lines); every line appears in the
  window(s) it overlaps (the 16 s line [00:00:00–00:00:16] appears in the first window;
  boundary-spanning lines appear in both windows).

### 4.5 Block count — RESOLVED (by design)
- **Symptom:** 69 blocks vs expected ~45–60 (pHash kept nearly every frame).
- **Result:** 5 time-stamp windows (30 s, by design) → 32 sub-chunks ≤ ~350 words. Every cut
  appears as a visual-entry start within ±2 s (7/8; the 8th — the fast fade into the credits
  card — is missed by the scene detector, see §4.6).

### 4.6 Scene-detection limitations (known, accepted)
- **Fast fades/white-outs** (e.g. the fade into the end credits) are not detected by ffmpeg's
  `select='gt(scene,T)'` — the 02:22 cut is missed (delta 5 s). The 2-frame rule (50 % + 95 %)
  still captures the end-of-scene content (credits card ✓).
- **Motion-heavy footage** triggers spurious cuts (the benchmark video: 58 scenes, some
  sub-2 s) — acceptable; the benchmark's ±2 s tolerance absorbs it.
- **Threshold is footage-dependent** — 0.4 works for the benchmark video (58 scenes); a
  presentation may want a higher threshold (0.5 → 72 scenes for the 50+ min video).

### 4.7 Minor
- `fitz` deprecation warning (`import fitz` → `import pymupdf`) — cosmetic; the app works.
- One scene failed with an honest placeholder note (the intermittent VLM hang) — ingestion
  continued; the note is visible in the Markdown.

## 5. The 50+ minute video — RESOLVED (2026-11-25)

**File:** `example-video/INNO-BREAK ism Equans - GACS.mp4` (outside the repo — never commit it).

- **Facts:** 3307 s (~55 min), 2.05 GB, h264 1440×1080 @ 30 fps, AAC 48 kHz stereo.
- **Upload limit:** 5 GB — fits (2.05 GB).
- **Blocker found and resolved (owner's call 2026-11-25):** the audio lane failed with HTTP 413
  (the 105.8 MB single-shot WAV was rejected by the ASR endpoint). **The owner chose split audio
  into windows** — the WAV is now split into 60 s windows and each is transcribed separately
  (timestamps offset by the window start). See `media.split_wav_windows` + `_transcribe_long_wav`.
- **Result:** stored, 145 chunks, 0 failed scenes. 111 time-stamp windows, every window has
  `### Visual` + `### Spoken` (0 empty); 99 scenes → 209 visual entries (duplicates from long
  scenes spanning windows — the overlap rule); 1429 spoken lines (1320 unique + boundary-spanning
  duplicates). The audio lane took ~45 min; the visual lane ~10 min. Retrieval works through the UI
  (grounded summaries + time chips). See `PLAN_WEBAPP_V2.md` §12.2.

## 6. Suggested order for the remaining work

1. **frame_0069 (owner)** — check the VLM logs on 192.168.69.20 and decide on a mitigation.
   (The owner's VLM logs are not reachable from the app host — SSH refused, port 22 closed.)
2. **Retrieval quality experiments** (CRISP-DM work): chunk size / top-k / reranking — the direct
   "Wie is Pieter Raes?" query ranks the later calendar-scene chunks above the video-call scene.
3. **Scene-threshold tuning** — 0.4 works for the benchmark video (58 scenes); a presentation
   may want a higher threshold (0.5 → fewer, coarser scenes). Owner's call per footage type.
