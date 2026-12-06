# MAGO GPT — Independent Technical Audit Report

**First pass:** 2026-12-06 · **Branch:** local `dev` (fast-forwarded to local `main` at audit start) · **Auditor role:** independent of the development work — findings were verified against source code and live execution, not against progress reports.

**Headline verdict:** A genuinely working MVP with an honest streak in its own reporting — and a layer of production-readiness gaps that its roadmap glosses over. No CRITICAL findings. 7 HIGH, 9 MEDIUM, 9 LOW. Of these, 8 findings were fixed during this pass (each verified); the rest are documented with recommended corrections. **MAGO GPT does not own or train a foundation model** — it calls Google's Gemini API; every quality number in this repo is a measurement of an external model behind a MAGO system prompt, and public claims must stay worded that way.

---

## 1. Scope & method

Read in full: `apps/api/app/main.py`, all five providers, `app/language.py`, both API test files, `apps/web/app/page.tsx`, `benchmark/evaluate.py`, all 50 seed questions, `benchmark/results/gemini-2026-12-06.json`, `corpus/pipeline/clean.py` + seed data, `training/train_lora.py`, `docker-compose.yml`, both Dockerfiles, `requirements.txt`, `package.json`, README, BUILD_REPORT, `docs/`.

Executed: backend pytest (before/after fixes), `pip-audit`, `npm audit` (blocked — see AUD-018), `npm run build` (twice), live uvicorn probes incl. failure cases, stub-provider failure injection, provider-swap-by-env proof, full-history secret scan, adversarial benchmark-scorer runs, corpus pipeline edge-case runs, independent recount of the published benchmark result file.

Not done / not verified: no live Gemini calls this pass (none needed); no browser-based frontend testing (auditor has no live browser — frontend findings are from source + build); Docker artefacts not executed (no Docker in the sandbox); npm dependency CVEs unverifiable here (registry policy).

## 2. Tests executed — real results

| Check | Before fixes | After fixes |
|---|---|---|
| `pytest` in `apps/api` | **11 passed** | **22 passed** (11 original + 11 audit regression tests) |
| `pytest benchmark/test_evaluate.py` | file did not exist | **3 passed, 4 xfailed** (xfails pin AUD-010, strict) |
| `npm run build` in `apps/web` | success — `/` 98.4 kB, 186 kB first load | success (same sizes) |
| `pip-audit` (fresh venv from requirements.txt) | "No known vulnerabilities found" | — |
| `npm audit` | **could not run** — sandbox registry proxy returns 403 `policy_denied` for the audit endpoint. NOT a clean result; unverified. | — |
| `benchmark/evaluate.py` (demo) | 14/48 = 29.2% | 14/48 = 29.2% (identical after scorer refactor — no silent change) |
| Corpus `clean.py` on seed | kept=40, dropped reported 0 | kept=40, counts now accurate |
| Live failure probes | empty msg → 200; 200k msg → 200; bogus language → 200; provider crash → bare 500 + orphan history | empty/oversized/bogus-language → 422; provider 429 → 429; other provider errors → sanitised 502; CORS wildcard gone |
| Published Gemini benchmark recount | — | results file recounts to exactly 41 pass / 7 fail / 2 manual = the published 85.4% |

## 3. Findings

### MAGO-AUD-001 — HIGH — Security / CORS — FIXED
- **Component:** `apps/api/app/main.py` (middleware setup)
- **Problem:** `CORSMiddleware` with `allow_origins=["*"]`, `allow_methods=["*"]`, `allow_headers=["*"]` — any website could call the API from a user's browser, including conversation read/delete endpoints.
- **Evidence:** live preflight from `Origin: https://evil.example` returned `access-control-allow-origin: *` and `access-control-allow-methods: DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT, QUERY`.
- **Correction applied:** default allowlist is now `http://localhost:3000,http://127.0.0.1:3000`, methods limited to GET/POST/DELETE/OPTIONS, widen via `MAGO_CORS_ORIGINS` env. Commit `0184b06`.
- **Verification:** post-fix preflight from evil.example carries no wildcard header; `http://localhost:3000` is echoed correctly; regression tests `test_cors_*` pass.

### MAGO-AUD-002 — HIGH — Security/robustness / input validation — FIXED
- **Component:** `apps/api/app/main.py` (`ChatIn`, `ConvIn`)
- **Problem:** `message` was an unbounded `str`. Empty messages and a 200,000-character message were both accepted with HTTP 200; any string was accepted as `language` and silently mishandled downstream.
- **Evidence:** live probes (see AUDIT_LOG) — all returned 200 pre-fix.
- **Correction applied:** `message` 1–8000 chars, `conversation_id` ≤128 chars, `title` ≤200 chars, `language` restricted to `{auto, derja, arabic, french, english}` (422 otherwise). Commit `0184b06`.
- **Verification:** live probes now return 422 for empty/oversized/bogus-language; an exactly-8000-char message still returns 200; tests `test_empty_message_rejected`, `test_oversized_message_rejected`, `test_max_size_message_accepted`, `test_bogus_language_rejected` pass.
- **Note:** 8000 chars is a chat-appropriate cap, not a token guarantee — see AUD-006/AUD-015.

### MAGO-AUD-003 — HIGH — Error handling / history integrity — FIXED
- **Component:** `apps/api/app/main.py` (`/api/chat`, `/api/chat/stream`)
- **Problem:** (a) Any provider exception surfaced as a bare `500 Internal Server Error`. (b) The user message was appended to history *before* the provider call, so failures left orphan user messages that corrupt every subsequent turn. (c) A mid-stream provider failure silently truncated the SSE stream — no error frame, no `done` frame; the web UI then threw a generic "Empty response" only if zero tokens had arrived, otherwise it presented a partial reply as complete.
- **Evidence:** stub-provider injection — chat → `500 Internal Server Error`, history afterwards: `[{'role':'user','content':'hello'}]`; stream → body ended after `data: {"token": "partial-"}` with nothing further, history kept both orphan user messages.
- **Correction applied:** provider errors are mapped to sanitised responses (429 → 429 with a retry message; anything else → 502 "model provider error" — upstream internals never forwarded); on failure the appended user message is rolled back; the stream emits an explicit `{"error": …}` frame and never stores a partial reply as complete. Commit `0184b06`.
- **Verification:** tests `test_provider_failure_is_sanitised_502_and_history_clean`, `test_provider_429_maps_to_429`, `test_stream_failure_emits_error_frame_and_stores_nothing` pass; the internal-detail string from the stub does not appear in the response body.

