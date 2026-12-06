# qwen4-local

Learning to run local LLMs (GGUF + llama.cpp) on an RTX 4080 SUPER under Arch WSL.

- **Model:** [AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF), `AD-Q5_K_M` (43.7 GB, mixture-of-experts, ~3B active params per token)
- **Paths:** models in `~/models/` (never in git), llama.cpp built with CUDA in `~/src/llama.cpp/`

## Usage

```bash
./scripts/download.sh   # once, ~44 GB; don't interrupt it, it restarts from zero
./scripts/chat.sh       # chat in the terminal
./scripts/serve.sh      # web chat + OpenAI-compatible API at http://localhost:8080
```

Override settings per run: `CPU_MOE=22 CTX=8192 ./scripts/serve.sh`

## Tuning notes (16 GB VRAM, 25 GB WSL RAM)

`--n-cpu-moe N` keeps the expert weights of N layers in system RAM; the rest of the model is on the GPU.
Too low and VRAM overflows into Windows shared memory, which halves the speed.

| CPU_MOE | context | VRAM used | prompt tok/s | generation tok/s |
|--:|--:|--:|--:|--:|
| 18 | 16k | 16.0 GB (overflows) | 101 | ~28 |
| **20** | **16k** | **15.6 GB** | **300** | **47–50** |
| 22 | 16k | 14.5 GB | 287 | 40–45 |

Measured with `-np 1` (one conversation slot).
