# KicMPi RAG v2 — handover & next steps

> **Purpose of this doc:** the v2 pipeline is built and verified (see `PLAN_WEBAPP_V2.md` §12
> for the execution log), but it is **not yet "done"**. This doc is the handover for the next
> session: what is known-broken, what the owner expects vs. what the pipeline currently does,
> and the concrete work to do before v2 can be called finished.
> **Read this first.** Do not start by re-reading the whole plan — the plan is the blueprint;
> this doc is the delta between what is built and what is wanted.

---

## 1. Current state (as of 2026-11-24)

- Stack runs in Docker on the app host (`0.0.0.0:8090`), all four model endpoints green
  (embedding `:8081`, summary `:8082`, vision `:8084`, audio `:8083` on `192.168.69.20`).
- Corpus (all ingested through the v2 UI):
  - `20251111_kic_mpi_-_gacs_presentatie_1.pdf` — PDF, vision path, 37 pages → 31 chunks
  - `20251211_-_kennismaking_met_123atex.eu_-_waterstof.pdf` — PDF, vision path, 17 pages → 5 chunks
  - `Robotica_Technologie_12okt.mp4` — video, dual pipeline, 69 chunks
- Frontend: Dutch UI, all 5 header dots, v2 step lists, time chips + type badges, language dropdown.
- `PLAN_WEBAPP_V2.md` §12 is complete with benchmark results.

## 2. How the video pipeline currently works (honest, code-accurate)

This is the answer to "how does it currently work?" — the owner asked because the design
below **does not match** the model in §3. Do not assume the pipeline is aligned with the
§3 model until it has been restructured.

1. **Upload** → validated (extension + magic bytes + ffprobe), saved to `uploads/{doc_id}{ext}`,
   manifest entry created (`type`, `language`, `detail`), background thread starts `_ingest`.
2. **Probe** (`ffprobe`) → `{has_video, has_audio, duration_s}`.
3. **Audio lane** (if `has_audio`): `ffmpeg -vn -ac 1 -ar 16000 -c:a pcm_s16le` → 16 kHz mono
   WAV → `POST {ASR}/v1/audio/transcriptions` (multipart, `response_format=verbose_json`,
   `language` from the per-upload dropdown) → `[Segment(start_s, end_s, text)]`.
4. **Visual lane** (if `has_video`): `ffmpeg -vf fps=0.5,scale=1280:-2` → sampled frames
   (1280 px wide JPEG, one per 2 s; frame *N* → time `(N−1) × 2 s`) → pHash dedup
   (Hamming ≤ `PHASH_THRESHOLD` (8) vs the last kept frame; a run keeps the **first** frame's
   time) → one unique frame per run → `POST {VLM}/v1/chat/completions` per frame (base64 data
   URL, fixed FRAME prompt, temperature 0.2, 120 s timeout, 2 retries) → per-frame description.
5. **Merge** (deterministic): one `## [start – end]` block per unique frame. `start` = the
   frame's video time; `end` = next block's start (or duration). Each block has
   `### Visual` (the VLM output for that frame) and `### Spoken` (the ASR lines whose
   **midpoint** falls inside the window, each line keeping its own inline timestamp).
   If a window has no speech, `### Spoken` is omitted. The whole Markdown is stored as
   `{doc_id}.md`.
6. **Chunking** (`chunking.py`): `## [ts – ts]` blocks are first-class boundaries next to
   `## Page N`. Media blocks are **never merged**; ≤ 350 words → emitted as-is; oversized
   blocks split at `### Spoken` line boundaries (each sub-chunk re-headed with a real
   timestamp range; `### Visual` goes to the first sub-chunk). Payload:
   `{chunk_id, doc_id, source, title, type, page?, start?, end?, chunk_index, language, chunk_markdown}`.
7. **Embedding** → `store.upsert_chunks` (Qdrant, cosine, `start` index) → manifest
   `stored` + `chunks`.

**Key facts:**
- One block = **one unique frame** = **one visual description**. A block never contains
  multiple visuals.