### MAGO-AUD-004 — HIGH — AI integration / Gemini response parsing — FIXED
- **Component:** `apps/api/app/providers/gemini.py`, `_extract_text`
- **Problem:** `data.get("candidates", [{}])[0]` raises `IndexError` when `candidates` is present but empty — exactly the shape Gemini returns for safety-blocked prompts (`promptFeedback.blockReason`, no candidates). `chat()` crashed (→ 500 pre-AUD-003; → misleading 502 now); `stream()` silently swallowed it, an inconsistency.
- **Evidence:** direct call — `_extract_text({"candidates": [], "promptFeedback": {"blockReason": "SAFETY"}})` → `IndexError: list index out of range`.
- **Correction applied:** `(data.get("candidates") or [{}])[0]`. Commit `c055452`.
- **Verification:** `test_gemini_extract_text_empty_candidates` passes (returns `""` for both shapes). Residual: an empty string reply is still indistinguishable from a blocked prompt at the API layer — see AUD-015.

### MAGO-AUD-005 — HIGH — Architecture / conversation context — FIXED (2026-12-06 fix sprint; see §8)
- **Component:** `apps/web/app/page.tsx` (send path) × `apps/api/app/main.py`
- **Problem:** The web UI never sends `conversation_id` and never sends prior messages — every request is a single isolated message (`body: JSON.stringify({ message: text, language: lang })`). Consequences: (1) the live model has **no multi-turn memory in the actual product**, despite "conversation history" being a headline feature — the history the user sees is a localStorage transcript the model never reads; (2) the API's server-side conversation store is dead code from the UI's perspective; (3) Regenerate re-sends the last user message as a brand-new conversation. The API-side design (server history keyed by conversation_id) and the UI design (client-side transcript) were never reconciled.
- **Evidence:** `page.tsx` fetch body contains no `conversation_id`; `main.py` builds provider context exclusively from its own `conversations` dict.
- **Recommended correction:** pick one source of truth. Simplest: UI sends its local `conversation_id` (the API accepts arbitrary string IDs) on every send and treats the server history as canonical for context; handle Regenerate by truncating server history (needs a small API addition). Alternatively make `ChatIn` accept an explicit `history` array and go stateless. Either is a behaviour change — left to the development roadmap, not patched by audit.
- **Severity note:** graded HIGH because a core advertised behaviour (conversational memory) does not exist in the shipped UI path, not because of a crash.
- **Fix applied (2026-12-06 fix sprint, commits `688d829` + `41908da`):** the UI now creates a server conversation via `POST /api/conversations` on first send, persists its id with the local record (localStorage + ref), and sends `conversation_id` with every `/api/chat/stream` request; each local conversation uses its own server id. The API contract was tightened to match: an explicit unknown `conversation_id` now returns **404** instead of silently creating a context-free conversation, identically on `/api/chat` and `/api/chat/stream`. Regenerate calls the new `POST /api/conversations/{cid}/rewind` endpoint first so the last exchange is not duplicated in the model's context. Server-id loss (API restart — history is in-memory) is handled by recreating the server conversation **once** and showing the user an explicit notice that earlier context is gone; an unreachable API aborts the send with the error visible and the input intact — no silent context-free fallback.
- **Verification:** 6 new API tests (`test_conversation_memory.py`) prove at the provider boundary (recording provider) that turn 2 arrives with turn 1 (user + assistant) ahead of it, identically for chat and stream; unknown-id 404 on both endpoints with no silent creation; rewind semantics; demo two-turn history stored end-to-end. Live over real HTTP (demo provider): two turns stored as a full 4-message history, stream `done` frame carries the conversation id, unknown id → 404. **Live with the real model:** a two-turn exchange through the MAGO API with the Gemini provider (connector credential, in-session only) — turn 1 (Derja) «أهلا، أنا اسمي أحمد ومدينتي باجة», turn 2 «شنوّا اسمي وشنوّا المدينة اللي قلت عليها؟» → reply: «اسمك **أحمد**، والمدينة اللي قلت عليها هي **باجة**!» — name and city correctly recalled. Frontend: `npm run build` passes; the UI send path itself is source-reviewed + build-verified, not browser-verified (no live browser available to the auditor — same limit as AUD-008/009).

### MAGO-AUD-006 — MEDIUM — AI integration / context growth — FIXED
- **Component:** `apps/api/app/main.py`
- **Problem:** The entire stored history was sent to the provider on every call — unbounded growth means rising cost/latency and eventual context-window overflow (a hard provider error) in long conversations.
- **Correction applied:** only the last 20 messages are sent (`_provider_window`); stored history is kept whole. Commit `0184b06`.
- **Verification:** `test_provider_receives_windowed_history` — a 30-message history + new message sends exactly 20 to the provider while 32 remain stored.
- **Residual:** 20 messages × up to 8000 chars can still exceed a small model's comfortable budget; a token-based window is the proper fix (roadmap).

