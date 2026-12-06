# BUILD REPORT — MAGO GPT Milestones 1 + 2

Built 2026-12-06 in `~/workspace/mago-gpt/`. Name: **MAGO GPT** (after Mago, Carthaginian scientist/writer) — not Carta/CARTA. Tagline: *Intelligence born in Carthage.*

## Verified results (actual execution, not claims)

| Check | Command | Real result |
|---|---|---|
| Backend tests | `cd apps/api && python -m pytest -q` | **6 passed** (health, models, chat, SSE stream, language detection ×4 languages, conversation CRUD) |
| Live API | `uvicorn app.main:app --port 8000` + `curl /health` | `{"status":"ok","service":"mago-gpt","provider":"demo"}` |
| Live streaming | `curl -N POST /api/chat/stream` with a Derja greeting | SSE token frames streaming a Derja (Arabic-script) demo reply, as expected |
| Frontend build | `cd apps/web && npm install && npm run build` | **Build succeeded** — route `/` 98.4 kB, 186 kB first load, static prerender |
| Corpus pipeline | `python corpus/pipeline/clean.py corpus/data/seed_examples.jsonl --out /tmp/cleaned.jsonl` | `kept=40 dropped_dupes_or_bad=0` (40 seed records) |
| Benchmark | `python benchmark/evaluate.py` | **Demo provider: 14/48 auto-scored = 29.2%** (2 questions manual-review). Honest low score — the demo provider is a canned stub, not a model. Not inflated. |
| Training dry-run | `python training/train_lora.py --dry-run` | Config OK, dataset 40 records, **no model downloaded** |

## What was built

- **Docs:** README, `docs/architecture.md`, `docs/model-strategy.md`, `docs/roadmap.md`, MIT LICENSE, `.env.example` (no secrets), `docker-compose.yml` (pgvector + api + web — **not executed: no Docker in the sandbox**, stated honestly in the file).
- **Backend `apps/api`:** FastAPI; modular providers (`base`, `demo`, `huggingface`, `openai_compatible`) selected by env vars only; language detection (Derja/Arabizi/Arabic/French/English heuristics); endpoints `/health`, `/api/models`, `/api/chat`, `/api/chat/stream` (SSE), conversation CRUD (in-memory; `DATABASE_URL` accepted, Postgres path is future work).
- **Frontend `apps/web`:** Next.js 14 App Router + TypeScript + Tailwind. Original dark identity (Tyrian purple `#6d28a8` + gold `#c9a227` on deep ink). Sidebar history in localStorage, new conversation, SSE streaming, react-markdown + remark-gfm + rehype-highlight, copy + regenerate, RTL auto-direction per message, language selector (Auto/Derja/العربية/Français/English), loading + error states, responsive (sidebar hidden on mobile).
- **MAGO Corpus `corpus/`:** plan + provenance/licensing rules, JSON schema, **40 original authored seed records** (Arabic script, Arabizi, code-switching; Tunis/Béja/Sfax/Sousse), stdlib cleaning pipeline (verified above).
- **MAGO Benchmark `benchmark/`:** methodology (500-question target), **50 original seed questions** across 10 categories, keyword-scoring evaluator run against the demo provider (score above).
- **Research `research/model-evaluation.md`:** Qwen / Llama / Mistral / DeepSeek compared with cited sources; Qwen2.5-7B-Instruct recommended (Apache 2.0, explicit Arabic support; Qwen3 names Tunisian among dialects). Derja performance of all candidates marked **unverified**.
- **Training `training/`:** LoRA/QLoRA plan with hardware estimates + cost warnings, `lora_config.yaml`, dry-run-validated skeleton. No model downloads were made.

## Known limitations

- Demo provider is canned/heuristic — useful replies about Tunisia/Mago, not a real LLM. Set `HUGGINGFACE_API_TOKEN` (HF_MODEL defaults to Qwen/Qwen2.5-7B-Instruct) or `OPENAI_API_KEY` for a live model.
- Conversations are in-memory in the API (lost on restart); the web UI persists its own history in localStorage. Postgres/pgvector wiring is scaffolded (docker-compose) but not implemented/tested.
- Frontend was build-verified, not browser-tested against the live API in this sandbox.
- Benchmark seed scoring is keyword-based; 2/50 questions need manual review; 500-question target not yet reached.
- Corpus is a 40-record seed, not a production dataset.

## Remaining / next steps (parent / Ahmed)

1. **GitHub:** local repo is ready to push (clean history on `main`, plus `dev` branch). The GitHub connector's `create_repository` is known to 403 ("Resource not accessible by integration") — create `mago-gpt` via the GitHub web UI as `Btt1996/mago-gpt`, add it as remote, push `main` + `dev`.
2. **Deployment options (all free-tier, nothing paid activated):**
   - *Hugging Face Spaces* — easiest for the API/demo; free CPU tier, sleeps when idle.
   - *Render free tier* — API + web as two services; sleeps after inactivity, needs a keep-warm ping.
   - *Cloudflare Pages* — excellent for the static-exportable frontend; API must live elsewhere (HF/Render).
   - Recommended combo: web on Cloudflare Pages + API on HF Spaces.
3. Add a real model key, run MAGO Benchmark against Qwen hosted inference, grow corpus toward 1k consented records, then first QLoRA run only with an approved compute budget.
