![MAGO GPT — Intelligence born in Carthage](docs/images/mago-brand-hero.jpg)

# MAGO GPT 🇹🇳

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-FastAPI-green?logo=python)](apps/api)
[![Next.js](https://img.shields.io/badge/Next.js-14-black?logo=nextdotjs)](apps/web)

**Intelligence born in Carthage.**

MAGO GPT is Tunisia's own general-purpose AI assistant — named after **Mago**, the Carthaginian scientist and agricultural writer whose 28-volume work was so valued that Rome preserved it after Carthage fell. It is built for exceptional understanding of **Tunisian Derja**, Arabic, French and English, including Arabizi and Arabic/French code-switching.
## What it looks like

![MAGO GPT features](docs/images/mago-features.jpg)

*MAGO GPT speaks Tunisian Derja, Arabic, French and English, with RTL support, live conversation, a choice of AI provider, research-backed answers and conversation history.*

![MAGO GPT features, alternate board](docs/images/mago-features-alt.jpg)

*The same features board in the purple-and-gold MAGO theme.*

## Why MAGO?

Most multilingual assistants treat Tunisian Derja as a footnote. MAGO is built Derja-first, with its own corpus and its own benchmark — and it reports honest scores, including the bad ones. See [`benchmark/`](benchmark) for the methodology and the full results log.

**Measured results (2026-12-06, Gemini `gemini-3.5-flash-lite`, Google AI Studio free tier):**

| Set | Score |
|---|---|
| Original 50 questions, keyword scorer | **89.6%** (43/48 auto-scored) |
| Expanded 150 questions, keyword scorer | **86.5%** (128/148 auto-scored) |
| Sealed held-out set, independent judge | **96.0%** |
| Same sealed set, human-reviewed | **98.0%** |

Weakest area: Tunisian geography — exactly what MAGO Corpus is meant to fix. The demo provider (a canned-response stub, offline) scores 29.2%, as expected; no result in this repo is fabricated.

> Status: **working MVP, tested locally with a real free model connected.** Runs in demo mode with no API key and no cost. Set `GEMINI_API_KEY` (Google AI Studio **free tier**) to use the live Gemini provider — verified live 2026-12-06, see `BUILD_REPORT.md`. **Not deployed publicly yet** — run it locally for now.

## Features

- Modern conversational UI (original MAGO identity: deep dark theme, Tyrian purple + gold)
- Streaming responses (SSE), markdown + code syntax highlighting
- Copy + regenerate response, conversation history (localStorage), new conversation
- Arabic RTL auto-direction, language selector: Auto / Derja / العربية / Français / English
- Modular AI providers: `demo` (default, offline), `gemini` (Google AI Studio free tier — primary live provider), `huggingface`, `openai_compatible` (incl. a documented Groq free-tier preset in `.env.example`, config-only/untested)
- MAGO Corpus: seed dataset + cleaning pipeline
- MAGO Benchmark: 150 questions + honest evaluator (target: 500 manually reviewed questions)
- Training scaffolding: LoRA/QLoRA config + dry-run script (no model downloads)

## Stack

| Layer | Tech |
|---|---|
| Frontend | Next.js 14 (App Router), TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | In-memory (PostgreSQL + pgvector planned — docker-compose provided, but the API does not read `DATABASE_URL` yet; compose untested, no Docker in sandbox) |
| AI | Provider interface; Gemini (AI Studio free tier) live, HF / OpenAI-compatible optional; PEFT LoRA for fine-tuning |

## Run it

Backend:
```bash
cd apps/api
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# http://localhost:8000/health
```

Frontend:
```bash
cd apps/web
npm install
npm run dev   # http://localhost:3000
```

Tests:
```bash
cd apps/api && python -m pytest -q
cd ../../benchmark && python evaluate.py
cd ../corpus && python pipeline/clean.py data/seed_examples.jsonl --out /tmp/cleaned.jsonl
```

## Roadmap

1. **Foundation** ✅ — architecture, branding, repo, working demo provider
2. **Functional MVP** ✅ — chat UI, streaming, history, RTL, Derja system prompt
3. **MAGO Corpus** 🚧 — dataset investigation, pipeline, documentation (seed done)
4. **MAGO Benchmark** 🚧 — 150 questions done, target 500 manually reviewed
5. **AI customisation** 🚧 — model benchmarking, small LoRA experiments
6. **Public launch** ⬜ — production deploy, rate limiting, beta testers

See `docs/`, `research/model-evaluation.md`, `AUDIT_REPORT.md`, and `BUILD_REPORT.md` for verified results and limitations. No benchmark result in this repo is fabricated — the demo provider's benchmark score is reported honestly and is low, as expected for a canned-response demo.