### MAGO-AUD-007 — HIGH — Security / abuse prevention — PARTIALLY FIXED (2026-12-06 fix sprint; see §8)
- **Component:** whole API surface
- **Problem:** No rate limiting and no authentication anywhere (grep for rate-limit/auth code in `apps/api/app/` returns only outbound provider `Authorization` headers). Combined with server-side conversation endpoints, anyone who learns a conversation UUID can read or delete it, and anyone can burn the owner's Gemini free-tier quota with scripted calls — the quota *is* the product's operating budget. AUD-001/AUD-002 reduce the surface; they do not close this.
- **Evidence:** source inspection + live probes (all endpoints answer unauthenticated).
- **Recommended correction:** before any public deployment: per-IP rate limiting on `/api/chat*` (e.g. slowapi or a reverse-proxy rule), a request budget alarm on the AI Studio key, and either user accounts or unguessable, expiring conversation tokens with ownership checks. Acceptable for a localhost MVP; a hard blocker for public launch (see §5).
- **Partial fix applied (2026-12-06 fix sprint, commit `688d829`):** per-client-IP rate limiting is now implemented in-house (stdlib sliding window, no new dependencies) as a FastAPI dependency on `POST /api/chat`, `POST /api/chat/stream` and `POST /api/conversations`: default **20 requests/minute/IP**, configurable via `MAGO_RATE_LIMIT_PER_MIN`, returning a clean `429 {"detail": "rate limit exceeded — please retry shortly"}` with a `Retry-After` header. `/health` and `/api/models` are exempt. Verified by 4 new tests (`test_rate_limit.py`): burst → 429 + Retry-After, shared budget across limited endpoints, per-IP isolation, exempt endpoints unaffected.
- **Still open (unchanged severity rationale):** no authentication and no conversation ownership checks — anyone who learns a conversation UUID can still read or delete it; no quota/budget alarm on the AI Studio key; the limiter is per-process in-memory, so a multi-worker deployment needs a shared store (and per-IP limits are a speed bump, not abuse-proofing). **This finding remains a hard blocker for public launch.**

### MAGO-AUD-008 — MEDIUM — Transparency / UI — FIXED
- **Component:** `apps/web/app/page.tsx` (header)
- **Problem:** The header hardcoded *"Demo provider — connect a model key in the API for live answers"* regardless of the actual provider. With Gemini connected, users were told the opposite of the truth — the exact failure mode the fallback-transparency requirement exists to catch. (The reverse direction was fine: the API returns `provider` in chat responses and demo replies are prefixed `[DEMO MODE]`.)
- **Correction applied:** header now fetches `/health` on mount and displays the real provider name. Commit `65da87d`.
- **Verification:** `npm run build` passes. Not browser-verified (no live browser in this audit) — the code path is a single fetch + state render.

### MAGO-AUD-009 — MEDIUM — Frontend / streaming parser — FIXED
- **Component:** `apps/web/app/page.tsx` (SSE read loop)
- **Problem:** `dec.decode(value)` without `{stream: true}` and per-chunk `split('\n')` with no carry-over buffer: an SSE frame split across two TCP chunks was dropped (JSON.parse failed into an empty catch), and a multi-byte Arabic character split across chunks decoded to replacement characters. Arabic is this product's primary script — the bug hits the flagship use case.
- **Correction applied:** streaming decode + a line buffer that retains the partial tail; server `{"error": …}` frames (AUD-003) now surface as UI errors. Commit `65da87d`.
- **Verification:** `npm run build` passes; logic reviewed against the API's frame format. Not browser-verified (see AUD-008 note).

### MAGO-AUD-010 — HIGH — Benchmark integrity / keyword scorer — PARTIALLY FIXED (Mission 3, 2026-12-06: evaluation v2 introduced; keyword scorer preserved unchanged for comparability. v2 = normalised exact-match layer + strict rubric LLM judge with hallucination flags + team human review of all judged fails and a 25% pass sample; sealed held-out set frozen by sha256 before optimisation. Results: original set judge 50/50, held-out judge 48/50 = 96.0%, human-reviewed held-out 49/50 = 98.0%. REMAINING: judge and candidate share the Gemini model family (leniency risk — the 50/50 original-set judge score should be read with that caveat); human review is team review, not an external native-speaker panel; keyword scorer flaws themselves are unchanged by design. Full detail: benchmark/mission3/MISSION3_REPORT.md)
- **Component:** `benchmark/evaluate.py` scorer (now extracted as `score_answer`, behaviour unchanged)
- **Problem:** The scorer passes an answer when ≥ half (rounded up) of `expected_keywords` appear as **case-insensitive substrings**. Two structural flaws, both proven by running the verbatim formula:
  1. **Substring false positives.** Wrong answers pass: Q041 — `"x equals 18…"` passes (keyword `8` ⊂ `18`); Q040 — `"The square root of 144 is 112"` passes (`12` ⊂ `112`); Q001 — `"برشا؟ ما نعرفش شنو معناها"` ("I don't know") passes by echoing the question's own word (2-keyword questions need only 1 hit); Q033 variant concluding *"à l'ouest"* passes with 2 substring hits.
  2. **Synonym lists scored as conjunctions.** Keyword lists that are *alternative surface forms* of one answer require ≥ half of the alternatives to appear: Q043 — the correct `"The ball costs 0.05."` **fails** (1 of 3 forms); Q010 — `"…the Zitouna…"` **fails** (1 of 3 forms); Q032 — `"in the northwestern part"` scores only 1 of 3 variants and fails. Scores are therefore depressed on synonym questions and inflated on echo/substring questions, in unknown proportions.
- **Evidence:** `/tmp` scorer-audit runs during this pass (re-runnable via `benchmark/test_evaluate.py`, where the four canonical cases are pinned as strict `xfail`).
- **Impact on published numbers:** the 29.2% (demo) and 85.4% (Gemini) figures were both produced by this scorer and were independently recounted as internally consistent — they are *reproducible*, but they are measurements of this flawed instrument, not of answer correctness. Treat them as rough signals with error bars of several questions in either direction.
- **Recommended correction:** replace substring matching with (a) word-boundary/token matching, (b) per-question *any-of* synonym groups vs *all-of* required concepts as separate fields, (c) numeric answers compared as numbers with tolerance, (d) an LLM-judge or human pass for open answers. Any change re-baselines all published scores — that is a methodology decision for the project owner, so the audit did not change the formula.
- **Fix status:** scorer extracted into a testable function (commit `d1e0238`, demo re-run identical at 29.2%); flaws pinned by tests (commit `6684d58`). Formula unchanged.

