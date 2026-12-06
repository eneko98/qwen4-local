#!/usr/bin/env bash
# Chat with the model in the terminal.
# Override any setting from the command line, e.g.:  CPU_MOE=24 CTX=16384 ./chat.sh
LLAMA=${LLAMA:-$HOME/src/llama.cpp/build/bin}
MODEL=${MODEL:-$HOME/models/qwen4-35b-a3b-uncensored/Qwen4-35B-A3B-Uncensored-AD-Q5_K_M.gguf}
CPU_MOE=${CPU_MOE:-20}   # layers whose experts stay in RAM. 20 = fastest that fits in 16 GB VRAM at 16k context (benchmarked). If it slows down, try 22
CTX=${CTX:-16384}        # context length in tokens (how much text the model sees at once)

exec "$LLAMA/llama-cli" -m "$MODEL" \
  -ngl 99 --n-cpu-moe "$CPU_MOE" -c "$CTX" --jinja "$@"
