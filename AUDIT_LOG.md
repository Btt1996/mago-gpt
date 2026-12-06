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
