# Model servers — prep guide (model system)

> For the **KicMPi RAG project**. This folder contains everything needed to run the model servers on the project's model system (a GPU machine on the same LAN as the app host). Copy the whole `model-servers/` folder there and edit the **configuration block at the top of each llama.cpp script** (model paths for that machine — see §3 for the suggested layout). The scripts are fully self-contained: they read nothing from environment variables, `.env` files or other parts of the repository.
>
> The KicMPi web app (Docker, on the app host) reaches these servers **only via IP:port** — entered once in the app's **Settings tab** (or via `.env`). Nothing in the web app knows or depends on the model system otherwise.

> **Naming convention (2026-12-16):** the servers are named by **function**, not by model —
> scripts (`start-embedding.sh`, `start-summary.sh`, `start-visual-to-text.sh`,
> `start-audio-to-text.sh`), llama.cpp aliases and the app's configured model ids all use
> the role names (`embedding`, `summary`, `visual-to-text`, `audio-to-text`). Swapping the
> weights behind a role therefore never touches the web app's configuration. Model names
> below appear only where they matter for setup (which files to download). The one
> exception: the audio server runs **Lemonade**, which serves its registered models under
> their own ids — the app sends `Whisper-Large-v3` there (the exact id from `GET /v1/models`).

## 1. The four model servers (models all from Hugging Face, GGUF where applicable)

