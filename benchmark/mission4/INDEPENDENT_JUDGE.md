# Mission 4 Phase 3 — Independent (different-family) judge via Pollinations

**Status: BLOCKED by the provider's anonymous quota — 0 items judged. This is a
documented limitation, not a completed judging run. No verdicts were faked or
extrapolated. The judge script, the stratified sample, and the rerun command
are all in place; the comparison (pass rates, agreement, 2×2, disagreements)
can be produced by a single rerun once the quota resets (00:00 UTC daily).**

Date of run: 2026-12-06, ~18:11–18:58 UTC. Branch: `mission4` (no commit made).
No Gemini was involved in any part of this phase.

## What was attempted

Judge MAGO GPT candidate answers with the free Pollinations text API
(`https://text.pollinations.ai/`, no key) — a non-Gemini model family — on the
same items the Gemini judge already scored, using `evaluate_v2`'s
`JUDGE_PROMPT` verbatim and `expected_and_rubric` from the same module, so the
only variable would have been the judge's model family.

## Judge model — what the service actually returned (evidence, with a discrepancy)

- `GET https://text.pollinations.ai/models` → **200** (0.59 s). Exactly one
  model is offered to the anonymous tier:
  `{"name": "openai-fast", "description": "GPT-6 Luna, no reasoning (Azure)",
  "tier": "anonymous", "aliases": ["openai", "gpt-oss", "gpt-oss-20b",
  "ovh-reasoning"], "tools": true, "vision": false}`.
- On the responses that were served, the OpenAI-style response body reported
  `"model": "gpt-oss-20b"` (response id `pllns_034fa6e6becc110d6d22146f8edac979`,
  usage 313 prompt / 62 completion tokens for a trivial prompt).
- The identity probe prompt ("What model are you?…") was **never served a
  fresh answer** (402/503/disconnect on every attempt), so no self-report was
  obtained.