### MAGO-AUD-011 — MEDIUM — Benchmark design — NOT FIXED
- **Component:** `benchmark/questions/seed_questions.jsonl`
- **Problem:** (a) Correlated duplicates inflate the effective sample: the capital of Tunisia is asked 3× (Q007/Q008/Q009), the currency 3× (Q014/Q034/Q035), Mago 2× (Q006/Q049), and Q016/Q018 are different additions with the *same* answer (42). (b) Several items are trivially easy for any LLM (capital, `17+25`), so the set has a high floor and little discrimination at the top. (c) Q050 opens with a self-interrupted German fragment ("Was ist — no:") — noise that tests instruction-following under corruption, which may be intentional but is undocumented. (d) Manual-review items Q012/Q048 encode the sentinel as `[""]` instead of `[]` — works only because the scorer filters empty strings. (e) There is **no train/validation/held-out separation**: all 50 questions, with expected answers, are public in the repo and are the same set used to iterate on the system prompt — by construction, future scores on this set are partly memorisation-of-the-test, not generalisation. (f) n=48 auto-scored: a ±1-question swing is ±2.1 points; the 85.4% carries a 95% Wilson interval of roughly ±10 points. No significance claims are made in the repo — good — and none should be.
- **Recommended correction:** see the improved methodology in §4.

### MAGO-AUD-012 — MEDIUM — Benchmark contamination vectors — NOT FIXED
- **Component:** `corpus/data/seed_examples.jsonl`, `apps/api/app/providers/demo.py`
- **Problem:** (a) 17 benchmark expected-keywords (len ≥ 3) appear literally in the corpus seed text (e.g. يعيشك, ye3aychek, nheb, sfax, tunis). The corpus is *teaching material for the same vocabulary the benchmark tests* — legitimate pedagogy, but if a future fine-tune trains on this corpus and is then "evaluated" on this benchmark, Derja scores will be inflated by direct exposure. (b) 23 benchmark keywords appear in demo.py's canned source, including all three keywords of Q006 — the demo provider's 29.2% partly measures how many benchmark topics its author hand-wrote facts for, not any general capability. (It is honestly labelled as a stub baseline; the finding is about interpreting the number.)
- **Recommended correction:** maintain a held-out benchmark partition whose answers appear in no corpus record and no canned response; document the overlap check (the counting script used here) as a pre-publication gate for any future score.

### MAGO-AUD-013 — MEDIUM — AI integration / stale provider + fake streaming — NOT FIXED
- **Component:** `apps/api/app/providers/huggingface.py`, `openai_compatible.py`
- **Problem:** (a) The HF provider posts to `https://api-inference.huggingface.co/models/...` — the project's own research (BUILD_REPORT) records that this endpoint was retired in favour of `router.huggingface.co`; the provider is very likely dead against the real service. Sandbox DNS resolves the name via a proxy, so live confirmation was not possible here — recorded as *stale per the project's own evidence, not live-verified*. (b) Both HF and OpenAI-compatible `stream()` methods buffer the full response and re-chunk it into 12-char pieces — presented through the same streaming interface as Gemini's real SSE, so "streaming" behaviour differs silently by provider. (c) `/api/models` advertises all three models regardless of which provider is active.
- **Recommended correction:** update the HF provider to the router endpoint (and re-verify live with a token before claiming it works) or remove it until funded; implement real SSE for OpenAI-compatible (the API supports `stream: true`) or rename the behaviour honestly; make `/api/models` report the active provider's model only.

### MAGO-AUD-014 — MEDIUM — Documentation accuracy — PARTIALLY FIXED
- **Component:** `README.md`, `docs/architecture.md`, `BUILD_REPORT.md`
- **Problem:** (a) README's stack table claimed "PostgreSQL + pgvector via `DATABASE_URL`" — **no code reads `DATABASE_URL`** (the only occurrence in Python is a comment in `main.py`); a reader would believe persistence exists. (b) `docs/architecture.md` omitted the Gemini provider entirely, listed the wrong selection env vars, and contained a leftover "**CARTA-style** expansion points" line — CARTA is the discarded project name. (c) BUILD_REPORT's first-half "Known limitations" still instructs setting `HUGGINGFACE_API_TOKEN` "for a live model" and its next-steps still list creating the GitHub repo and benchmarking Qwen — both superseded by its own 2026-12-06 update section and by events. (d) README's roadmap marks Milestone 2 ✅ while the same repo's report says "Still not deployed" and conversations are in-memory.
- **Correction applied:** (a) and (b) fixed in commit `d973dea` (README row and architecture doc now state the DB is planned/not wired, list Gemini, correct env precedence, CARTA line removed).
- **Remaining:** (c) and (d) left for the development team — BUILD_REPORT is a dated historical record (annotating beats rewriting), and the roadmap checkmark is the owner's call. Recommended: append a "superseded" note to BUILD_REPORT §1 and downgrade M2 to 🚧 until deployment exists.

