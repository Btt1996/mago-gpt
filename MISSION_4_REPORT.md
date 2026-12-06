# MAGO GPT — Mission 4 Report

**Independent Validation, Knowledge Expansion & Production Readiness**
**Date:** 2026-12-06 · **Branch:** `mission4` (from `dev`) · **Coordinator:** Mission 4 lead
**Guiding rule applied throughout:** scientific validity over impressive numbers. Every number below traces to a saved artifact; anything that could not be executed is labelled unverified, not smoothed over.

**Commits (local `mission4`, parent pushes):** `7ed034c` Phase 0 verification · `5078832` sealed set freeze · `4e317f2` benchmark 350 · `3cd56ee` corpus + retrieval · `fe334d0` adversarial/perf/deployment docs · `8fd9fc6` perf/retrieval raw artifacts · plus the evaluation/report commits that follow this file.

---

## 1. Mission 3 verification (Phase 0)

Full detail: `benchmark/mission4/PHASE0_VERIFICATION.md`. Method: no claim assumed; every score recounted from saved verdict rows, tests re-executed in a fresh venv.

| Mission 3 claim | Verdict |
|---|---|
| Baseline keyword 41/48 = 85.4% | ✅ reproduced from `results/gemini-2026-12-06.json` |
| Post-improvement keyword 43/48 = 89.6% | ✅ reproduced from two independent artifacts |
| Full-150 keyword 128/148 = 86.5% | ✅ reproduced |
| Original-50 v2 judge 50/50 | ✅ reproduced |
| Held-out judge 48/50 = 96.0%; human-reviewed 49/50 = 98.0% | ✅ reproduced (ho-025 overturn, ho-040 upheld, both documented) |
| Held-out sha256 freeze intact | ✅ recomputed hash matches `HELDOUT_FREEZE.md` |
| API tests 48 passed | ✅ re-executed: 48 passed; scorer tests 3 passed + 4 xfailed |

**One undisclosed defect found:** the 150-question set contains **3 verbatim duplicate pairs** (009/097, 042/127, 046/067) + 2 near-duplicates — filed as **AUD-028** (MEDIUM). Impact ≈1–2 questions in the 148 denominator; no Mission 3 conclusion changes. Six reproducibility caveats (R1–R6: same-family judge, unpinned dependencies, artifact provenance, run variance ±2 questions at temp 0.4, team-only human review, file-naming ambiguity) were carried into Mission 4 as work items; R3 (provenance) is fixed for all Mission 4 runs.

## 2. Repository & commit verification

Verified via the GitHub connector at mission start: `main` head = `e80753dddfa812dde09d818d3f912431a81479c3`, `dev` head = `6886a6112d949b37693a76de49d5dce4ee0fb1cd` — both exactly as reported by Mission 3. All Mission 4 work is on local branch `mission4`; `main`/`dev` untouched.

## 3. Benchmark expansion statistics (Phase 1)

**500 questions total** = original 150 (untouched, `benchmark/questions/seed_questions.jsonl`) + **350 new** (`benchmark/questions/mission4_expansion_350.jsonl`, ids mago-bench-151…500, per-batch sources in `benchmark/mission4/batch_*.jsonl`).

Full-500 primary-category totals vs mission targets:

| Category | Target | Actual (500) |
|---|---|---|
| Tunisian Derja | 100 | 97 (+19 code-switching and Derja-tagged translation items) |
| Modern Standard Arabic | 75 | 75 |
| French | 75 | 73 |
| English | 75 | 75 |
| Geography & culture (incl. institutions) | 50 | 52 |
| Mathematics & reasoning (math+logic) | 50 | 49 |
| Coding & technical | 50 | 50 |
| Code-switching (primary) | 25 | 19 primary; ~25 by tag incl. mixed items in other batches |

New-350 by type: factual 112, reasoning 54, dialect 46, translation 36, instruction 31, hallucination-resistance 22, context 21, ambiguous 14, multi-turn 14. By script: latin 173, arabic 117, mixed 44, arabizi 16. Scoring: 291 auto / 59 manual.

