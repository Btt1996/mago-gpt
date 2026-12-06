# Model Strategy

Do **not** train from scratch. Start from an open-weight multilingual model, serve it via hosted inference, then LoRA/QLoRA fine-tune on MAGO Corpus for Derja.

Primary recommendation: **Qwen2.5-7B-Instruct** (Apache 2.0 for the 7B size, 29+ languages incl. Arabic, up to 128K context) — see `research/model-evaluation.md` for verified facts, sources, and caveats. Qwen3's published language list explicitly names Tunisian among its Arabic dialects, which no other evaluated family does.

Fallbacks: Mistral 7B (Apache 2.0, strong French, weaker Arabic), Llama 3.1 8B (128K context, but Llama Community Licence and Arabic not among its 8 officially supported languages).

Rules: never assume free inference is unlimited; document hardware + cost before any training run; never download large models without warning (dry-run only in this repo).
