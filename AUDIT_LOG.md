# MAGO GPT — Audit Log

Independent technical audit, run in parallel with development. Findings live in
`AUDIT_REPORT.md`; this log records what the audit actually did, in order.

## 2026-12-06 — First full audit pass (local `dev` branch)

- Checked out local `dev`; fast-forwarded it to local `main` (dev was 3 commits
  behind and lacked the Gemini provider entirely — auditing without it would
  have missed the core of the current system). No pushes, no deployment.
- Read all source: `apps/api` (main, all 5 providers, language detection, both
  test files), `apps/web/app/page.tsx`, `benchmark/evaluate.py` + all 50 seed
  questions, `corpus/pipeline/clean.py`, `training/train_lora.py`,
  docker-compose, Dockerfiles, README, BUILD_REPORT, docs.
- Secret scan over the entire git history (7 commits, `git log --all -p`):
  pattern greps for Google/OpenAI/HF/GitHub/AWS key shapes and `hsurr:`
  surrogates — 0 matches; 0 non-empty `*_API_KEY=`/`*_API_TOKEN=` assignments;
  the only `.env*` file ever committed is `.env.example` (empty values).
  No secret values were printed during the scan (counts and redacted shapes only).
- Ran backend tests: 11/11 pass (pre-fix baseline).
- Ran `pip-audit` in a fresh venv resolved from `requirements.txt`:
  "No known vulnerabilities found" (versions as resolved 2026-12-06; the
  project has no Python lockfile).
- `npm audit` could not be completed: the sandbox npm registry proxy rejects
  the audit endpoint (403 policy_denied). Recorded as NOT VERIFIED, not as clean.
- Ran frontend `npm run build`: success (route `/` 98.4 kB, 186 kB first load).
- Live API probes (uvicorn, demo provider): health, chat, stream, conversation
  CRUD, plus failure cases — empty message (200!), 200k-char message (200!),
  bogus `language` (silently accepted), missing field / bad JSON (422, correct),
  DELETE of nonexistent conversation (200 with false success), CORS preflight
  from `https://evil.example` (answered `access-control-allow-origin: *`).
- Provider-failure probes with a stub provider (TestClient): chat → bare
  500 "Internal Server Error"; history kept the orphan user message;
  mid-stream failure → truncated SSE with no error/done frame; partial reply
  behaviour characterised.
- Gemini unit probes: `_extract_text({"candidates": []})` → IndexError
  (safety-block response shape); `finishReason: MAX_TOKENS` silently ignored.
- Provider-swap proof: fresh processes with env only — none→demo,
  GEMINI_API_KEY→gemini, HUGGINGFACE_API_TOKEN→huggingface,
  OPENAI_API_KEY→openai_compatible (checked via `/health`). Abstraction holds.
- Benchmark integrity: re-ran the scorer formula (verbatim) on adversarial
  answers — 4 false positives and 2 false negatives proven (see AUD-010);
  recounted `benchmark/results/gemini-2026-12-06.json` independently:
  41 pass / 7 fail / 2 manual — matches the published 85.4% exactly.
  Contamination counts: 17 benchmark keywords appear in corpus seed text;
  23 appear in demo.py's canned source.
- Corpus pipeline probes: duplicate input dropped but reported as
  `dropped_dupes_or_bad=0`; one malformed JSON line crashed the run.
- Fixes landed on `dev` (each its own commit, each re-verified):
  CORS allowlist, input validation, sanitised provider errors + history
  integrity, provider history window, Gemini empty-candidates guard,
  benchmark scorer extraction (demo re-run: identical 29.2%), corpus pipeline
  counting/crash fixes, frontend provider label + SSE buffering, two doc
  corrections. New tests: 11 API audit tests + 7 benchmark scorer tests
  (3 pass, 4 strict-xfail documenting AUD-010). Post-fix totals: API 22/22 pass,
  live failure probes now return 422/429/502 as designed, frontend build passes.
- No live Gemini calls were made in this pass (none were needed; the
  2026-12-06 live verification by the development team stands as evidence,
  with the limits noted in AUD-024). No paid services used. Nothing deployed.

## 2026-12-06 — Fix-verification pass: AUD-005 + AUD-007 (partial), local `dev`

- Implemented the AUD-005 correction end-to-end: web UI creates a server
  conversation on first send, persists its id per local conversation and
  sends `conversation_id` with every stream request; Regenerate rewinds the
  server history via a new endpoint; server-id loss recreates once with a
  visible user notice; unreachable API aborts visibly (no silent context-free
  fallback). API contract tightened: unknown explicit `conversation_id` →
  404 on `/api/chat` and `/api/chat/stream` (was: silent creation).
- Implemented the rate-limiting half of AUD-007: per-IP sliding window
  (stdlib only, `MAGO_RATE_LIMIT_PER_MIN` default 20/min) on chat, streaming
  chat and conversation creation; clean 429 JSON + `Retry-After`; `/health`
  and `/api/models` exempt. Auth/ownership/quota-monitoring explicitly left
  open — AUD-007 marked PARTIALLY FIXED, still a launch blocker.
- Tests: 10 new (6 memory incl. provider-boundary recording proof of
  chat/stream parity, 404-no-creation, rewind, demo end-to-end; 4 rate-limit
  incl. per-IP isolation and exempt endpoints). Three audit tests adapted to
  seed conversation ids under the new contract — assertions unchanged.
  Full re-run: API 32/32 pass; benchmark scorer tests 3 pass + 4 xfail
  (unchanged); frontend build success (99 kB / 186 kB first load).