- Every ASR line appears in **exactly one** block (midpoint assignment). No audio is lost,
  but the line is grouped under a window that may not cover its full range (a 2 s window
  holding a 16 s line).
- Frame sampling is **time-based** (every 2 s) + pHash dedup — not explicit scene-change
  detection. For a static slide, dedup collapses it to one frame; for a busy/moving
  scene, nearly every frame survives (the example video yields 69 of 72 frames).
- Visual and audio are synced **per block** (same `[start – end]` window).
- The audio-only-"video" and visual-only-video cases are handled (audio pipeline / no
  `### Spoken` + manifest note).

## 3. What the owner wants (the §3 design model)

The owner expects the video pipeline to work as follows — this is the **target design**,
not the current behavior:

- **Time-stamps first**: define the time-stamps, cut the video into those pieces, then
  process/note the content (visuals + audio) present in each piece.
- **Every (major) frame-change is processed** (visual-to-text): for a presentation, every
  slide is recorded with the full details of that frame described.
- **All audio is processed** (audio-to-text): not just some specific time-stamp — no speech
  may be cut off. E.g. speech from 0.10 to 0.50 with a time-stamp from 0.15 to 0.45 must
  NOT lose 0.10–0.15 or 0.45–0.50. ALL audio (at least all speech) must be present.
- **Visual and audio during each time-stamp are synced**.
- **Each time-stamp can include multiple visuals** — a time-stamp may contain multiple slides.

**The gap (be honest about this in the new session):**

| # | Current | Expected |
|---|---|---|
| 1 | Blocks per unique frame (~2 s) | Time-stamps defined first (e.g. per-slide or fixed windows), containing multiple visuals |
| 2 | One visual per block | Multiple visuals per time-stamp |
| 3 | Speech assigned by midpoint (every line in exactly one block) | All audio present in each time-stamp (lines overlapping a window appear in it) |
| 4 | Time sampling + pHash dedup | Explicit major frame-change detection (every slide recorded) |

This is a **design change**, not a bug fix. It touches `media.py` (frame-change detection),
`merge.py` (block model), `chunking.py` (block structure) and the orchestrator. It is the
main work of the new session — do not treat the current pipeline as "done".

## 4. Known issues (current state, not yet fixed)

### 4.1 frame_0069 intermittently hangs the VLM server
- **Symptom:** frame_0069 (t=136 s, a wide-hall shot with banners) makes the VLM server
  hang — no response after 240 s; all other frames return in ~5 s. Fails consistently
  across 3 attempts (~360 s total); succeeds intermittently (once per two full runs).
- **Current behavior:** the frame is skipped with an honest placeholder note
  (`(beschrijving mislukt: …)`) and ingestion continues (owner decision 2026-11-24).
- **Owner's action:** check the VLM terminal logs on `192.168.69.20` for frame_0069 — look
  for clues (server overload, specific image characteristic, GPU issue). Then re-run the
  affected frame(s) in a test run.

### 4.2 VLM OCR errors on small/angled text (must-items M5/M6)
- **Symptom:** at the plan-fixed 1280 px frame scale, the VLM mis-transcribes small/angled
  text:
  - Event title screen: "H2S Demo-spot / Techniek & Technologie / De Knap, Vlissingen" instead of "KPI Demo-event / Robotica & Technologie / 12 oktober 13:30–17:00 / De KAAP, Vlissingen"
  - Credits card: "KiK|MPI" instead of "KicMPi"; "Programmaman" instead of "Programmamanager"; "Soram" instead of "Sorama"; "DRIVING INNOVATION" → "BUILDING REVOLUTIONS" / "DRINKING INNOVATION"
- **Root cause:** 1280 px wide is 2/3 of the source (1920 px); small text is ~25–30 px and
  the VLM cannot read it reliably.
- **Planned mitigation (owner's choice, not done):** increase the frame scale (e.g. 1920 px
  or 1600 px) or use `PDF_RENDER_DPI`-style knobs for video frames; re-run the benchmark.
