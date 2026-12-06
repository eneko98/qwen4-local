#!/usr/bin/env bash
# Start llama-server (if it isn't running), wait until the model is loaded, then open chat.py.
# When you leave the chat, the server is stopped again, unless it was already running before.
#
# Override settings per run, e.g.:  CPU_MOE=22 CTX=8192 ./scripts/run.sh --think
# Arguments after run.sh go to chat.py (--think, --system "...").
set -euo pipefail
cd "$(dirname "$0")/.."  # repo root, so paths work from any folder

LLAMA=${LLAMA:-$HOME/src/llama.cpp/build/bin}
MODEL=${MODEL:-$HOME/models/qwen4-35b-a3b-uncensored/Qwen4-35B-A3B-Uncensored-AD-Q5_K_M.gguf}
CPU_MOE=${CPU_MOE:-20}  # layers whose experts stay in RAM. 20 = fastest that fits 16 GB VRAM at 16k context; if slow, try 22
CTX=${CTX:-16384}       # context length in tokens
PORT=${PORT:-8080}
VENV=${VENV:-qwen-uncensored-exps}

URL="http://127.0.0.1:$PORT"
up() { curl -sf "$URL/health" >/dev/null; }

if up; then
  echo "Server already running on $URL, using it."
else
  mkdir -p logs
  # -ngl 99: all layers on GPU. --n-cpu-moe: put the experts of N layers in RAM.
  # -np 1: one conversation slot (more slots reserve more VRAM). --jinja: use the GGUF's chat template.
  "$LLAMA/llama-server" -m "$MODEL" -ngl 99 --n-cpu-moe "$CPU_MOE" -c "$CTX" -np 1 --jinja \
    --host 127.0.0.1 --port "$PORT" > logs/server.log 2>&1 &
  SERVER_PID=$!
  trap 'kill $SERVER_PID 2>/dev/null; wait $SERVER_PID 2>/dev/null; echo "Server stopped."' EXIT

  printf "Loading model"
  until up; do
    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
      echo; echo "llama-server exited. Last lines of logs/server.log:"; tail -n 20 logs/server.log; exit 1
    fi
    printf "."; sleep 1
  done
  echo " ready."
fi

"$VENV/bin/python" scripts/chat.py --url "$URL/v1" "$@"
