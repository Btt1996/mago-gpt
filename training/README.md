# Training — LoRA / QLoRA

Plan: fine-tune Qwen2.5-7B-Instruct (Apache 2.0) with LoRA/QLoRA on MAGO Corpus JSONL for Derja comprehension + code-switching.

## Hardware estimates (estimates, not quotes)
- QLoRA 7B, 4-bit: ~1 GPU with 16–24 GB VRAM (e.g. RTX 4090 / A10 class), a few hours for a small corpus epoch.
- LoRA bf16 7B: ~40+ GB VRAM. Start with QLoRA.
- **Cost warning:** no training run starts without a stated budget and explicit approval. No paid compute is used in this MVP.

## Safety rule
`train_lora.py --dry-run` validates config + data only. It never downloads a model in this repo's workflow — model downloads require a warning and approval first.