- **Do not** change the frame scale silently — it is a plan-level decision; propose it and
  record the owner's call in the execution log.

### 4.3 Q7 retrieval fails (theme banners)
- **Symptom:** query "Welke thema-borden hangen er in de hal?" returns LOCK/ENERGY/FOOD
  chunks but never the WATER chunk (start=114); the expected window 01:46–01:54 is not in
  the top-3. WATER is in the corpus (the chunk at start=114 contains `WATER`).
- **Possible causes:** retrieval quality (top-k), chunk size/overlap, embedding model
  behavior on this content. Not yet investigated.

### 4.4 Speech windows: 40/69 blocks have `### Spoken`
- **Symptom:** the benchmark expects `### Spoken` in "almost every block"; the current
  2 s blocks often contain no line whose midpoint falls inside them (long lines, e.g.
  [00:00:00 – 00:00:16], have their midpoint in a different window).
- **Related to §3:** the §3 design (time-stamps defined first, all audio per window) solves
  this by construction.

### 4.5 Block count: 69 vs expected ~45–60
- **Symptom:** the benchmark expects ~45–60 scene runs (band 45–60); the pipeline produces
  69 (pHash keeps nearly every frame on this motion-heavy footage). Boundary spot-checks
  all pass (delta 0 s); the count is above the band.
- **Possible fixes (owner's choice):** raise `PHASH_THRESHOLD` (config-tunable, not a UI
  setting), or adopt explicit scene-change detection (the §3 design).

### 4.6 Minor
- `fitz` deprecation warning (`import fitz` → `import pymupdf`) — cosmetic; the app works.
- The `start=130`/`start=128` chunks (end-of-video credits) and `start=82` chunks contain
  "ebase"/"Sorama" fragments — OCR noise, not structural.

## 5. The new 50+ minute video (test target)

**File:** `example-video/INNO-BREAK ism Equans - GACS.mp4` (outside the repo — never commit it).

- **Facts:** 3307 s (~55 min), 2.05 GB, h264 1440×1080 @ 30 fps, AAC 48 kHz stereo.
- **Kind of video:** a detailed presentation with slides (the most common major frame-change)
  and important speech — unlike the 2-minute event recap.
- **Upload limit:** 5 GB (`UPLOAD_MAX_MB_VIDEO=5120`) — fits (2.05 GB).
- **Expected cost at fps=0.5:** ~1654 sampled frames → pHash dedup (presentation footage
  should dedupe to ~one frame per slide — expect a few hundred) → ~5 s per VLM call →
  tens of minutes of VLM time. Worth measuring (that is the point of the test).
- **The plan-fixed 1280 px frame scale and the frame-per-unique-frame block model are
  expected to struggle with this video.** Test it **after** the §3 design change (or at
  least after 4.1/4.2), not before — otherwise the result will conflate the design gap with
  the real quality issues.

## 6. Suggested order for the new session

1. **Investigate frame_0069** (owner's action — check VLM logs; re-run the frame in a test
   run). Do not guess.
2. **Restructure the video pipeline** to the §3 design model (time-stamps first, multiple
   visuals per time-stamp, all audio present in each window, explicit frame-change
   detection). This is the main work. Keep the canonical Markdown contract (§4.2 of the
   plan) — the §3 model is compatible with it (one block per window, `### Visual` +
   `### Spoken`).
3. **Fix VLM OCR** (frame scale / DPI decision — owner's call; re-run the benchmark).
4. **Investigate Q7** (WATER banner retrieval) and the associated-query quirks.
5. **Re-run the benchmark** (structure, boundary spot-checks, key-content checklist,
   ground-truth queries, speech windows) and update §12 of the plan.
6. **Test the 50+ minute presentation video** (§5) — upload via the UI, watch the v2 step
   list, verify the Markdown + chunks + retrieval.
7. **Final docs pass**: README, `.env.example`, `PLAN_WEBAPP_V2.md` §12 (record the new
   results), and this doc (mark resolved items).