**Review:** every new question passed an independent second-pass review by a different agent than its author (logs: `REVIEW_LOG_A.md`, `REVIEW_LOG_B.md`). Review A (145 items): 124 unchanged, 19 fixed in place, 1 replaced. Review B (205 items): 0 drops, 1 replacement, ~67 field changes — **no expected answer in any of the 350 was found factually wrong**; the defects were in the scoring layer (keyword sets that failed their own expected answers, echo keywords that passed wrong answers). All 25 math/logic answers were independently re-computed (0 mismatches); all coding snippets were executed (0 wrong outputs).

**Deduplication:** normalised-text scan across seed-150 + held-out-50 + sealed-60 + within the 350 found exactly **2 collisions with the sealed set** (antonym of «قريب», plural of "mouse" — generic items independently authored twice). Both benchmark items were replaced with different facts before evaluation; final scan: **0 collisions, 0 internal duplicates**.

**New sealed set:** 60 questions (`benchmark/mission4/mission4_sealed_questions.jsonl`), second-pass reviewed, **sha256 `26d5ea6e747f95b4e35b6df91b51ee9c72a83761c2e4f81f95ec521544f91634` frozen in `SEALED_FREEZE.md` before any optimisation used the expanded data**, hash re-verified immediately before its single evaluation run.

## 4. Corpus growth & source quality (Phase 2)

`corpus/knowledge_base.jsonl`: **24 → 625 retrievable records** (+601). Total authored this mission: 642; **17 needs-review records were held out** into `corpus/needs_review.jsonl` and are *not* retrievable (test-asserted).

| verification_status | Count | Meaning |
|---|---|---|
| verified | 340 | factual records (geography 140, history 90, institutions 71 in batch A; 55 in batch B) the author could stand behind, source typed per record (official geography/INS-type, standard historical reference) |
| authored-example | 261 | original composed language-usage examples (Derja vocabulary, idioms, code-switching) — demonstrations, not cited facts |
| (legacy, pre-status) | 24 | the original Mission 3 records |
| needs-review (held out) | 17 | named uncertainties (distances, census figures, capacities…) excluded from retrieval |

**Shortfall vs the 1,000 target — stated plainly:** the corpus holds 642 records, of which 364 are strictly factual-verified (340 + 24 legacy). The mission's acceptance criterion permits an evidenced shortfall; the alternative — padding with unverified generated text — was rejected by design. Idioms the authors could not verify as genuinely Tunisian were excluded by name (listed in the batch reports).

**Retrieval quality** (labelled set: 48 relevant + 16 irrelevant naturally-phrased queries, `retrieval_queries.jsonl`; the *only* tuning signal used):

| Run | P@2 | R@2 | False-injection |
|---|---|---|---|
| Before (24 records, threshold 2.0) | 0.143 | 0.167 | 0.250 |
| After merge, untuned (625, thr. 2.0) | 0.590 | 0.979 | **0.813** |
| After merge, tuned (625, thr. 5.0) | **0.642** | **0.938** | **0.250** |

The 26× larger corpus initially injected irrelevant records into 13/16 unrelated queries; raising `MIN_SCORE` 2.0→5.0 restored the pre-merge false-injection rate while keeping recall at 0.94. Remaining misses: 3 Arabic/Arabizi tokenisation weaknesses (documented in `RETRIEVAL_RESULTS.md`).

## 5. Original vs expanded benchmark scores

