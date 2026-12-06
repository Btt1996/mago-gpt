# MAGO GPT 🇹🇳

**Intelligence born in Carthage.**

MAGO GPT is Tunisia's own general-purpose AI assistant — named after **Mago**, the Carthaginian scientist and agricultural writer whose 28-volume work was so valued that Rome preserved it after Carthage fell. It is built for exceptional understanding of **Tunisian Derja**, Arabic, French and English, including Arabizi and Arabic/French code-switching.

> Status: **Milestone 1 + 2 MVP — working, tested locally, with a real free model connected.** Runs in demo mode with no API key and no cost. Set `GEMINI_API_KEY` (Google AI Studio **free tier**) to use the live Gemini provider — verified live 2026-12-06, see `BUILD_REPORT.md`.

## Features (MVP)

- Modern conversational UI (original MAGO identity: deep dark theme, Tyrian purple + gold)
- Streaming responses (SSE), markdown + code syntax highlighting
- Copy + regenerate response, conversation history (localStorage), new conversation
- Arabic RTL auto-direction, language selector: Auto / Derja / العربية / Français / English
- Modular AI providers: `demo` (default, offline), `gemini` (Google AI Studio free tier — primary live provider), `huggingface`, `openai_compatible` (incl. a documented Groq free-tier preset in `.env.example`, config-only/untested)
- MAGO Corpus: seed dataset + cleaning pipeline
- MAGO Benchmark: 50 seed questions + honest evaluator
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
4. **AI customisation** 🚧 — model benchmarking, small LoRA experiments
5. **Public launch** ⬜ — production deploy, rate limiting, beta testers

See `docs/`, `research/model-evaluation.md`, and `BUILD_REPORT.md` for verified results and limitations. No benchmark result in this repo is fabricated — the demo provider's benchmark score is reported honestly and is low, as expected for a canned-response demo.
