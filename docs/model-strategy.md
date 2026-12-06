# Model Strategy

Do **not** train from scratch. Start from a strong multilingual model, serve it via hosted inference, then LoRA/QLoRA fine-tune on MAGO Corpus for Derja.

## Live provider decision (2026-12-06) — STAY FREE

Hard constraint from Ahmed: **free only** — no paid services, no purchased credits.

- **Primary live provider: Gemini via Google AI Studio free tier** (`gemini-3.5-flash-lite`, provider `apps/api/app/providers/gemini.py`, selected when `GEMINI_API_KEY` is set). Uses Ahmed's existing AI Studio account — no new account, no cost. Model chosen by **live probing on 2026-12-06** with that account's key (full `GET /v1beta/models` list: 50 models): `gemini-2.5-flash` is listed but returns **404 "no longer available to new users"** (Google's error message itself recommends the 3.5 Flash-Lite line); `gemini-3.5-flash` replies but truncates as its thinking tokens consume the output budget; `gemini-3.5-flash-lite` returned a complete, coherent Tunisian Derja answer — so Lite is the default (`GEMINI_MODEL` can override). Live Derja + French calls and a benchmark run are recorded in `BUILD_REPORT.md`.
- **Correction — Hugging Face inference is NOT free any more.** Since autumn 2026, free HF accounts get zero Inference Providers credits (calls return HTTP 402 until credits are bought; PRO $9/mo includes only $2 of credit). HF therefore stays MAGO's model/dataset **hub**, not its free inference brain. The `huggingface` provider remains in the codebase for if/when credits are ever approved.
- **Alternative preset (config only, untested): Groq free tier** — OpenAI-compatible (`https://api.groq.com/openai/v1`), documented in `.env.example`. No Groq account exists yet, so this is **not** claimed as tested.
- **Demo provider stays the default** when no key is set: offline, zero cost.

## Long-term model direction (fine-tuning base)

Primary recommendation: **Qwen2.5-7B-Instruct** (Apache 2.0 for the 7B size, 29+ languages incl. Arabic, up to 128K context) — see `research/model-evaluation.md` for verified facts, sources, and caveats. Qwen3's published language list explicitly names Tunisian among its Arabic dialects, which no other evaluated family does.

Fallbacks: Mistral 7B (Apache 2.0, strong French, weaker Arabic), Llama 3.1 8B (128K context, but Llama Community Licence and Arabic not among its 8 officially supported languages).

Rules: never assume free inference is unlimited (free tiers are rate windows, not hard guarantees); document hardware + cost before any training run; never download large models without warning (dry-run only in this repo).