- Live proofs: (1) real HTTP two-turn exchange on the demo provider — full
  4-message history stored, unknown id 404; (2) real HTTP two-turn exchange
  through the API with the Gemini provider (connector `dynamic_credentials`,
  in-session only; access first proven via `list-models`, 50 models) —
  turn 2 correctly recalled the name (أحمد) and city (باجة) given in turn 1,
  replying in Derja. No 429 hit; calls spaced. No secret printed or stored.
- New findings filed while fixing: AUD-026 (Send silently no-op on a fresh
  start — fixed in the same web commit) and AUD-027 (client disconnect
  mid-stream leaves a dangling user message → consecutive user roles next
  turn; not fixed, roadmap decision).
- AUDIT_REPORT.md updated: AUD-005 → FIXED, AUD-007 → PARTIALLY FIXED,
  §5 readiness table + verdict addendum, new §8 with this pass's evidence.
  Nothing pushed, nothing deployed, no paid services used.
- 2026-12-06 (Mission 3): Evaluation methodology v2 built and run. Baseline failures classified before any change (5 of 7 keyword fails were scorer artifacts — see benchmark/mission3/BASELINE_ANALYSIS.md). Held-out set (50 Q) authored, second-pass reviewed, frozen by sha256 (765e3b56…) BEFORE optimisation; hash re-verified at evaluation time. Post-improvement: original-set keyword 43/48 (89.6%, two runs recorded: 41/48 then 43/48 — variance disclosed, no cherry-picking), original-set v2 judge 50/50 (same-family judge caveat), held-out v2 judge 48/50 = 96.0% with 0 hallucination flags, team human review overturned 1 judge fail (ho-025) and upheld 1 (ho-040) → human-reviewed held-out 49/50 = 98.0%. AUD-010 → PARTIALLY FIXED. API suite 48 passed; scorer tests unchanged (3 passed, 4 xfailed). No paid services; all calls on the free tier.

## 2026-12-06 — Mission 4 Phase 0: verification of Mission 3

- Verified GitHub heads via the connector: `main` = `e80753dd…`, `dev` = `6886a61…` — both match the Mission 3 report.
- Recomputed sha256 of `benchmark/mission3/heldout_questions.jsonl` → matches `HELDOUT_FREEZE.md` (`765e3b56…`). Freeze intact.
- Recounted every Mission 3 score from saved verdict rows (headers not trusted): baseline 41/48 = 85.4%, run A 41/48, post-improvement 43/48 = 89.6% (two artifacts agree), full-150 128/148 = 86.5%, original v2 judge 50/50, held-out judge 48/50 = 96.0%, held-out human-reviewed 49/50 = 98.0% (ho-025 overturn, ho-040 upheld — both documented). All verified.
- Re-ran tests in a fresh venv (this sandbox had no pytest installed; `requirements.txt` is unpinned — reproducibility note R2): API 48 passed; scorer tests 3 passed + 4 xfailed.
- Duplicate scan of the 150-question set: 3 verbatim duplicate pairs + 2 near-dup pairs, undisclosed by Mission 3 → filed as **AUD-028** (MEDIUM). Full detail: `benchmark/mission4/PHASE0_VERIFICATION.md`.

## 2026-12-06 — Mission 4 (branch `mission4`)

- Phase 0 re-verified Mission 3 end-to-end (see the earlier entry + `benchmark/mission4/PHASE0_VERIFICATION.md`); AUD-028 filed.
- Benchmark expanded 150 → 500 with independent second-pass review of all 350 new items (REVIEW_LOG_A/B): no expected answer was factually wrong; ~86 scoring-layer defects fixed (keyword sets failing their own expected answers, echo keywords passing wrong answers). Two items that duplicated the sealed set were replaced pre-evaluation. New sealed 60 frozen (sha256 26d5ea6e…) before optimisation, hash re-verified before its single run.
- Corpus 24 → 625 retrievable records; 17 needs-review records held out of retrieval (test-asserted). Retrieval threshold tuned 2.0 → 5.0 on a labelled set only (P@2 0.14→0.64, false-injection 0.81→0.25 post-merge).
- Evaluation: expansion-350 keyword 85.0% (n=300), judge sample 95.9% (n=170), human-adjusted 94.5% (n=217); sealed-60 judge 96.7% post-context-correction. Human review (team) upheld the Gemini judge on 94–100% of reviewed items and confirmed all reviewed hallucination flags genuine. Cross-family judge (FreeModel track, identity unverified) agreed with the Gemini judge on 96.1% (n=206) before a provider token ceiling stopped it at 332/350; Pollinations judge blocked by shared-IP quota, documented with a ready script.
- Adversarial suite (43 cases) live-run: injection leak-free 8/8; fake-Derja hallucination class confirmed → **AUD-030** (HIGH, product quality). Perf pass verified the 20-message window and found it is not turn-aligned → **AUD-031** (LOW). Deployment-prep inspection found the API Dockerfile omits the corpus → **AUD-029** (MEDIUM).
- Tests at mission end: API 52 passed; benchmark + adversarial offline suites 15 passed, 4 xfailed. Production verdict unchanged: NOT READY (AUD-007 auth still open).