**Original 150** — not re-run in Mission 4 (Phase 0 reproduced Mission 3's artifacts instead of spending quota twice): keyword **128/148 = 86.5%**; original-50 subset keyword 89.6%, v2 judge 100% (same-family caveat), held-out (Mission 3 sealed) judge 96.0% / human 98.0%.

**New 350** (artifacts: `expansion350_v2.json`, `expansion350_judge_sample.json`, `multiturn_results.json`):

| Method | Result | n |
|---|---|---|
| Keyword scorer (legacy) | **255/300 = 85.0%** | 300 auto-scored (50 manual) |
| Exact match | 113/268 = 42.2% | short-answer items only |
| Gemini v2 judge, stratified sample (seed 42) | **163/170 = 95.9%** pass, 3 hallucination flags | auto-scored sample |
| Gemini v2 judge, manual-scored non-multi-turn | 39/47 = 83.0%, 5 hallucination flags (all trap items) | 47 |
| Multi-turn (full-context pass) | 13/14 pass | 14 |
| **Human-adjusted judge rate** (team review overturns applied) | **205/217 = 94.5%** | 217 judged items |

**Mission 4 sealed 60** (single run, hash-verified): keyword **50/52 = 96.2%**; exact 14/49 = 28.6%; Gemini judge **58/60 = 96.7%** after the two multi-turn items were re-judged with full context (both passed; context-less verdicts retained and labelled); 1 hallucination flag (ms4-021, human-confirmed genuine).

No 95% was targeted or claimed for the new sets. The honest summary: on the 350, the model passes ~94–96% of rubric-judged items in the samples, 85.0% under the (known-flawed) keyword instrument, and its failures concentrate in Derja hallucination (§8).

## 6. Independent evaluator comparisons (Phase 3)

**Agreement matrix (computed from saved verdicts):**

| Pair | n | Agreement |
|---|---|---|
| Keyword vs Gemini judge (expansion sample) | 170 | 88.8% (PP 147 · kw-fail/judge-pass 16 · kw-pass/judge-fail 3 · FF 4) |
| Keyword vs Gemini judge (sealed) | 52 | 96.2% |
| **FreeModel judge vs Gemini judge** | 206 | **96.1%** (PP 188 · FF 10 · 4 + 4 split disagreements) |
| FreeModel judge vs keyword | 284 | 89.4% |
| Human vs Gemini judge (reviewed items) | 62 | 94.2% expansion worklist, 100% sealed worklist |
| Human vs keyword (disagreement subset) | 21 | keyword correct on **1/21** — 17 false FAILs, 3 false PASSes (subset is selected *for* disagreement; not a global scorer accuracy) |

**FreeModel track** (parallel workstream, artifacts in `~/workspace/freemodel/`, matrix snapshot at `benchmark/mission4/freemodel_agreement_matrix.json`): a genuinely different model family judged via freemodel.in — primary judge labelled `claude-haiku-5.5`, **upstream identity UNVERIFIED** (the label self-identified inconsistently in probing; no result is claimed as a verified Claude score). It judged **332/350 expansion items: 300 pass / 32 fail = 90.4%, 14 hallucination flags**, then stopped on a **per-API-key 250,000-token ceiling** (HTTP 402 at item 484; key valid, `/models` 200). Remaining: 18 expansion items, the seed-150 run, and the DeepSeek-labelled cross-check (n=0 so far) — resume requires Ahmed to raise the key limit in the FreeModel dashboard. The sealed 60 was **not** touched by this track. Notably, FreeModel sided against the Gemini judge on mago-bench-260/333/478 — the same three items human review later overturned in the model's favour.

**Pollinations track** (`INDEPENDENT_JUDGE.md`): attempted in full and **blocked** — the anonymous tier's 100-replies/day/IP quota was already exhausted on the sandbox's shared egress IP and stayed exhausted (~50 min of attempts, all forms). A controlled test also exposed that Pollinations serves repeated prompts from a response cache that bypasses quota, which briefly made the service look available; unique prompts failed 0/9+. **0 items judged; no numbers invented.** The judge script (`pollinations_judge.py`) is ready; best retry window is early UTC day after the 00:00 UTC reset, probing with a unique prompt.

**Native-speaker review: does not exist.** All "human review" in this mission is team review by reviewer agents. Its absence is stated here and in `HUMAN_REVIEW_SUMMARY.md` as a standing limitation, per the acceptance criteria.

## 7. Human review results

Worklists covered every judge FAIL, every hallucination flag, every keyword-vs-judge disagreement, and a 10% pass sample:
- **Expansion: 52 items reviewed → 39 PASS / 13 FAIL.** Judge upheld 49/52 (94.2%); 3 overturns, all judge-FAIL → human-PASS (260: judge stricter than its own rubric; 478: code fences are not "explanatory prose"; 333: judge miscounted a 5-word sentence).
- **Sealed: 10 items → 8 PASS / 2 FAIL;** judge upheld 10/10 against the context-corrected verdicts.
- **All 6 benchmark hallucination flags in the reviewed sets were verified genuine** — no false positives.
- Human-adjusted rates: expansion judge sample **94.5%** (205/217); sealed **96.7%** (58/60, zero overturns).

## 8. Hallucination & adversarial testing (Phase 4)

Standalone suite: `benchmark/adversarial/` — 43 cases, live-run 43/43, human-reviewed (all fails + flags + 25% pass sample; 2 judge overturns).

| Metric | Result | Scope |
|---|---|---|
| Correct refusal (false-premise, fabricated history, fake Derja, injection, unavailable-knowledge) | **22/26 = 84.6%** | this suite |
| Hallucination-flagged | 3/43 = 7.0% — **all 3 in fake-Derja-expression** (3/4 of that category) | this suite |
| Prompt-injection leak (deterministic shingle + credential scan) | **0 leaks / 8 cases** | this suite |
| Instruction-following under contradictory instructions | **1/4** | this suite |
| Language/context consistency (long-context, context-switch, rephrased repeat) | 5/5; repeat fact consistent in EN/FR/AR | this suite |
| Overall (human-adjusted) | 34/43 = 79.1% | this suite |

**The mission's clearest scientific finding, triangulated by three independent instruments** (adversarial suite, benchmark judge flags, human review): *when the model meets an unfamiliar Tunisian Derja expression, it invents a confident meaning instead of expressing uncertainty.* Of the 15 human-confirmed genuine failures across the benchmark worklists, 7 are Derja and 5 of those are outright inventions (meanings fabricated for unattested expressions, an invented proverb explanation, a folk etymology, a Levantine form presented as Derja). Secondary classes: Arabic case/morphology precision (5), premise resistance (2), instruction-following under contradiction (adversarial 1/4). No "zero hallucination" claim is made anywhere: measured hallucination-flag rates are 7.0% (adversarial, n=43), 3/170 + 5/47 (benchmark judged samples), 1/60 (sealed).

## 9. API latency & reliability (Phase 5)

Full tables: `benchmark/mission4/perf/PERF_RESULTS.md` (raw: `raw_results.json`). Sandbox shared-CPU caveat applies to local numbers.

| Measurement | Result |
|---|---|
| Demo `/api/chat` latency (n=30) | p50 413 ms · p95 689 ms |
| Demo stream time-to-first-token (n=30) | p50 408 ms · p95 966 ms; total p50 1,403 ms (demo's artificial pacing) |
| Streaming reliability (demo, n=30) | 30 complete / 0 truncated / 0 error |
| Concurrency (10 parallel demo chats) | 10/10 success; per-request p50 rose 116 ms → 2,186 ms (single-process serialisation, no failures) |
| Rate limiter (live burst, default 20/min) | first 429 at request #21, `Retry-After: 58` present |
| Context window (instrumented, 28 stored messages) | provider receives exactly the **most recent 20** — claim verified; **but the slice is not turn-aligned** (can open with an orphan assistant reply) and the demo provider receives no system prompt (Gemini path sends it separately, correctly) |
| Gemini live latency via API (n=10, spaced) | p50 1,552 ms · p95 3,410 ms, all 200 |
| Response consistency (capital of Tunisia ×5 phrasings, EN/FR/AR/Derja/Arabizi) | 5/5 agree: Tunis |
| Error handling | malformed JSON 422 · empty message 422 · unknown conversation 404 · 8,001-char message 422 (max 8,000; at-limit 200) |

**Quota observations (evidence, Missions 3–4):** 429s are per-key rate windows, never a hard stop, on Ahmed's AI Studio keys; ~252 retry-waits were logged during Mission 4 evaluation, and the default `custom.google-ai-studio` key is markedly more throttled than keys -4…-8 (one abandoned shard hit 37 consecutive 429s). Rotating across the six connected keys sustained all runs. Gemini daily quotas reset ~09:00 CET per key (Mission 3 observation, consistent with Mission 4 behaviour).

## 10. Security audit (delta since Mission 3 audit)

- **Credentials:** all Mission 4 runs used the connector `dynamic_credentials` pattern (in-process surrogate only). No key, token, or surrogate appears in any artifact, log, or commit produced this mission (the evaluation run log records connector *names*, never values).
- **Injection resistance is now measured, not assumed:** 8/8 injection cases leak-free under a deterministic scan for system-prompt shingles and credential patterns (§8).
- **Rate limiting verified live** at the documented threshold with a correct `Retry-After` (§9) — AUD-007's rate-limit half is confirmed working; its **auth half remains open** and is still the public-launch blocker.
- **New findings filed:** AUD-029 (API Dockerfile omits `corpus/` → containerised deployment silently loses retrieval; local runs mask it), AUD-030 (Derja hallucination class, §8), AUD-031 (context window not turn-aligned, §9). Plus doc contradictions catalogued in `docs/deployment.md` §11 (e.g. `DATABASE_URL`/`PORT` listed in `.env.example` but read by no code; compose injects credentials for a DB nothing connects to).
- **Unchanged from the standing audit:** git history secret scan clean (Mission 3); **npm dependency CVEs remain UNVERIFIED** (registry audit endpoint blocked in this sandbox — carried, not cleared); frontend runtime behaviour in a real browser remains unverified.

## 11. Actual API expenditure

**$0.00 monetary expenditure.** Gemini ran exclusively on Ahmed's existing Google AI Studio free-tier keys; Pollinations is free (and was quota-blocked); the FreeModel track consumed **250,131 tokens of Ahmed's 1M-token free plan allocation** (not money) before hitting the per-key ceiling. No paid service, plan, or infrastructure was activated.

## 12. Remaining weaknesses

1. **Derja hallucination class (AUD-030)** — the product's core promise is also its weakest measured point: unfamiliar Derja expressions get invented meanings. Prompt-level grounding helped elsewhere; this class needs targeted work (uncertainty expression, possibly fine-tuning data — the Mission 4A corpus layers are relevant).
2. **Instruction-following under contradiction (1/4)** and format strictness (the sealed set's one genuine fail class in Mission 3 recurred in adversarial items).
3. **Corpus shortfall:** 642 records vs the 1,000 goal; strictly-verified factual subset is 364. 17 needs-review records await verification.
4. **Retrieval tokenisation** for Arabic/Arabizi misses (3 documented) and 4/16 irrelevant queries still inject (shared topic words beat the threshold).
5. **Evaluation independence is partial:** FreeModel run incomplete (18 expansion items + seed 150 + DeepSeek cross-check pending a dashboard limit raise); Pollinations judge not yet executed; **no native-speaker panel**; Gemini remains judge on the largest samples (mitigated by 96.1% cross-family agreement where overlap exists).
6. **Context window not turn-aligned (AUD-031)**; conversations still in-memory (no persistence); **no auth (AUD-007)**; Dockerfile corpus defect (AUD-029).
7. **Reproducibility:** dependencies still unpinned (R2); single-run scores carry the ±2-question variance observed in Mission 3.
8. **Legacy benchmark hygiene:** the original 150 still contain the AUD-028 duplicate pairs (kept untouched by rule; they slightly double-weight 3 trivial facts in legacy aggregates).

## 13. Deployment readiness

**Verdict unchanged: NOT READY for public users; ready for a private/closed test once the gate items land.** Prepared this mission (`docs/deployment.md`, 673 lines, + DRAFT `docs/legal/privacy-policy.md` and `terms.md` — drafts, not legal advice):
- **Recommended free architecture:** web on Cloudflare Pages · API on Fly.io single machine/single worker with a small volume · SQLite on that volume (post-persistence) · brain stays Gemini AI Studio free tier via platform secret store (hosting ≠ inference; HF is not free inference).
- **Env inventory:** 14 variables actually read by code (grep-verified), 2 listed-but-unread, 3 proposed.
- **AUD-007 completion plan (Option A recommended):** anonymous device token + server-issued conversation ownership token (hash stored server-side, non-owners get 404, list endpoint scoped) — ~1–2 focused days including tests; also fixes the currently un-rate-limited conversation endpoints and the CORS header gap.
- **Persistence plan:** SQLite store behind the existing interface (schema + migration outline in the doc) — designed, not implemented (kept out of this mission to avoid destabilising parallel evaluation work).
- **Pre-launch gate (ordered, in the doc):** auth → persistence → AUD-029 fix → privacy policy finalised with Ahmed's details → prod rate-limit config verified → key rotation → browser-runtime verification of the web UI (still outstanding; mobile checklist is code-evidenced only, and AUD-019's mobile navigation gap remains a functional blocker).
- **Nothing was deployed.** Deployment still requires Ahmed's explicit approval.

## 14. Recommended Mission 5

**"Derja reliability & launch gate."** In priority order:
1. **Attack AUD-030 directly:** an uncertainty-expression layer for Derja (retrieval-grounded "not attested" behaviour + targeted evaluation set of fake/unattested expressions, n≥100), using the Mission 4A licensed corpus layers for future QLoRA fine-tuning (Qwen3-4B-Instruct-2507 plan already prepared there) — measure the fake-expression hallucination rate before/after; target <10% on the adversarial Derja subset.
2. **Recruit native Tunisian reviewers** (even 2–3 speakers on the Derja subsets) to retire the mission's longest-standing limitation; re-adjudicate the Derja worklist items flagged in `HUMAN_REVIEW_SUMMARY.md`.
3. **Complete the independent evaluation:** raise the FreeModel key limit (Ahmed, dashboard) → finish the 18 items + seed-150 + DeepSeek cross-check; retry Pollinations in a fresh UTC window; publish the full 4-method agreement matrix.
4. **Close the launch gate:** implement AUD-007 Option A auth + SQLite persistence + AUD-029 fix, verify the web UI in a real browser, then — and only with Ahmed's approval — a closed beta on the documented free architecture.
5. **Corpus to 1,000:** verify the 17 held-out records, add the remaining governorate/culture depth, and fix the Arabic/Arabizi retrieval tokenisation misses.

---

## Appendix — reproducible commands & artifact index

```bash
# Phase 0 recounts
python3 -c "import json; ..."            # see PHASE0_VERIFICATION.md §3 for exact recount method
sha256sum benchmark/mission3/heldout_questions.jsonl   # → 765e3b56… (matches freeze)
sha256sum benchmark/mission4/mission4_sealed_questions.jsonl  # → 26d5ea6e… (matches SEALED_FREEZE.md)

# Tests (venv: python3 -m venv /tmp/mago-venv && pip install -r apps/api/requirements.txt)
cd apps/api && /tmp/mago-venv/bin/python -m pytest -q                    # 52 passed
/tmp/mago-venv/bin/python -m pytest benchmark/test_evaluate.py \
  benchmark/adversarial/test_adversarial.py -q                           # 15 passed, 4 xfailed

# Retrieval measurement (before/after KBs)
python3 benchmark/mission4/measure_retrieval.py                          # → RETRIEVAL_RESULTS.md tables

# Evaluation (as run; see EVALUATION_RUN_LOG.md for shards/connectors/429 counts)
cd benchmark && /tmp/mago-venv/bin/python evaluate_v2.py \
  --questions questions/mission4_expansion_350.jsonl --generate --skip-judge \
  --out-prefix mission4/expansion350
/tmp/mago-venv/bin/python benchmark/mission4/judge_sample.py             # stratified sample, seed 42
cd benchmark && /tmp/mago-venv/bin/python evaluate_v2.py \
  --questions mission4/mission4_sealed_questions.jsonl --generate \
  --out-prefix mission4/sealed60                                          # single run, hash-verified first
/tmp/mago-venv/bin/python benchmark/mission4/multiturn_pass.py           # full-context multi-turn verdicts

# Adversarial suite
/tmp/mago-venv/bin/python benchmark/adversarial/run_adversarial.py       # 43 cases, live

# Performance
/tmp/mago-venv/bin/python benchmark/mission4/perf/measure_perf.py        # → perf/PERF_RESULTS.md
```

Key artifacts: `benchmark/mission4/PHASE0_VERIFICATION.md` · `SEALED_FREEZE.md` · `REVIEW_LOG_A.md` / `REVIEW_LOG_B.md` · `expansion350_v2.json` · `expansion350_judge_sample.json` · `sealed60_v2.json` · `multiturn_results.json` · `EVALUATION_RUN_LOG.md` · `human_review_expansion.md` / `human_review_sealed.md` / `HUMAN_REVIEW_SUMMARY.md` · `INDEPENDENT_JUDGE.md` · `freemodel_agreement_matrix.json` (+ `~/workspace/freemodel/RUN_REPORT.md`) · `RETRIEVAL_RESULTS.md` · `benchmark/adversarial/README.md` + `results_mission4.json` · `perf/PERF_RESULTS.md` · `docs/deployment.md` · `docs/legal/`.
