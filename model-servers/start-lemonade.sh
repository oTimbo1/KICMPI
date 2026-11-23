#!/bin/bash
#
# Lemonade Server (Docker) — KicMPi RAG project
#   Role:     audio-to-text converter: video audio + audio files
#             → timestamped segments (→ Markdown by the web app backend)
#   Source:   ghcr.io/lemonade-sdk/lemonade-server:latest  (see
#             https://lemonade-server.ai/docs/guide/install/docker/)
#   Endpoint: http://<this-system-ip>:8083
#             GET  /v1/models
#             POST /v1/audio/transcriptions  (OpenAI-compatible, verbose_json)
#   Needed:   full pipeline (yes) — the other three roles keep their
#             llama.cpp start scripts; Lemonade only hosts the audio role.
#
# Usage:
#   ./start-lemonade.sh           # start (idempotent — safe to re-run)
#
# Stop / restart / logs:
#   docker stop lemonade-server
#   docker start lemonade-server
#   docker logs -f lemonade-server
#
cd "$(dirname "$0")"

# 🔒 Port policy (see MODELS.md / PLAN_WEBAPP_V2.md): port 8080 on this system
# is RESERVED (pre-existing non-RAG service) — never use it. 8083 = audio.

HOST_PORT=8083

# Pull the image if needed, then (re)create the container.
docker pull ghcr.io/lemonade-sdk/lemonade-server:latest

if docker ps -a --format '{{.Names}}' | grep -qx lemonade-server; then
    docker rm -f lemonade-server >/dev/null
fi

docker run -d \
  --name lemonade-server \
  --restart unless-stopped \
  -p "${HOST_PORT}:13305" \
  -v lemonade-cache:/opt/lemonade/.cache/huggingface \
  -v lemonade-llama:/opt/lemonade/llama \
  -v lemonade-data:/opt/lemonade/.cache/lemonade \
  -v lemonade-config:/opt/lemonade/.config/lemonade \
  ghcr.io/lemonade-sdk/lemonade-server:latest

echo
echo "Lemonade Server starting on 0.0.0.0:${HOST_PORT} (OpenAI-compatible) ..."
echo "First-run model loading happens on the first request (or via the Lemonade UI/CLI)."
echo "Verify from the app host:  curl http://<this-ip>:${HOST_PORT}/v1/models"