- **Do not over-claim identity:** the `/models` description ("GPT-6 Luna
  (Azure)") and the response `model` field ("gpt-oss-20b") do not agree.
  What can be said: the anonymous tier fronts an OpenAI-labelled model —
  a different family from Gemini, which is what this phase needed — and
  Pollinations controls which model actually serves a request; it can vary.

## Probe log (3 required test prompts + follow-ups)

| # | Attempt (UTC) | Form | Result |
|---|---|---|---|
| 1 | 18:11 models list | GET `/models` | 200, one model (above) |
| 2 | 18:11 identity prompt | GET `/{prompt}` (no model param) | **402** `FREE_LIMIT`: "Free limit reached: 100 replies a day per IP. It resets at 00:00 UTC" |
| 3 | 18:11 identity prompt | POST `/` OpenAI-style, no model | **402** FREE_LIMIT (10.3 s) |
| 4 | ~18:11 trivial prompt ×3 | GET `?model=openai-fast`; POST `/openai`; POST `/` | 200 ×3 — later shown to be **cache hits** (see below) |
| 5 | 18:11–18:12 probe round 2 (identity / judge-format / Derja prompts) | POST `/openai` | **503** `SERVICE_UNAVAILABLE` "The Classic API is at its limit right now. Retry after 10s" ×2, RemoteDisconnected ×1; retried after 25 s → **402** ×2, RemoteDisconnected ×1 |
| 6 | ~18:15 burst test | POST `/openai`, 10 unique trivial prompts, 2 s spacing | **0/10** (8× 402, 2× RemoteDisconnected) |
| 7 | 18:13–18:58 judge runs (below) | POST `/openai`, full judge prompts | every attempt 402 / 503 / RemoteDisconnected |
| 8 | ~18:40 `gen.pollinations.ai` | GET text endpoint | **401** — "A valid API key is required" (not usable keyless) |
| 9 | ~18:24 GET with a full judge prompt | GET, 4,558-char URL | **404** — GET form unusable for judge-size prompts |

## The cache finding (why some calls "succeeded")

Mid-run, identical trivial prompts succeeded in clusters (9/12, 4/4, 3/3)
while fresh prompts failed within the same seconds. Controlled interleaved
tests (fresh process per call, seconds apart) isolated the cause:

- The exact string `Reply with exactly: OK` → **200 repeatedly**, and the
  served responses carried the **same response id**
  (`pllns_034fa6e6becc110d6d22146f8edac979`) across calls minutes apart.
- Unique nonce prompts of the same size (`Reply with exactly: <random>`) →
  **0/4** (402 / RemoteDisconnected), interleaved with 4/4 successes for the
  repeated string.
- A 392-char real judge prompt → 0/3; full judge prompts (~1,556 chars) →
  0/9+ across forms (POST `/openai`, POST `/`), all interleaved with
  cached-string successes.

Conclusion: Pollinations serves repeated prompts from a response cache,
which bypasses the quota check. Every "success" after the first minutes was
that one cached response. For genuinely new prompts — i.e. all real judging —
the anonymous quota for this sandbox's egress IP was exhausted for the whole
run. (The egress IP is shared; the 100 replies/day were consumed by parties
unknown — only ~7 fresh calls at 18:11 can plausibly be attributed to this
run's own probing, and even those may have hit a nearly-drained pool.)

## Judging runs executed

1. `pollinations_judge.py` long run #1 (exponential backoff, 12 retries/item)
   and #2 (fixed 10 s cycle, 40 retries/item): items `mago-bench-482`
   (52 attempts total) and `mago-bench-254` (~41 attempts) — **every attempt
   failed** (402 FREE_LIMIT / 503 SERVICE_UNAVAILABLE / RemoteDisconnected).
2. Fresh-process-per-item driver (3 attempts/item): `mago-bench-482`,
   `mago-bench-254`, `mago-bench-402`, `mago-bench-496`, `mago-bench-431`,
   `mago-bench-307` all error; `mago-bench-200` was in flight when the driver
   was stopped after the cache finding made further attempts pointless.

**Items judged (pass/fail verdicts): 0.** Items attempted: 7 (all expansion
sample). Sealed items attempted: 0 — the queue reaches them after the
expansion items, and no attempt ever succeeded.

## Sample design (built, recorded, ready to rerun)

`pollinations_judge.py` builds a stratified-by-category sample, seed 42,
recorded in `pollinations_results.json` → `meta.queue_ids`:

- **Expansion: 70 items** drawn from the R1b Gemini-judged sample (n=170) —
  above the ≥60 minimum; the same items carry Gemini verdicts
  (Gemini on the full 170: 163 pass / 7 fail, 3 hallucination flags;
  keyword scorer on the 170: 150 pass / 20 fail).
- **Sealed: 40 items** drawn from the sealed 60 — above the ≥30 minimum
  (Gemini on all 60 sealed: 56 pass / 4 fail = 93.3%, 1 hallucination flag).
  `--sealed-target 60` extends to the full sealed set.

`pollinations_results.json` currently holds the queue metadata plus an
`error` row for each of the 7 attempted items; error rows are re-queued
automatically on rerun (only pass/fail rows count as done).

## Results

| Set | n judged | Pollinations pass rate | Agreement with Gemini judge | Agreement with keyword scorer | Disagreements |
|---|---|---|---|---|---|
| Expansion sample (of 70 queued) | **0** | — | — | — | — |
| Sealed (of 40 queued) | **0** | — | — | — | — |

No 2×2 table and no disagreement list exist, because no independent verdicts
exist. Reporting invented agreement numbers would be fabrication; the honest
result of this phase is the blocker documentation above plus a ready-to-run
pipeline.

## Rerun (one command, after the quota reset at 00:00 UTC)

```bash
cd ~/workspace/mago-gpt/benchmark/mission4
python3 pollinations_judge.py --per-item-retries 12 --spacing 2
# fuller sealed coverage: add --sealed-target 60
```

The script resumes from `pollinations_results.json`, saves after every item,
retries malformed judge JSON once per item, and records the served
`model` field per item. A rerun should first re-probe with a *unique* prompt
(a repeated prompt proves nothing — it may be cache). Expect the shared-IP
quota to be contested again; running early in the UTC day gives the best
odds. Alternatives if Pollinations stays unusable: any other keyless
non-Gemini endpoint, or a keyed provider — the judge prompt, sample, and
scoring code are provider-agnostic except for `call_pollinations()`.

## Limits

- Pollinations model identity is provider-controlled and can vary per
  request; the `/models` description and the response `model` field already
  disagree ("GPT-6 Luna (Azure)" vs "gpt-oss-20b"). Any future run must
  report the per-item `model` fields actually returned.
- Free-tier reliability observed 2026-12-06: models list reliable (200);
  generation effectively unavailable from this sandbox (402 quota on a
  shared egress IP, intermittent 503 capacity errors, occasional connection
  drops); response caching masks quota exhaustion for repeated prompts —
  a serious trap for benchmarking probes, documented here so it is not
  rediscovered the hard way.
- No Gemini was used for judging in this phase; the Gemini verdicts
  referenced above are the pre-existing Mission 4 R1b/sealed results, used
  only as the comparison baseline the rerun will score against.
