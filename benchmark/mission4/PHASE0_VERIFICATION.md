# Mission 4 — Phase 0: Verification of Mission 3 (baseline audit)

**Date:** 2026-12-06 · **Branch:** `mission4` (from `dev`) · **Verifier:** Mission 4 coordinator (independent of Mission 3 authoring pass)
**Rule applied:** no Mission 3 claim was assumed correct; every number below was recomputed from saved artifacts or re-executed.

---

## 1. Repository & commit verification (GitHub, via connector)

| Claim | Evidence | Verdict |
|---|---|---|
| GitHub `main` head = `e80753d…` | `github list_commits sha=main` → head `e80753dddfa812dde09d818d3f912431a81479c3`, message "mission3: 95% verified accuracy…", 2026-12-06T15:28:00Z | ✅ VERIFIED |
| GitHub `dev` head = `6886a61…` | `github list_commits sha=dev` → head `6886a6112d949b37693a76de49d5dce4ee0fb1cd`, 2026-12-06T15:27:44Z | ✅ VERIFIED |
| Local `dev` == Mission 3 tip | local `git log dev` head `03a9667` (pre-push local commit whose snapshot is `6886a61` on GitHub) | ✅ CONSISTENT (snapshot-push model: local hashes differ from GitHub hashes by design) |

## 2. Held-out freeze integrity

```
$ sha256sum benchmark/mission3/heldout_questions.jsonl
765e3b569500d0f56ffe98caff4b924673eaefd5a997315a8ae4f51a2bb2c579
```
Matches `HELDOUT_FREEZE.md` exactly. `heldout_v2.json` summary also embeds the same sha256. ✅ VERIFIED — the sealed Mission 3 set was not edited after freezing.

## 3. Score reproduction (offline, from saved artifacts — verdicts recounted, headers not trusted)

| Mission 3 claim | Reproduction | Verdict |
|---|---|---|
| Baseline keyword 41/48 = 85.4% | `benchmark/results/gemini-2026-12-06.json`: verdict recount = 41 pass / 7 fail / 2 manual → 41/48 = 85.42% | ✅ VERIFIED |
| Post-improvement run A keyword 41/48 | `benchmark/results/gemini-mission3.json`: 41/7/2 | ✅ VERIFIED |
| Post-improvement keyword 43/48 = 89.6% | Two independent artifacts agree: `mission3/original_v2.json` row recount = 43 pass / 5 fail / 2 manual; `gemini-mission3-confirm.json` subset on original-50 ids = 43/5/2 → 43/48 = 89.58% | ✅ VERIFIED |
| Full-150 keyword 86.5% | `gemini-mission3-confirm.json`: 128 pass / 20 fail / 2 manual → 128/148 = 86.49% | ✅ VERIFIED |
| Original-50 v2 judge 50/50 = 100% | `original_v2.json` row recount: judge pass ×50, hallucinations 0 | ✅ VERIFIED (same-family judge caveat stands, §6) |
| Held-out judge 48/50 = 96.0% | `heldout_v2.json` row recount: judge 48 pass / 2 fail | ✅ VERIFIED |
| Held-out human-reviewed 49/50 = 98.0% | `heldout_human_review.md`: ho-025 judge-FAIL overturned to PASS (translation present; judge misread echoed source), ho-040 judge-FAIL upheld (6 words vs 5-word limit) → 49/50 | ✅ VERIFIED |
| Held-out exact-match 20/45 | `heldout_v2.json` summary: exact pass 20, n 45 (44.4%) | ✅ VERIFIED |

**No Mission 3 numeric claim failed verification.** Expansion proceeds.

## 4. Test suites (re-executed 2026-12-06)

Environment note: this sandbox had **no** pytest/FastAPI installed (previous runs happened in a different environment). A venv was created at `/tmp/mago-venv` and `apps/api/requirements.txt` installed fresh (pytest 9.2.0, unpinned `>=` ranges — see reproducibility issue R2).

```
cd apps/api && python -m pytest -q        → 48 passed
python -m pytest benchmark/test_evaluate.py -q → 3 passed, 4 xfailed
```
✅ VERIFIED — matches Mission 3's reported 48 API tests; the 4 xfails are the pinned AUD-010 scorer defects, unchanged.

## 5. Benchmark hygiene inspection — NEW FINDING (not disclosed in Mission 3)

Normalised-text duplicate scan of the 150-question set (`benchmark/questions/seed_questions.jsonl`):

- **3 verbatim duplicate pairs** (identical question text under different ids):
  - `mago-bench-009` = `mago-bench-097` — «ما هي عاصمة تونس؟» (culture)
  - `mago-bench-042` = `mago-bench-127` — "In Python, what keyword defines a function?" (coding)
  - `mago-bench-046` = `mago-bench-067` — «ما ضد كلمة كبير؟» (arabic; differs only in quotation marks)
- **2 near-duplicate pairs** (token Jaccard ≥ 0.85): `mago-bench-034`/`095` (Tunisia currency, reworded), `mago-bench-013`/`080` ("merci" vs "merci beaucoup" in Derja — arguably distinct, retained as near-dup for transparency).
- 150 unique ids; category distribution: derja 22, culture 20, arabic 15, math 15, geography 15, french 13, english 10, coding 10, translation 10, logic 9, code_switching 9, institutions 2.

**Impact assessment:** duplicates inflate the effective weight of 3 trivial questions in the 150-set scores (each appears twice in the 128/148 count). The distortion is small (≈1–2 questions' worth) and does not change any Mission 3 conclusion, but the set is **not** duplicate-free as a 500-question benchmark must be. Per Mission 4 rules the original 150 remain untouched and are reported separately; the new 350 will be deduplicated against all 150 (including these pairs) and within themselves. Logged as audit finding **AUD-028** (MEDIUM — benchmark hygiene).

## 6. Weak evaluation assumptions & reproducibility issues (carried into Mission 4)

- **R1 — Same-family judge.** All v2 judge scores are Gemini judging Gemini (disclosed in Mission 3). Mitigation in Mission 4 Phase 3: independent-family judge (Pollinations) + agreement matrix.
- **R2 — No dependency lockfile.** `requirements.txt` uses `>=` ranges; scores/tests are not bit-reproducible across environments. Mission 4 runs record the environment (python 3.12, pytest 9.2.0) in each results artifact.
- **R3 — Results artifacts lack provenance.** Mission 3 results JSONs record provider+model but not git commit, system-prompt version, or KB version. Mission 4 runners will embed commit + timestamp + question-file sha256 in every results file.
- **R4 — Run-to-run variance.** Mission 3 itself recorded two post-improvement runs (41, then 43) on the same 48 — a ±2-question swing at temperature 0.4. Any Mission 4 score must be read with that variance; single-run percentages on n=48 carry ≈±4pt noise.
- **R5 — Human review is team review.** No native-speaker panel exists (disclosed in Mission 3). Mission 4 states this absence plainly wherever "human review" appears.
- **R6 — File-naming ambiguity.** `gemini-mission3.json` (run A, 41/48) vs `gemini-2026-12-06.json` (baseline, 41/48) are easy to confuse; identical scores are coincidence of two different runs, verified by differing answer texts.

## Phase 0 verdict

**Mission 3's reported results are verified.** All eight numeric claims reproduce from artifacts; the held-out freeze is intact; tests pass. One undisclosed hygiene defect (3 duplicate pairs in the 150 set, AUD-028) and six reproducibility/assumption caveats (R1–R6) are carried forward as Mission 4 work items. Proceeding to Phase 1.
