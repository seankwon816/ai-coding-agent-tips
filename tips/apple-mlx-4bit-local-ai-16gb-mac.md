# Run 4-bit local models with Apple MLX unified memory on 16GB Macs

> Part of **ai-coding-agent-tips**: verified fixes and a zero-dependency local config auditor for Claude Code, Codex, Cursor, and MCP. [Browse the full index and 1-command linter in README](../README.md) (MIT, star to bookmark weekly updates).

**Checked on:** Apple MLX Unified Memory Documentation, `ml-explore/mlx-lm` README, and LM Studio App Documentation, 2026-12-08

## What goes wrong

Running local LLMs on a 16GB Apple Silicon laptop often leads to slow token generation and loud fan spin. Many users assume 16GB RAM is too small for local AI and give up or plan a 64GB upgrade.

In practice, two setup defaults cause most of the slowdown:

- Moving tensors across separate memory pools instead of using Apple Silicon's shared unified memory directly.
- Loading full FP16 or oversized unquantized weights that crowd out system RAM and force memory pressure on a 16GB machine.

## Fix

Switch the runtime to **Apple MLX** (or native `llama.cpp` on non-Apple hardware) and run **4-bit quantized** 7B to 8B models. Apple MLX keeps arrays in shared unified memory so the CPU and GPU operate on the same pool without copying data between devices, and 4-bit quantization compresses model weights to roughly one quarter of FP16 size so capable 7B to 8B models fit inside 16GB RAM completely offline.

### Option 1: Run Apple MLX from the terminal (`mlx-lm`)

```bash
pip install mlx-lm
mlx_lm.generate \
  --model mlx-community/Qwen2.5-7B-Instruct-4bit \
  --prompt "Summarize this log"
```

### Option 2: Toggle MLX or `llama.cpp` in LM Studio

1. Open LM Studio on Apple Silicon and pick an **MLX** 4-bit model build (or a 4-bit GGUF build via native `llama.cpp` if you are on Windows or Linux).
2. Download the 7B to 8B 4-bit weights once, then disconnect or stay offline with zero monthly cloud API bills.
3. Benchmark tokens per second on a fixed prompt both cold and warm while watching memory pressure in Activity Monitor, and keep context length sized for 16GB RAM so macOS does not swap to disk.

## Source

- https://ml-explore.github.io/mlx/build/html/usage/unified_memory.html: "Apple silicon has a unified memory architecture. The CPU and GPU have direct access to the same memory pool. MLX is designed to take advantage of that."
- https://ml-explore.github.io/mlx/build/html/usage/unified_memory.html: "In MLX, rather than moving arrays to devices, you specify the device when you run the operation."
- https://github.com/ml-explore/mlx-lm: "Support for quantizing and uploading models to the Hugging Face Hub."
- https://lmstudio.ai/docs/app: "Run llama.cpp (GGUF) or MLX models"
- https://lmstudio.ai/docs/app: "LM Studio can operate entirely offline, just make sure to get some model files first."

---

[All verified fixes & 1-command config auditor](../README.md)