| # | Role (script · alias) | Model | Runtime | HF source | Recommended file(s) | ≈ Size | Port |
|---|---|---|---|---|---|---|---|
| 1 | **Embedding** (`start-embedding.sh` · `embedding`) — chunks + queries → 1024-dim vectors | **BGE-M3** | llama.cpp (`llama-server --embedding`) | [`lm-kit/bge-m3-gguf`](https://huggingface.co/lm-kit/bge-m3-gguf) | `bge-m3-q8_0.gguf` (or `bge-m3-F16.gguf`) | ≈0.7–1.2 GB | **8081** |
| 2 | **Summary** (`start-summary.sh` · `summary`) — grounded NL answer from chunks | **Qwen3-VL-8B-Instruct** (text-only role) | llama.cpp (`llama-server`) | [`Qwen/Qwen3-VL-8B-Instruct-GGUF`](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF) | `Qwen3VL-8B-Instruct-Q8_0.gguf` (same weights as #3; no mmproj needed for text) | ≈9 GB | **8082** ⚑ |
| 3 | **Visual-to-text** (`start-visual-to-text.sh` · `visual-to-text`) — PDF pages + video frames → Markdown | **Qwen3-VL-8B-Instruct** | llama.cpp (`llama-server --mmproj`) | [`Qwen/Qwen3-VL-8B-Instruct-GGUF`](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF) | model `Qwen3VL-8B-Instruct-Q8_0.gguf` + **mmproj** `mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf` | ≈10–11 GB incl. mmproj | **8084** |
| 4 | **Audio-to-text** (`start-audio-to-text.sh` · model id `Whisper-Large-v3`) — video audio + audio files → timestamped segments | **whisper-large-v3** | **Lemonade Server** (Docker — one container serving the OpenAI-compatible `/v1/audio/transcriptions` + `/v1/models`; bundles whisper.cpp) | [`ggerganov/whisper.cpp` → `models/`](https://huggingface.co/ggerganov/whisper.cpp/tree/main/models) | `ggml-large-v3.bin` (f16, ≈3.1 GB — **recommended**) or `ggml-large-v3-q5_0.bin` (≈2 GB) | ≈3.1 GB (f16) — CPU is fine | **8083** |

> ⚑ **Port note:** 🔒 **port 8080 is RESERVED** on the model system (pre-existing non-RAG service) and must **never** be used by the RAG system or any of its scripts/defaults. Actual layout: 8080 = reserved, 8081 = embedding, 8082 = summary, 8083 = audio-to-text (via Lemonade Server), 8084 = visual-to-text. The model system's LAN IP has changed over time (historically `192.168.69.20`, currently `192.168.69.11`) — the app host reaches it **only via the IP:port entered in the Settings tab**, so an IP change is a UI edit, not a code change.
>
> **History:** the summary server (8082) runs the **same Qwen3-VL-8B-Instruct Q8_0 weights** as the visual-to-text server (replacing a former separate text model, 2026-12-14). On 2026-12-16 the scripts, aliases and app-side model ids were renamed from model names to the function names above — after restarting the servers with the new scripts, reset the four model-id fields in the app's Settings tab (or clear `settings.json` on the `config` volume) so they match.

## 2. VRAM budget (one GPU, all four running)

| Model | Quat | ≈ VRAM |
|---|---|---|
| BGE-M3 (embedding) | q8_0 | ≈0.7–1.2 GB |
| Qwen3-VL-8B (summary, text-only) | Q8_0 | ≈9–10 GB |
| Qwen3-VL-8B (visual-to-text) | Q8_0 + mmproj Q8_0 | ≈10–12 GB |
| whisper-large-v3 (audio-to-text, inside Lemonade) | f16 | ≈3.1 GB (or 0 — runs fine on CPU) |
| **Total** | | **≈23–26 GB** |

- **The project model system** (AMD Ryzen AI Max+ 395, 64 GB unified memory) runs all four comfortably.
- **Smaller cards:** the summary role no longer needs a separate small text model — it shares the
  VLM weights. On a tight card you can run 8082 and 8084 from one process only if you repoint the
  app's Settings tab (both roles are OpenAI-compatible chat); otherwise drop whisper to CPU and/or
  use a smaller quant of the Qwen3-VL weights. The VLM is only needed during batch ingestion
  (not at query time — tooling doc §3.9: VLM and summary LLM rarely overlap).

## 3. Download the models

Suggested layout (adjust to your machine):

```
~/AI/models/
├── bge-m3/bge-m3-q8_0.gguf                             # ✅ current
├── Qwen3-VL-8B-Instruct-GGUF/                          # ✅ current — shared by summary (8082) + vision (8084)
│   ├── Qwen3VL-8B-Instruct-Q8_0.gguf
│   └── mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf   # ← the vision projector (only 8084 loads it)
└── whisper-large-v3/ggml-large-v3.bin                  # ← f16 (current; q5_0 also available)
```

For the three llama.cpp models, e.g. with `huggingface-cli`:

```bash
huggingface-cli download lm-kit/bge-m3-gguf bge-m3-q8_0.gguf --local-dir ~/AI/models/bge-m3
huggingface-cli download Qwen/Qwen3-VL-8B-Instruct-GGUF Qwen3VL-8B-Instruct-Q8_0.gguf mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf --local-dir ~/AI/models/Qwen3-VL-8B-Instruct-GGUF
```

**Whisper (via Lemonade):** no manual download needed — Lemonade pulls the model from the Hugging Face registry into its own volume on first use (or you can register a custom model with a local `ggml-large-v3.bin` checkpoint via the Lemonade App/CLI). The same `ggml-large-v3.bin` (f16) is used either way. The optional manual download is still possible:

```bash
huggingface-cli download ggerganov/whisper.cpp ggml-large-v3.bin --local-dir ~/AI/models/whisper-large-v3
```

(Exact file names may differ slightly per repo revision — pick the matching quant in the repo file list; the scripts only care about the path you set.)

## 4. Start the servers

Each llama.cpp script uses a simple restart loop (crash → "terminate or restart in 2 s"), binds **`0.0.0.0`** so the app host on the LAN can reach it, and assumes `llama.cpp` is checked out next to the scripts — adjust `LLAMA_SERVER` in its configuration block if your build lives elsewhere. Each script fails fast with a clear message if a configured model file is missing.

```bash
chmod +x start-*.sh

# embedding / summary / visual-to-text (llama.cpp):
./start-embedding.sh        # → http://<this-ip>:8081
./start-summary.sh          # → http://<this-ip>:8082  (Qwen3-VL weights, text-only)
./start-visual-to-text.sh   # → http://<this-ip>:8084  (same weights + mmproj)

# audio (Lemonade Server, Docker — see start-audio-to-text.sh):
./start-audio-to-text.sh   # → http://<this-ip>:8083   (binds 0.0.0.0:8083 → container 13305)
```

Run each in its own terminal/tmux pane (or `nohup ... &`). The Lemonade container is a plain `docker run` with `--restart unless-stopped`; after start, `start-audio-to-text.sh` drops into an interactive control panel in the same terminal (status / stop / restart / stop+remove / stream logs / quit). Plain `docker stop` / `docker start` / `docker logs -f lemonade-server` work from any terminal as before.

> ⚠️ **Embedding `--batch-size` (2026-11-03, found during integration):** the physical batch
> must be able to fit a single long input. The web app's Markdown chunks target ≤ ~500
> tokens; with the old default of `512` llama.cpp returned `HTTP 500 — input is too large
> to process` for longer chunks. The script sets **`--batch-size 8192`** (and, since
> 2026-12-16, a matching `--ubatch-size 8192`). **If the embedding server is currently
> running with the old values, restart it with this script** — or leave it: the web app
> defensively segment-averages any input > 400 words, so it works either way (8192 is
> just cleaner).

> ⚠️ **Qwen3-VL `--image-min-tokens` (2026-11-25, model system):** the llama.cpp server
> warns that Qwen3-VL models should run with `--image-min-tokens` set explicitly; the
> script now passes **`--image-min-tokens 1024`** (the value the server recommends).
> **If the visual-to-text server is still running with the old flag set, restart it with
> this script.**

> ⚠️ **Repeat penalty (2026-12-16):** both Qwen scripts run with `--repeat-penalty 1.05`
> (mild, set in the script's configuration block) to blunt degeneration loops on dense
> pages. Takes effect on the next restart of those servers.

## 5. Verify (from the app host, or any LAN machine)

```bash
curl http://<model-ip>:8081/v1/models    # embedding       → expect {"data":[{"id":"embedding",...}]}
curl http://<model-ip>:8082/v1/models    # summary         → expect {"data":[{"id":"summary",...}]}
curl http://<model-ip>:8084/v1/models    # visual-to-text  → expect {"data":[{"id":"visual-to-text",...}]}
curl http://<model-ip>:8083/v1/models    # audio-to-text   → expect {"data":[{"id":"Whisper-Large-v3",...}]}  (Lemonade's own model id)
curl -s http://<model-ip>:8083/v1/audio/transcriptions \
     -F "file=@<5s-audio.wav>" -F "model=Whisper-Large-v3" -F "language=nl" -F "response_format=verbose_json" \
     # → {"text":…,"language":"nl","duration":…,"segments":[{"start":…,"end":…,"text":…}, …]}
```

The web app's **Settings tab** ("Test verbinding" per model) runs exactly these probes and shows green/red in the UI — so the same check is one click in the app.

## 6. Notes & gotchas

- **whisper.cpp is not llama.cpp.** The "GGUF everywhere" constraint holds at the format/ecosystem level (same ggml family); the two runtimes are named separately everywhere (tooling doc decision log #2). whisper.cpp is a CLI with no HTTP server of its own, so the audio role is served by **Lemonade Server** (Docker), which bundles whisper.cpp and exposes the OpenAI-compatible `/v1/audio/transcriptions` + `/v1/models` surface. Lemonade — and never the web app — is the only glue; **nothing in the web app knows or depends on the audio runtime**.
- **Audio to whisper should be 16 kHz mono WAV.** In the full pipeline the web app's backend does the FFmpeg conversion (`ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le out.wav`) before calling the endpoint; the endpoint itself stays thin.
- **Ports by convention:** 8081 embedding / 8082 summary / 8083 audio-to-text / 8084 visual-to-text (8080 is reserved for a pre-existing non-RAG service — do not reuse it). If you must move one, update the value in the app's Settings tab (and optionally `.env`).
- **Firewall:** allow inbound TCP 8081–8084 on the model system for the LAN subnet if the app host sits on another machine.
- **Lemonade Server — security note:** the container runs unauthenticated and binds `0.0.0.0` inside the container (required for port publishing). Keep it on the project LAN only, the same trust boundary as the other servers — do not publish it beyond the LAN.
- **Language:** the web app passes the per-upload language (nl/en/de/fr) through the multipart form field; the Lemonade default for whisper.cpp models is auto-detect, which is not used by the v2 UI.
