#!/bin/bash
#
# Embedding server (llama.cpp) — KicMPi RAG project
#   Role:     embeds Markdown chunks + user queries → dense 1024-dim vectors (Qdrant)
#   Alias:    "embedding" — the model id the web app sends (Settings tab / .env)
#   Source:   https://huggingface.co/lm-kit/bge-m3-gguf   (q8_0 recommended, f16 fallback)
#   Endpoint: http://<this-system-ip>:8081  →  POST /v1/embeddings (OpenAI-compatible)
#
cd "$(dirname "$0")"

LLAMA_SERVER="${LLAMA_SERVER:-./llama.cpp/build/bin/llama-server}"
# GGUF path on THIS machine — set via env or adjust the default below
# (suggested layout: see MODELS.md §3).
MODEL="${MODEL:?MODEL not set — e.g. export MODEL=~/AI/models/bge-m3/bge-m3-q8_0.gguf (see MODELS.md §3)}"
PORT=8081

while true; do
    echo
    echo "Starting embedding server on 0.0.0.0:${PORT} ..."

    "$LLAMA_SERVER" \
      --alias "embedding" \
      --embedding \
      --batch-size 8192 \
      --ctx-size 8192 \
      --host 0.0.0.0 \
      --model "$MODEL" \
      --n-gpu-layers all \
      --parallel 1 \
      --port "$PORT" \
      --ubatch-size 8192 \
      --verbosity 4

    echo
    echo "Embedding server stopped or crashed."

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
