#!/bin/bash
#
# Visual-to-text server (llama.cpp + mmproj) — KicMPi RAG project
#   Role:     image-to-text converter of the full pipeline: PDF pages + sampled video
#             frames → Markdown (OCR + layout/figure descriptions), via
#             POST /v1/chat/completions with image input (OpenAI-compatible)
#   Alias:    "visual-to-text" — the model id configured in the web app's Settings tab
#   Source:   https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF
#             (model Q8_0 + mmproj Q8_0)
#   Endpoint: http://<this-system-ip>:8084
#   Port:     8084 (8082 runs the same weights in a text-only summary role)
#
# Sampling note: the script runs with --repeat-penalty 1.05 (mild) to blunt
# degeneration loops on dense pages (observed with the penalty off). The web
# app also cuts loops deterministically (pipeline/sanitize.py) — this is the
# first line of defence. Tune REPEAT_PENALTY in the block below if needed.
#
# This script is fully self-contained: everything it needs is configured in
# the block below — it reads nothing from environment variables, .env files
# or other parts of the repository.
#
cd "$(dirname "$0")"

# ── configuration — adjust these values for THIS machine ────────────────────
# (suggested model layout: see MODELS.md §3)
LLAMA_SERVER="./llama.cpp/build/bin/llama-server"    # llama.cpp build (next to this script by default)
MODEL="$HOME/AI/models/Qwen3-VL-8B-Instruct-GGUF/Qwen3VL-8B-Instruct-Q8_0.gguf"
MMPROJ="$HOME/AI/models/Qwen3-VL-8B-Instruct-GGUF/mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf"
PORT=8084
REPEAT_PENALTY=1.05

if [[ ! -f "$MODEL" || ! -f "$MMPROJ" ]]; then
    echo "ERROR: model file(s) not found:" >&2
    [[ -f "$MODEL" ]] || echo "       $MODEL" >&2
    [[ -f "$MMPROJ" ]] || echo "       $MMPROJ" >&2
    echo "       → adjust MODEL/MMPROJ in the configuration block above for this machine." >&2
    exit 1
fi

while true; do
    echo
    echo "Starting visual-to-text server on 0.0.0.0:${PORT} ..."

    "$LLAMA_SERVER" \
      --alias "visual-to-text" \
      --batch-size 512 \
      --cache-type-k q8_0 \
      --cache-type-v q8_0 \
      --ctx-size 16384 \
      --flash-attn on \
      --host 0.0.0.0 \
      --image-max-tokens 2048 \
      --image-min-tokens 1024 \
      --jinja \
      --mmproj "$MMPROJ" \
      --model "$MODEL" \
      --n-gpu-layers all \
      --parallel 1 \
      --port "$PORT" \
      --repeat-penalty "$REPEAT_PENALTY" \
      --ubatch-size 512 \
      --verbosity 4

    echo
    echo "Visual-to-text server stopped or crashed."

    read -t 5 -p "Terminate script entirely? (y/N): " choice
    choice=${choice:-n}

    if [[ "$choice" =~ ^[Yy]$ ]]; then
        echo "Exiting script."
        break
    else
        echo "Restarting server in 2 seconds..."
        sleep 2
    fi
done