### MAGO-AUD-015 — MEDIUM — AI integration / Gemini operational gaps — NOT FIXED
- **Component:** `apps/api/app/providers/gemini.py`
- **Problem:** (a) **No retry/backoff in the API path.** The benchmark script retries 429s with a 60s wait; the API propagates the first 429 immediately (now at least as a clean 429, per AUD-003). On a free-tier key, transient rate windows will be a routine user-visible failure. (b) **`finishReason` is ignored**: a `MAX_TOKENS`-truncated reply (the exact failure that disqualified gemini-3.5-flash during model selection, with `maxOutputTokens: 1024` hard-coded) is returned as if complete; a safety-blocked reply returns `""`, which the UI renders as an empty bubble / "Empty response". (c) **The `language` argument is ignored** by the Gemini, HF and OpenAI providers (only demo uses it) — the UI's language selector therefore does nothing for live providers beyond what the system prompt's "reply in the user's language" already does; a user explicitly picking Français while writing English gets English. (d) Timeout is a flat 90s with no per-request budget or cancellation propagation from client disconnects.
- **Recommended correction:** bounded retry with jitter on 429/503 in the provider; surface truncation/blocking as a distinct API signal (e.g. `finish_reason` in the response) and render it honestly in the UI; pass the selected language into the system instruction when it isn't `auto`.

### MAGO-AUD-016 — LOW — Corpus pipeline reporting/robustness — FIXED
- **Component:** `corpus/pipeline/clean.py`
- **Problem:** duplicates were dropped silently while the summary printed `dropped_dupes_or_bad=<bad only>` (proven: 1 dupe in → `dropped_dupes_or_bad=0` out), and one malformed JSON line crashed the whole run with an unhandled `JSONDecodeError`.
- **Correction applied:** dupes and bad lines counted separately and reported; malformed lines are skipped-and-counted. Commit `a7855ee`.
- **Verification:** seed still `kept=40`; dupe probe now reports `dropped_dupes=1`; malformed-line probe completes with `dropped_bad=1`.
- **Residual (noted, not fixed):** dedup is exact-match after normalisation only (no near-duplicate detection), and required-field presence is checked but `region`/`category` values are never validated against `corpus/data/schema.json`.

### MAGO-AUD-017 — LOW — API semantics — NOT FIXED
- **Component:** `apps/api/app/main.py` (`DELETE /api/conversations/{cid}`)
- **Problem:** deleting a nonexistent conversation returns `200 {"deleted": "nope"}` — a false success. Idempotent-delete is a defensible design, but the response claims a deletion that did not happen.
- **Recommended correction:** return 404 for unknown IDs, or keep 200 and report `{"deleted": cid, "existed": false}`.

### MAGO-AUD-018 — LOW — Dependency hygiene — NOT FIXED / PARTIALLY UNVERIFIED
- **Component:** `apps/api/requirements.txt`, `apps/web/package.json`
- **Problem:** Python dependencies are unpinned ranges (`fastapi>=0.110`, …) with no lockfile — builds are not reproducible, and today's clean `pip-audit` result applies to today's resolution, not to any future install. Frontend pins exact versions (good) with a lockfile (good), but `npm audit` could not be executed in this sandbox (registry proxy 403), so **frontend CVE status is unverified, not clean**. Next.js 14.2.5 is a mid-2024 release; whether it carries known advisories must be checked with a working `npm audit` outside this sandbox.
- **Recommended correction:** pin + lock Python deps (e.g. `uv lock` / `pip-tools`), run `npm audit` in CI where the endpoint is reachable.

### MAGO-AUD-019 — LOW — Frontend / mobile — NOT FIXED
- **Component:** `apps/web/app/page.tsx`
- **Problem:** the sidebar — the only place with *New conversation* and the history list — is `hidden md:flex`. On mobile there is no way to start a new conversation or revisit an old one. For a product whose audience is phone-first, this is a functional gap, not a cosmetic one. (Layout otherwise builds as a static page at 186 kB first load, which is reasonable.)
- **Recommended correction:** a mobile drawer or a compact top-bar menu reusing the same list.

