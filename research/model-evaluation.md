# Foundation Model Evaluation — MAGO GPT

Verified via web search on 2026-12-06. Anything not sourced below is marked *unverified*. No benchmark scores are claimed for Derja specifically — **no public Derja benchmark was found in this search**, which is exactly why MAGO Benchmark exists.

| Model | Licence | Languages / Arabic | Context | Size / hardware |
|---|---|---|---|---|
| **Qwen2.5-7B-Instruct** (Alibaba) | Apache 2.0 (7B size; note 3B/72B use the Qwen Licence) | 29+ languages incl. Arabic and French | 131,072 (32,768 in shipped config; YaRN for full) | 7.6B; ~6 GB at Q4 on 8 GB GPU class hardware |
| **Llama 3.1 8B Instruct** (Meta) | Llama 3.1 Community Licence (custom; commercial OK under 700M MAU) | 8 officially supported: EN, DE, FR, IT, PT, HI, ES, TH — **Arabic NOT officially supported** (Llama 4 later lists Arabic) | 131,072 | 8B |
| **Mistral 7B Instruct v0.3** (Mistral AI) | Apache 2.0 | Strong European languages incl. French; Arabic support *unverified/weak* | 32,768 | 7.3B; ~4.4 GB at Q4 |
| **DeepSeek (open-weight line)** | MIT for recent open-weight releases (e.g. V4 Flash/Pro per sources); older models vary — check per-model | No published language list naming Arabic for flagship APIs; Qwen3 (Apr 2025) by contrast names Standard Arabic + 7 dialects **including Tunisian** | Up to 1M on recent API models (*per secondary sources*) | Large MoE flagships are not MVP-practical self-hosted |

## Sources
- Qwen2.5-7B specs/licence: https://atomic.chat/models/qwen2-5-7b-instruct
- Qwen licence nuance by size + VRAM: https://www.toolai.io/ai/qwen-2-5
- Llama 3.1 8B: 8 languages, Arabic absent, Community Licence: https://devupai.com/models/meta-llama-3.1-8b-instruct-turbo
- Llama 3.1 licence terms: https://www.hardais.com/models/meta/llama-3-1-8b
- Mistral 7B v0.3: Apache 2.0, 32,768 context: https://www.runlocalai.co/models/mistral-7b-instruct-v0.3
- Mistral vs Llama comparison: https://www.johal.in/comparison-mistral-7b-vs-llama-31-8b-local
- DeepSeek vs Qwen (Arabic/dialects, MIT weights, Qwen3 naming Tunisian): https://daleelai.com/en/deepseek-vs-qwen-en/
- Open Arabic models landscape: https://aiinarabia.com/arabic-ai/open-source-arabic-models-developers-guide-2026

## Recommendation
- **MVP hosted inference: Qwen2.5-7B-Instruct** via Hugging Face Inference (token in env only) — cleanest licence (Apache 2.0), explicit Arabic support, strong French/English, small enough for free/cheap tiers. Watch free-tier limits; never assume unlimited.
- **Later LoRA target: same Qwen2.5-7B base** with QLoRA on MAGO Corpus — one model family across serving + fine-tuning keeps the stack simple. Mistral 7B is the fallback if French quality dominates; Llama is disfavoured for MVP because Arabic is not officially supported and its licence is custom.
- **Derja performance of all candidates: unverified.** Measure with MAGO Benchmark before claiming anything.
