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

---

## Update 2026-12-06 — Real FREE model brain connected (Gemini)

Decision (Ahmed, 2026-12-06: "Do what's best… but stay free"): live brain = **Gemini via Google AI Studio free tier** using Ahmed's existing connected AI Studio key. No paid services, no HF credits, no new accounts.

### Provider added
- `apps/api/app/providers/gemini.py` — `GeminiProvider` (chat + **real SSE streaming** via `:streamGenerateContent?alt=sse`, parsed chunk by chunk). Selected automatically when `GEMINI_API_KEY` is set; demo remains the default with no key. `/health` and `/api/models` verified reporting `provider: gemini` with the key present.
- Key handling: the key is read from the environment only — never hardcoded, logged, or committed. Live runs in this sandbox used the `custom.google-ai-studio` connector's `dynamic_credentials` surrogate, obtained and used in the same session (verified first with the connector's `list-models` read: 50 models).

### Model chosen — by live probing, not guessing
Full models list pulled for the account, then candidates probed with real calls:
- `gemini-2.5-flash` → **404** "no longer available to new users" (Google's error itself recommends the 3.5 Flash-Lite line); same for `gemini-2.5-flash-lite`.
- `gemini-3.5-flash` → replies but **truncates** (thinking tokens consume the output budget at 1024 max tokens).
- `gemini-3.5-flash-lite` → complete, coherent Derja reply → **chosen default** (`GEMINI_MODEL` can override).

### Tests
`python -m pytest -q` → **11 passed** (6 pre-existing + 5 new mocked Gemini tests: message/role mapping, system instruction, key header, SSE parsing, 429 propagation, provider-selection precedence). No network or real key in tests.

### Live verification (real calls through the provider code, 2026-12-06)
Derja prompt: «أهلا! اشرحلي بالدارجة التونسية: شنوّا هو MAGO GPT وعلاش تسمّى على اسم ماغو؟»

> أهلا! مرحبا بيك. أنا **MAGO GPT**، المساعد الذكي التونسي متاعك. باش نفهّمك بالدارجة، أنا نموذج ذكاء اصطناعي (AI) تمّ تطويري باش نفهمك ونتفاعل معاك بالطريقة اللي تحب عليها، سواء بالدارجة التونسية (بحروف عربية وإلا Arabizi)، بالعربية الفصحى، بالفرنسية، وإلا بالإنجليزية… تسمّيت على اسم **"ماغو" (Mago)**، العالم والكاتب القرطاجي العظيم… مشهور برشا في التاريخ باكتشافاته وكتبه في الفلاحة والعلوم الطبيعية، وين كتابو الشهير كان مرجع أساسي حتى عند الرومان لقرون طويلة… والشعار متاعي هو: **"Intelligence born in Carthage"**. *(full reply recorded in the run log; excerpted here)*

French prompt: «Bonjour ! Explique en français ce qu'est MAGO GPT et pourquoi il porte le nom de Magon le Carthaginois.»

> Bonjour ! Je suis **MAGO GPT**, l'assistant virtuel intelligent de la Tunisie… Je tire mon nom de **Magon** (ou *Mago Carthaginiensis*), un illustre agronome et scientifique carthaginois… célèbre pour avoir écrit une encyclopédie monumentale en 28 volumes sur l'agriculture… traduit en grec et en latin sur ordre du Sénat romain… *(excerpted)*

Streaming smoke test through the same provider: SSE stream returned live chunks («Ahla bik»). No 429s were hit during verification.

### Benchmark — Gemini vs demo stub
`python benchmark/evaluate.py --provider gemini --delay 7` (calls spaced for the free-tier rate window; raw answers in `benchmark/results/gemini-2026-12-06.json`):

| Provider | Passed | Score |
|---|---|---|
| demo stub | 14/48 | 29.2% |
| **gemini-3.5-flash-lite** | **41/48** | **85.4%** |

Full 50-question run, 0 errors, 2 manual-review (excluded from both scores, same method as the demo baseline). Per-category: derja 7/7, math 7/7, coding 4/4, logic 3/3, culture 7/8 — weakest: geography 1/3, arabic 1/2. Details in `benchmark/README.md`.

### Groq preset
`.env.example` documents a Groq free-tier preset (OpenAI-compatible, `https://api.groq.com/openai/v1`) — **config only, untested**: no Groq account exists yet.

### Limitations
- Free tier = rate windows + daily quotas, not unlimited; production use needs quota monitoring and the demo fallback.
- One early probe reply (gemini-3.5-flash-lite, before the MAGO system prompt was applied in the probe) invented a folk etymology for "Mago" — a reminder that system-prompt grounding matters and the benchmark, not anecdotes, is the quality measure.
- Sandbox quirk: httpx crashes on bracketed IPv6 entries in `NO_PROXY` (`[::1]`); `benchmark/evaluate.py` sanitises `NO_PROXY` at startup. Harmless elsewhere.
- Still not deployed (parent's step); conversations still in-memory.

---

## Update 2026-12-06 — Fix sprint: AUD-005 (multi-turn memory) + AUD-007 partial (rate limiting)

- **AUD-005 FIXED.** The web UI now creates a server conversation (`POST /api/conversations`) on first send, stores its id with the local conversation, and sends `conversation_id` with every stream request — the model finally has multi-turn memory in the real product. API contract: unknown `conversation_id` → 404 (no silent context-free creation); new `POST /api/conversations/{cid}/rewind` powers Regenerate without duplicating the last exchange. Server-id loss (API restart) recreates once **with a visible notice**; an unreachable API aborts the send visibly.
- **AUD-007 PARTIALLY FIXED.** Per-IP rate limiting (stdlib sliding window, `MAGO_RATE_LIMIT_PER_MIN`, default 20/min) on chat, streaming chat and conversation creation — clean 429 + `Retry-After`; `/health` and `/api/models` exempt. **Still open:** authentication, conversation ownership, quota monitoring — still a public-launch blocker.
- **Tests:** API **32 passed** (was 22; +6 memory, +4 rate-limit); benchmark scorer tests unchanged (3 passed, 4 xfailed); web build passes (99 kB / 186 kB).
- **Live proof:** two-turn exchange through the API with the Gemini provider — turn 1 gave name (Ahmed) and city (Béja) in Derja, turn 2 recalled both correctly in Derja. Demo-provider HTTP proof also recorded (full 4-message history stored; unknown id → 404).
- New findings filed by the audit during the sprint: AUD-026 (Send silently no-op on fresh start — fixed in the same web commit), AUD-027 (mid-stream client disconnect leaves a dangling user message — open, LOW). Details: `AUDIT_REPORT.md` §8, `AUDIT_LOG.md`.
- Commits on local `dev`: `688d829` (API), `0c1479c` (tests), `41908da` (web), plus this docs commit. Not pushed, not deployed.

## Update 2026-12-06 — Mission 3: quality + evaluation methodology

- Baseline failure analysis first (benchmark/mission3/BASELINE_ANALYSIS.md): of the 7 baseline keyword fails, 5 were scorer artifacts (answers verifiably correct), 1 genuine gap (Derja "merci" → يعيشك), 1 mixed.
- Improvements (general capabilities only, no benchmark hardcoding): strengthened system instructions (grounding/false-premise refusal, canonical-first vocabulary, variant forms for short facts, format obedience, plain-form-first grammar), a 24-record curated Tunisian knowledge base with thresholded embed-free retrieval (top-2, silent when irrelevant), language/script routing suffixes incl. Arabic orthography care, generation budget 1024→2048 tokens, temperature 0.4. 16 new regression tests; API suite 48 passed.
- Evaluation v2 (benchmark/evaluate_v2.py): normalised exact-match, strict rubric LLM judge + hallucination flags, per-category/per-script breakdowns, human-review worklists. evaluate.py keyword scorer untouched.
- Results (all on Gemini free tier, $0): original benchmark keyword 85.4% → 89.6% (43/48; target 46/48 NOT met on the legacy instrument — remaining 5 fails all verified semantically correct); original v2 judge 50/50; sealed held-out set (frozen by hash before optimisation) judge 96.0% (48/50), human-reviewed 98.0% (49/50), hallucination traps 4/4 refused, 0 hallucination flags. Derja: judge 8/8 (no semantic regression); keyword 6/7 on one run (single-item terse-answer artifact, disclosed in the mission report).
- Benchmark expanded 50 → 150 questions (keyword run on the 100 new, never-optimised questions: 85.0% — keyword instrument only, not v2-judged).
- Full report: benchmark/mission3/MISSION3_REPORT.md.

## Update — 2026-12-06, Mission 4: Independent Validation, Knowledge Expansion & Production Readiness

Full report: `MISSION_4_REPORT.md` (repo root). Branch `mission4`.

- **Phase 0:** Mission 3 fully re-verified from artifacts (all scores reproduced, held-out hash intact, 48 tests re-run green). New finding AUD-028: 3 duplicate pairs in the legacy 150.
- **Benchmark 150 → 500:** 350 new questions, all independently second-pass reviewed (no expected answer factually wrong; ~86 scoring-layer fixes; math re-computed 25/25; code executed). New sealed 60-question set frozen by sha256 before optimisation and evaluated exactly once: keyword 96.2%, judge 96.7% (context-corrected), 1 genuine hallucination flag.
- **Expansion-350 results:** keyword 85.0% (255/300 auto), exact-match 42.2%, Gemini-judge sample 95.9% (n=170), human-adjusted 94.5% (n=217). Original-150 scores stand as reproduced in Phase 0 (keyword 86.5%).
- **Corpus 24 → 625 retrievable records** (340 verified factual + 261 authored-example + 24 legacy; 17 needs-review held out). Retrieval threshold 2.0→5.0 on a labelled set: P@2 0.14→0.64, R@2 0.94, false-injection back to 0.25. Shortfall vs 1,000 documented with evidence in the mission report.
- **Independent evaluation:** cross-family judge (FreeModel, identity unverified) agreed with the Gemini judge 96.1% (n=206) before a provider token ceiling stopped it at 332/350 (90.4% pass); Pollinations judge blocked by shared-IP quota — documented, script ready. Human (team) review upheld the judge on 94–100% of reviewed items; **no native-speaker panel exists — stated plainly**. Headline finding (AUD-030, HIGH): the model invents meanings for unfamiliar Derja expressions instead of expressing uncertainty — confirmed by adversarial suite (fake-Derja 3/4 flagged), judge flags, and human review.
- **Adversarial suite:** 43 cases live-run — injection leak-free 8/8, correct refusal 84.6% (22/26), hallucination-flagged 7.0%, contradiction instruction-following 1/4, consistency 5/5.
- **Performance:** demo p50 413 ms; Gemini via API p50 1,552 ms (n=10); streaming 30/30 complete; rate limiter verified (429 at #21, Retry-After 58); context window = most recent 20 verified, not turn-aligned (AUD-031).
- **Deployment prep (no deployment):** docs/deployment.md (free-tier architecture, env inventory, AUD-007 Option-A auth plan, SQLite persistence design, pre-launch gate) + DRAFT legal docs. New findings AUD-029 (Dockerfile omits corpus), AUD-030, AUD-031.
- **Tests:** API 52 passed; benchmark + adversarial offline 15 passed, 4 xfailed. **API expenditure: $0.** Production verdict unchanged: NOT READY (auth AUD-007 still open).
