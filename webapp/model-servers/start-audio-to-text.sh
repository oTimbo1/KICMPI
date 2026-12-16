#!/bin/bash
#
# Audio-to-text server (Lemonade Server, Docker) — KicMPi RAG project
#   Role:     audio-to-text converter: video audio + audio files
#             → timestamped segments (→ Markdown by the web app backend)
#   Model id: Lemonade serves its registered models under their own ids — the
#             web app sends "Whisper-Large-v3" (the exact id from GET /v1/models).
#             Unlike the llama.cpp servers there is no alias to rename here.
#   Source:   ghcr.io/lemonade-sdk/lemonade-server:latest  (see
#             https://lemonade-server.ai/docs/guide/install/docker/)
#   Endpoint: http://<this-system-ip>:8083
#             GET  /v1/models
#             POST /v1/audio/transcriptions  (OpenAI-compatible, verbose_json)
#
# Usage:
#   ./start-audio-to-text.sh   # start (idempotent — safe to re-run), then an
#                              # interactive control panel in the same
#                              # terminal: status / stop / restart /
#                              # stop+remove / stream logs / quit
#
# Stop / restart / logs — the panel does all of this; plain docker commands
# work from any terminal as before:
#   docker stop lemonade-server
#   docker start lemonade-server
#   docker logs -f lemonade-server
#
cd "$(dirname "$0")"

# 🔒 Port policy (see MODELS.md): port 8080 on this system is RESERVED
# (pre-existing non-RAG service) — never use it. 8083 = audio.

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

echo
echo "--------------------------------------------------------"
echo " Lemonade Server - Interactive Control Panel"
echo " (plain docker commands work from any terminal too)"
echo "--------------------------------------------------------"
echo "  [i] Show container status"
echo "  [s] Stop container"
echo "  [r] Restart container"
echo "  [x] Stop & Remove container (clean)"
echo "  [l] Stream container logs (-f)"
echo "  [q] Quit this script (leave container running)"
echo "--------------------------------------------------------"

while true; do
    echo
    # Ctrl+C / Ctrl+D at the prompt exits the script (container keeps
    # running) instead of failing read and looping forever.
    read -rp "Choose action [i, s, r, x, l, q]: " choice || {
        echo
        echo "Exiting script. Container remains running in the background."
        break
    }
    case "$choice" in
        i|I)
            echo "-> Container status:"
            docker ps -a --filter "name=lemonade-server" \
                --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
            ;;
        s|S)
            echo "-> Stopping container..."
            docker stop lemonade-server
            ;;
        r|R)
            echo "-> Restarting container..."
            docker restart lemonade-server
            ;;
        x|X)
            echo "-> Stopping and removing container..."
            docker rm -f lemonade-server
            echo "-> Done. Container removed (re-run ./start-audio-to-text.sh to recreate it)."
            break
            ;;
        l|L)
            echo "-> Streaming logs (Ctrl+C stops the stream and returns to the menu)..."
            # Trap INT in THIS shell only while the stream runs: trapped
            # signals reset to their default in children, so Ctrl+C still
            # kills `docker logs`, the trap no-ops, and the script returns
            # to the menu instead of exiting.
            trap ':' INT
            docker logs -f lemonade-server
            trap - INT
            ;;
        q|Q)
            echo "-> Exiting script. Container remains running in the background."
            break
            ;;
        *)
            echo "Invalid option. Please choose i, s, r, x, l, or q."
            ;;
    esac
done