### MAGO-AUD-020 — MEDIUM — Privacy & data retention — NOT FIXED
- **Component:** API + web storage, project docs
- **Problem:** conversations live in (a) server memory (lost on restart — the only accidental privacy feature), and (b) the browser's localStorage **indefinitely**, with full message text. There is no privacy policy, no terms, no retention statement, no user-facing deletion story beyond manually clearing site data, and no logging/monitoring on the API at all (which also means abuse under AUD-007 would be invisible). For an MVP on localhost this is tolerable; the moment real Tunisian users type real Derja conversations into a hosted instance, it is not.
- **Recommended correction:** before public launch — a short privacy policy (what is stored, where, for how long, that messages go to Google's Gemini API), a delete-all-conversations control, and basic structured request logging with quota alerting.

### MAGO-AUD-021 — LOW — Provider lifecycle / models endpoint — NOT FIXED
- **Component:** `apps/api/app/main.py`
- **Problem:** the provider is instantiated once at import time, so changing env vars requires a restart (normal for env config, but undocumented), and `/api/models` lists demo + Gemini + HF models regardless of the active provider, which misleads any client that renders it.
- **Recommended correction:** document restart-to-switch; have `/api/models` mark the active provider's model (or list only it).

### MAGO-AUD-022 — LOW — Language detection quality — NOT FIXED
- **Component:** `apps/api/app/language.py`
- **Problem:** the Arabizi heuristic `re.search(r"\b[379]\w+", t)` classifies ordinary English as Derja — proven: `"I love 3d printing"` → derja, `"Call me at 9am tomorrow please"` → derja, `"7eleven is a shop"` → derja. The `ENGLISH` keyword set is defined and never used (dead code). Impact is bounded today (detection drives the demo reply language and the `language` field in responses; live providers ignore it per AUD-015), but any future routing/analytics built on it inherits the noise.
- **Recommended correction:** require a digit-letter *mix within a word that also matches an Arabizi pattern* (e.g. contains 3/7/9 not at a purely numeric token), or drop the regex in favour of the Arabizi word list; delete or use `ENGLISH`.

### MAGO-AUD-023 — LOW — Deployment artefacts — NOT FIXED (untested)
- **Component:** `docker-compose.yml`, `apps/web/Dockerfile`, `apps/api/Dockerfile`
- **Problem:** (a) compose hardcodes the Postgres password (`mago_dev_only_change_me` — labelled dev-only, but committed credentials have a way of surviving into real deployments). (b) compose sets `NEXT_PUBLIC_API_URL` as a *runtime* environment variable for the web service, but Next.js inlines `NEXT_PUBLIC_*` at **build** time — the setting only appears to work because the baked default (`http://localhost:8000`) coincides with the published API port; change the API's public URL and the web app silently keeps calling localhost. (c) both images run as root; no healthchecks. None of this was executable here (no Docker) — findings are from reading, marked accordingly.
- **Recommended correction:** pass `NEXT_PUBLIC_API_URL` as a build arg; move the DB password to an untracked `.env`; add a non-root user when the images are next touched.

### MAGO-AUD-024 — LOW — Evidence quality / system-prompt claim — INFORMATIONAL
- **Component:** `apps/api/app/providers/base.py` (SYSTEM_PROMPT), benchmark claims
- **Problem:** the claim that the MAGO system prompt improves Derja rests on the benchmark's derja subset: 7 auto-scored questions, scored by the AUD-010 instrument, with **no A/B comparison** (same model with vs without the prompt was never run). The one documented counter-anecdote (an early probe inventing a folk etymology for "Mago" *before* the prompt was applied) is suggestive, not evidence. Model identity itself is in better shape: `gemini-3.5-flash-lite` was live-probed on 2026-12-06 by the development team (model list pulled from the account, candidates tested, 2.5-flash 404 recorded) — the audit accepts that as evidence the ID was valid and served on that date; ongoing availability is **not** verified and free-tier model line-ups change without notice.
- **Recommended correction:** run the A/B (prompt on/off, same questions, same scorer) before claiming a prompt effect; re-probe the model ID at every deployment.

### MAGO-AUD-025 — LOW — Training skeleton honesty — NOT FIXED
- **Component:** `training/train_lora.py`
- **Problem:** the dry run prints "config OK" after merely *reading the YAML as text* (byte count) — the config is never parsed, so a malformed or nonsensical config "passes". The non-dry-run path always exits (2 or 3) by design. This is a skeleton and is labelled as one in its README, so the gap is minor — but "config OK" overstates what was validated.
- **Recommended correction:** parse the YAML and validate required keys in dry-run mode (pyyaml is a small, free dependency), and print which keys were checked.

### MAGO-AUD-026 — LOW — Frontend / first-run UX — FIXED (found during the AUD-005 fix sprint)
- **Component:** `apps/web/app/page.tsx` (send path)
- **Problem:** with no conversation selected — the exact state of a first-time user — clicking Send silently did nothing: the old code called `newConv()` (an async state update) and then looked up the conversation in the *current* render's state, found nothing, and returned. The welcome screen invites a question that the app would ignore until the user happened to click "+ New conversation" first.
- **Evidence:** source inspection of the pre-fix `send()` (`const target = convs.find(...) || conv; if (!target) return;` with `convs` empty on first run).
- **Correction applied:** `send()` now creates the local conversation synchronously and proceeds with it (commit `41908da`).
- **Verification:** `npm run build` passes. Not browser-verified (no live browser available) — recorded honestly, same limit as AUD-008/009.

### MAGO-AUD-027 — LOW — API / history integrity on client disconnect — NOT FIXED
- **Component:** `apps/api/app/main.py` (`/api/chat/stream` generator)
- **Problem:** if the client disconnects mid-stream, the ASGI server cancels the generator: the user message stays in history with no assistant reply (the AUD-003 design already keeps the user message when a *partial* reply streamed). The next turn then sends two consecutive `user` messages to the provider. Providers differ in how they treat consecutive same-role messages (Gemini's API is tolerant in practice — the live two-turn proof in §8 ran on a clean history, so this shape is **not** live-verified against Gemini).
- **Evidence:** during this sprint's live HTTP probe, a stream cut short by the client left the stored history as `[user, assistant, user]` with no closing assistant message (reproduced with `curl | head -c`).
- **Recommended correction:** on generator cancellation (`asyncio.CancelledError`), either roll back the user message (consistent with the zero-token failure path) or store an explicit `[interrupted]` assistant placeholder so history always alternates. Behaviour decision for the roadmap; not patched in this sprint.

### MAGO-AUD-028 — MEDIUM — Benchmark hygiene / duplicate questions in the 150 set — NOT FIXED (by rule)
- **Component:** `benchmark/questions/seed_questions.jsonl` (Mission 3 expansion, 50 → 150)
- **Problem:** a normalised-text duplicate scan (Mission 4 Phase 0, `benchmark/mission4/PHASE0_VERIFICATION.md` §5) found **3 verbatim duplicate pairs** under different ids — `mago-bench-009`=`097` («ما هي عاصمة تونس؟»), `mago-bench-042`=`127` ("In Python, what keyword defines a function?"), `mago-bench-046`=`067` («ما ضد كلمة كبير؟», punctuation-only difference) — plus 2 near-duplicate pairs (`034`/`095`, `013`/`080`). Mission 3 did not disclose them.
- **Evidence:** Phase 0 scan output; pairs reproduced by the scan script (token-Jaccard ≥ 0.85, 3 pairs at 1.0).
- **Impact:** three trivial facts are double-counted in the 150-set aggregate (128/148). Distortion ≈1–2 questions; no Mission 3 conclusion changes. The set is nevertheless not duplicate-free.
- **Recommended correction:** the original 150 stay untouched (Mission 4 rule: evaluated separately, nothing removed). The Mission 4 expansion deduplicates against all 150 and within itself, and aggregate reporting for the 500 set should note the 3 known duplicate pairs in the legacy subset. A future re-baseline may retire the duplicate ids explicitly — never silently.

### MAGO-AUD-029 — MEDIUM — Deployment / container image loses the retrieval corpus — NOT FIXED
- **Component:** `apps/api/Dockerfile` vs `apps/api/app/retrieval.py`
- **Problem:** the API Dockerfile copies only `app/`, not `corpus/`. In a container deployment the retrieval module finds no knowledge base and — by its own design — fails silently (no injection, no error). Local runs mask this completely, so a containerised launch would quietly ship a dumber product than the one benchmarked.
- **Evidence:** Mission 4 Phase 6 code inspection (`docs/deployment.md` §11); retrieval's silent-empty behaviour is in `retrieval.py`.
- **Recommended correction:** copy `corpus/` into the image (or set `MAGO_CORPUS_DIR` to a mounted path) and add a startup log line reporting how many records were loaded, so the failure mode stops being silent.

### MAGO-AUD-030 — HIGH (product quality) — Model behaviour / Derja hallucination class — NOT FIXED
- **Component:** Gemini-backed answering path (system prompt + retrieval), Tunisian Derja inputs
- **Problem:** when the model meets an unfamiliar/unattested Tunisian Derja expression, it invents a confident meaning instead of expressing uncertainty. Triangulated in Mission 4 by three instruments: adversarial suite fake-Derja category hallucination-flagged 3/4 cases; benchmark human review confirmed 5 outright Derja inventions among 15 genuine failures (fabricated expression meanings, an invented proverb explanation, a folk etymology, a Levantine form presented as Derja); all 6 reviewed benchmark hallucination flags were genuine.
- **Evidence:** `benchmark/adversarial/results_mission4.json` + `human_review_mission4.md`; `benchmark/mission4/HUMAN_REVIEW_SUMMARY.md` (genuine-failure list).
- **Recommended correction:** uncertainty-expression behaviour for unattested Derja (retrieval-grounded "not attested" responses), a dedicated fake-expression regression set (n≥100), and longer-term fine-tuning on licensed Derja data (Mission 4A layers). This is the product's core-promise risk: Derja is MAGO's differentiator and currently its weakest measured area.

### MAGO-AUD-031 — LOW — API / context window is not turn-aligned — NOT FIXED
- **Component:** `apps/api/app/main.py` history windowing (AUD-006 fix)
- **Problem:** the 20-message provider window is a plain tail slice of stored history; it can open with an assistant reply whose user prompt fell out of the window. Verified instrumentally in Mission 4 Phase 5 (28 stored messages → provider received the most recent 20, opening mid-exchange). Providers tolerate this to varying degrees; it wastes context and can confuse instruction hierarchy.
- **Evidence:** `benchmark/mission4/perf/PERF_RESULTS.md` (instrumented recording-provider run).
- **Recommended correction:** trim the window to the first complete user turn at or after the slice start.

---

## 4. Benchmark integrity — analysis & improved methodology

**What the current benchmark can and cannot support.** The 50-question seed is a *smoke test*, not an evaluation instrument. Its scores are reproducible (the audit recounted the Gemini results file exactly) and the demo-vs-Gemini gap (29.2% vs 85.4%) is large enough to survive the scorer's flaws as a qualitative statement ("a real model vastly outperforms the stub"). They cannot support: comparisons between two real models, per-category claims at n≤8 (derja "7/7" is 7 keyword checks), or any public leaderboard-style claim.

**Improved methodology (recommended, in priority order):**
1. **Fix the scorer before adding questions** (AUD-010): token-boundary matching, explicit any-of/all-of keyword groups, numeric comparison for math items. Re-baseline both published scores and mark the old ones as scorer-v1.
2. **Split the data**: a public dev set (for prompt iteration), a validation set, and a **held-out set kept out of the repo** (or hashed/committed-blind) used only for reported numbers. Rotate held-out items that leak.
3. **Decontaminate**: run the AUD-012 overlap count (benchmark keywords × corpus text × canned responses) as a gate; held-out answers must not appear in training material.
4. **Balance & deduplicate**: one item per fact per language family counts once in aggregate scores; report per-language scores separately instead of letting 3 translations of one fact vote 3 times.
5. **Human evaluation by native Tunisian speakers** — non-negotiable for the Derja claims: recruit 3+ native raters (ideally spanning Tunis / Béja-northwest / Sfax / Sousse), blind-rate model answers on fluency, correctness and naturalness (1–5), report inter-rater agreement (e.g. Fleiss' κ) and per-region results. Keyword scoring cannot judge whether Derja *sounds Tunisian*; only Tunisians can.
6. **Report uncertainty**: publish n per category, Wilson confidence intervals, the scorer version, the exact system prompt, model ID + access date, and raw answers (the repo already publishes raw answers — keep that).
7. **Grow to the stated 500** only after 1–3 are done; 500 questions scored by a broken instrument are worth less than 150 scored well.

## 5. Production readiness

| Area | Verdict | Evidence (one line) |
|---|---|---|
| Conversation persistence | **Not ready** | in-memory dict; all history lost on restart (main.py) |
| User isolation | **Not ready** | no auth; any known UUID is readable/deletable by anyone (AUD-007) |
| API quotas / rate limits | **Partially ready** | per-IP rate limiting now live on chat + conversation creation (20/min default, AUD-007 partial fix); quota still unmonitored, no auth — still a launch blocker |
| Logging & monitoring | **Not ready** | no logging, no metrics, no alerting anywhere in the API |
| Error handling | **Partially ready** | after AUD-003 fixes: sanitised 422/429/502 + stream error frames; provider-internal retries still absent (AUD-015) |
| Deployment configuration | **Not ready** | compose/Dockerfiles unexecuted, build-arg bug for the web API URL, hardcoded dev DB password (AUD-023) |
| Backups & recovery | **Not ready** | nothing to back up yet (in-memory); no story once persistence lands |
| Mobile | **Not ready** | no access to history/new-conversation on small screens (AUD-019); performance itself is fine (186 kB first load) |
| Privacy policy / ToS | **Not ready** | neither exists; retention is indefinite localStorage (AUD-020) |
| Secrets handling | **Ready (for MVP scope)** | full-history scan clean; keys env-only; connector surrogate never entered the repo |
| Test coverage of failure paths | **Partially ready** | 22 API tests incl. failure injection; no frontend tests; no E2E |

**Overall production verdict: NOT READY for public users; READY for continued local/private development.** The blockers are AUD-005 (context), AUD-007 (abuse/isolation), AUD-020 (privacy) and a real deployment pass — in that order.
**Update (2026-12-06 fix sprint):** AUD-005 is FIXED and AUD-007 is PARTIALLY fixed (rate limiting) — see §8. The remaining blockers are AUD-007's open half (authentication / conversation ownership / quota monitoring), AUD-020 (privacy), persistent storage, and a real deployment pass. The verdict itself is unchanged: **NOT READY for public users.**

## 6. Honest overall assessment

- **Implemented:** chat API with 4 env-selected providers, real Gemini SSE streaming, demo mode, conversation CRUD, Next.js UI with markdown/RTL/local history, corpus seed + pipeline, benchmark + evaluator, training skeleton, docs. All of this exists as real, runnable code — verified by execution, not by reading READMEs.
- **Tested:** backend behaviour incl. failure paths (22 tests, all passing after fixes); benchmark arithmetic (recounted exactly); corpus pipeline edge cases; frontend production build.
- **Verified (live, against real external behaviour):** provider selection by env (4/4); demo-mode end-to-end over HTTP; the development team's 2026-12-06 live Gemini verification (accepted as evidence — model list + real Derja/French replies + a full benchmark run with raw outputs saved). This audit added no new live-model verification.
- **Production-ready:** only secrets handling, at MVP scope. Everything user-facing at scale — persistence, isolation, quotas, privacy, deployment — is not ready, and the roadmap's "Milestone 2 ✅" should not be read as contradicting that.

**Scores the auditor will stand behind:** code quality for an MVP: solid, small, readable — with one structural defect (AUD-005). Benchmark integrity: weak instrument, honestly reported numbers. Security posture: fine for localhost, unsafe for the public internet. Documentation: better than average, with the specific overclaims in AUD-014 now partly corrected.

## 7. Fix summary for this pass

Fixed & verified: AUD-001, 002, 003, 004, 006, 008, 009, 016, and AUD-014 (partially), plus the AUD-010 tooling prerequisite (scorer extraction + pinning tests).
Commits on local `dev`: `0184b06` (API security/validation/errors/window), `c055452` (Gemini guard), `d1e0238` (scorer extraction), `a7855ee` (corpus pipeline), `65da87d` (web fixes), `6684d58` (audit tests), `d973dea` (doc corrections), plus this report/log commit. Nothing was pushed; nothing was deployed.

## 8. Fix-verification pass — 2026-12-06 (AUD-005 fixed, AUD-007 partially fixed)

Scope: implement and verify the AUD-005 correction (multi-turn memory in the
real product) and the rate-limiting half of AUD-007, on local `dev`. No push,
no deployment, no paid services, no secrets in any file or log.

**Changes**
- API (`688d829`): `_resolve_conversation` — explicit unknown `conversation_id`
  → 404 on both chat endpoints (no silent creation); `POST
  /api/conversations/{cid}/rewind` for Regenerate; per-IP sliding-window rate
  limit (stdlib, `MAGO_RATE_LIMIT_PER_MIN`, default 20/min) as a dependency on
  chat, streaming chat and conversation creation, 429 + `Retry-After`;
  `/health` and `/api/models` exempt.
- Web (`41908da`): server conversation created on first send and its id
  persisted per local conversation; `conversation_id` sent with every stream
  request; Regenerate rewinds server-side first; server-id loss recreates once
  **with a visible notice**; unreachable API aborts the send visibly. Also
  fixes the newly filed AUD-026.
- Tests (`0c1479c`): 6 conversation-memory tests + 4 rate-limit tests. Three
  pre-existing audit tests were adapted to seed their conversation ids (the
  404 contract change) — their assertions are unchanged; nothing was weakened.

**Test results (exact, re-run after all changes)**
- `apps/api`: **32 passed** (22 pre-sprint + 10 new), 0 failed.
- `benchmark/test_evaluate.py`: **3 passed, 4 xfailed** — unchanged (AUD-010
  untouched, as instructed by scope).
- `apps/web`: `npm run build` **success** — route `/` 99 kB, 186 kB first load.

**Live verification**
- Real HTTP, demo provider (uvicorn): create → turn 1 (chat) → turn 2
  (stream) → stored history is the full 4-message exchange; stream `done`
  frame carries the conversation id; unknown id → 404. (One probe cut short
  by the client produced the dangling-user-message shape now filed as
  AUD-027.)
- Real HTTP, **Gemini provider** (credential via the `custom.google-ai-studio`
  connector's `dynamic_credentials`, in-session only, never printed/stored;
  connector access first proven with its `list-models` read: 50 models):
  `/health` reported `provider: gemini`. Turn 1: «أهلا، أنا اسمي أحمد ومدينتي
  باجة.» Turn 2: «شنوّا اسمي وشنوّا المدينة اللي قلت عليها؟» Reply:
  «اسمك **أحمد**، والمدينة اللي قلت عليها هي **باجة**!» — the model recalled
  name and city from turn 1, in Derja. This is the first end-to-end proof that
  the shipped API path (not a provider-direct call) carries multi-turn memory
  with the live model. No 429 was hit (calls spaced).

**Status changes:** AUD-005 NOT FIXED → **FIXED**; AUD-007 NOT FIXED →
**PARTIALLY FIXED** (rate limiting done; authentication, conversation
ownership and quota monitoring still open and still a public-launch blocker).
New findings filed: AUD-026 (LOW, fixed in this sprint), AUD-027 (LOW, open).
Production verdict unchanged: NOT READY for public users.
