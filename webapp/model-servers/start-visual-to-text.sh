#!/bin/bash
#
# Visual-to-text server (llama.cpp + mmproj) — KicMPi RAG project
#   Role:     image-to-text converter of the full pipeline: PDF pages + sampled video
#             frames → Markdown (OCR + layout/figure descriptions), via
#             POST /v1/chat/completions with image input (OpenAI-compatible)
#   Alias:    "visual-to-text" — the model id the web app sends (Settings tab / .env)
#   Source:   https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF
#             (model Q8_0 + mmproj Q8_0)
#   Endpoint: http://<this-system-ip>:8084
#   Port:     8084 (8082 runs the same weights in a text-only summary role)
#
# Sampling note: the scripts run with --repeat-penalty 1.05 (mild) to blunt
# degeneration loops on dense pages (observed with the penalty off). The web
# app also cuts loops deterministically (pipeline/sanitize.py) — this is the
# first line of defence. Tune via REPEAT_PENALTY if needed.
#
cd "$(dirname "$0")"

LLAMA_SERVER="${LLAMA_SERVER:-./llama.cpp/build/bin/llama-server}"
MODEL="${MODEL:-/path/to/Qwen3-VL-8B-Instruct-GGUF/Qwen3VL-8B-Instruct-Q8_0.gguf}"
MMPROJ="${MMPROJ:-/path/to/Qwen3-VL-8B-Instruct-GGUF/mmproj-Qwen3VL-8B-Instruct-Q8_0.gguf}"
PORT=8084
REPEAT_PENALTY="${REPEAT_PENALTY:-1.05}"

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
      --image-min-tokens 1024 \
      --jinja \
      --mmproj "$MMPROJ" \
      --model "$MODEL" \
      --n-gpu-layers all \
      --parallel 1 \
      --port "$PORT" \
      --repeat-penalty "$REPEAT_PENALTY" \
      --ubatch-size 512 \
      --verbosity 2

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
