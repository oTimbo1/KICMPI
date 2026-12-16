#!/bin/bash
#
# Summary server (llama.cpp, text-only role) — KicMPi RAG project
#   Role:     generates the short grounded NL answer from retrieved Markdown chunks
#             (Dutch, citations [source, page], abstains when chunks have no answer).
#   Alias:    "summary" — the model id configured in the web app's Settings tab.
#             Runs the SAME Qwen3-VL-8B weights as the visual-to-text server on
#             8084, but text-only — no mmproj needed.
#   Source:   https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF   (Q8_0)
#   Endpoint: http://<this-system-ip>:8082  →  POST /v1/chat/completions (OpenAI-compatible)
#   Port:     8082 (8080 is reserved on the model system — see MODELS.md)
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
PORT=8082
REPEAT_PENALTY=1.05   # mild; blunts degeneration loops (see start-visual-to-text.sh)

if [[ ! -f "$MODEL" ]]; then
    echo "ERROR: model file not found: $MODEL" >&2
    echo "       → adjust MODEL in the configuration block above for this machine." >&2
    exit 1
fi

while true; do
    echo
    echo "Starting summary server on 0.0.0.0:${PORT} ..."

    "$LLAMA_SERVER" \
      --alias "summary" \
      --batch-size 512 \
      --cache-type-k q8_0 \
      --cache-type-v q8_0 \
      --ctx-size 16384 \
      --flash-attn on \
      --host 0.0.0.0 \
      --jinja \
      --model "$MODEL" \
      --n-gpu-layers all \
      --parallel 1 \
      --port "$PORT" \
      --repeat-penalty "$REPEAT_PENALTY" \
      --ubatch-size 512 \
      --verbosity 4

    echo
    echo "Summary server stopped or crashed."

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
