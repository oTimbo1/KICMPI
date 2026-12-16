#!/bin/bash
#
# Embedding server (llama.cpp) — KicMPi RAG project
#   Role:     embeds Markdown chunks + user queries → dense 1024-dim vectors (Qdrant)
#   Alias:    "embedding" — the model id configured in the web app's Settings tab
#   Source:   https://huggingface.co/lm-kit/bge-m3-gguf   (q8_0 recommended, f16 fallback)
#   Endpoint: http://<this-system-ip>:8081  →  POST /v1/embeddings (OpenAI-compatible)
#
# This script is fully self-contained: everything it needs is configured in
# the block below — it reads nothing from environment variables, .env files
# or other parts of the repository.
#
cd "$(dirname "$0")"

# ── configuration — adjust these values for THIS machine ────────────────────
# (suggested model layout: see MODELS.md §3)
LLAMA_SERVER="./llama.cpp/build/bin/llama-server"    # llama.cpp build (next to this script by default)
MODEL="$HOME/AI/models/bge-m3/bge-m3-q8_0.gguf"      # weights for this role
PORT=8081

if [[ ! -f "$MODEL" ]]; then
    echo "ERROR: model file not found: $MODEL" >&2
    echo "       → adjust MODEL in the configuration block above for this machine." >&2
    exit 1
fi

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
