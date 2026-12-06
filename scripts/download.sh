#!/usr/bin/env bash
# Download the model (~44 GB). Don't interrupt it: an interrupted download starts over from zero.
exec "$HOME/.local/bin/hf" download AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF \
  Qwen4-35B-A3B-Uncensored-AD-Q5_K_M.gguf \
  --local-dir "$HOME/models/qwen4-35b-a3b-uncensored"
