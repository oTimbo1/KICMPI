#!/bin/bash
#
# Qwen3-VL-8B-Instruct summary server (llama.cpp, text-only role) — KicMPi RAG project
#   Role:     generates the short grounded NL answer from retrieved Markdown chunks
#             (Dutch, citations [source, page], abstains when chunks have no answer).
#             Runs the SAME Qwen3-VL-8B weights as the vision server on 8084, but
#             text-only — no mmproj needed. The alias stays "qwen3-8b" (the app's
#             configured summary model id).
#   Source:   https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF   (Q8_0)
#   Endpoint: http://<this-system-ip>:8082  →  POST /v1/chat/completions (OpenAI-compatible)
#   Port:     8082 (8080 is reserved on the model system — see MODELS.md)
#
cd "$(dirname "$0")"

LLAMA_SERVER="${LLAMA_SERVER:-./llama.cpp/build/bin/llama-server}"
# GGUF path on THIS machine — set via env or adjust the default below
# (suggested layout: see MODELS.md §3).
MODEL="${MODEL:-/path/to/Qwen3-VL-8B-Instruct-GGUF/Qwen3VL-8B-Instruct-Q8_0.gguf}"   # ← adjust
PORT=8082
REPEAT_PENALTY="${REPEAT_PENALTY:-1.05}"   # mild; blunts degeneration loops (see start-qwen3-vl.sh)

while true; do
    echo
    echo "Starting Qwen3-8B summary server on 0.0.0.0:${PORT} ..."

    "$LLAMA_SERVER" \
      --alias "qwen3-8b" \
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
      --verbosity 2

    echo
    echo "Qwen3-8B server stopped or crashed."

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
