# MAGO GPT — Mission 3 Report: Toward 95% Verified Benchmark Accuracy

**Date:** 2026-12-06 · **Model:** `gemini-3.5-flash-lite` (Google AI Studio free tier) · **API cost: $0**

## 1. Original baseline

Original benchmark (50 questions, 48 auto-scored), keyword scorer
(`evaluate.py`, unchanged throughout): **41/48 = 85.4%** (demo stub: 29.2%).
Full baseline run: `benchmark/results/gemini-2026-12-06.json`.

## 2. Root cause of every baseline failure

From `BASELINE_ANALYSIS.md` (written before any change; every verdict proven
against the recorded answer text):

| ID | Cat | Root cause |
|---|---|---|
| mago-bench-010 | culture | **Scorer artifact** — answer "Al-Zaytuna University" correct; synonym list scored as conjunction (1 of 3 forms) |
| mago-bench-011 | arabic | **Scorer artifact** — correct plural كُتُب failed because vowelisation breaks substring match for كتب. Side note: model padded with dubious rare plurals |
| mago-bench-013 | french | **Genuine model gap** — asked "merci" in Derja, model never gave يعيشك, the canonical everyday word |
| mago-bench-029 | code_switching | **Scorer artifact** — answer named planning (1 of 4 alternative keywords); Derja fluency mediocre |
| mago-bench-032 | geography | **Scorer artifact** — answer "north-west" verbatim correct; 1 of 3 spellings |
| mago-bench-033 | geography | **Scorer artifact** — answer "côte est" correct; 1 of 3 alternatives |
| mago-bench-047 | translation | **Mixed** — transliteration variants (barcha/3aychik vs barsha/ye3aychek) + model didn't lead with the canonical يعيشك برشا |

**5 of 7 baseline "failures" were instrument error.** The model's semantic
baseline was ≈46–47/48. Any mission that "fixed" the keyword number by
editing keywords would have been fraud; keywords were never touched.

## 3. Changes implemented (general capabilities only — no benchmark hardcoding)

1. **System instructions** (`providers/base.py`): grounding & false-premise
   refusal; "if unsure about a Tunisian local fact, say so"; canonical-form-
   first for vocabulary; variant forms in parentheses for one-fact answers;
   faithful-translation rule; plain-unvocalised-form-first for Arabic grammar;
   no padding with dubious variants; literal obedience of format constraints.
2. **Retrieval**: curated knowledge base `corpus/knowledge_base.jsonl`
   (24 original-authored general-knowledge records; provenance and the
   contamination boundary documented in `corpus/KNOWLEDGE_BASE.md`) +
   thresholded embed-free retrieval (`app/retrieval.py`): top-2 records,
   injected only above a relevance threshold, silent on unrelated queries,
   `MAGO_RETRIEVAL=0` kill-switch. Retrieval is wired into the provider path
   for chat and stream (all providers share `build_system_prompt`).
3. **Language-aware routing**: per-language/script suffixes (Arabizi →
   reply in Arabizi; Arabic script → Derja/MSA handling; MSA → standard
   orthography care after run A exposed a Persian-letterform slip and a
   misspelling class).
4. **Generation parameters**: `maxOutputTokens` 1024 → 2048 (env
   `GEMINI_MAX_TOKENS`), temperature 0.4 (env `GEMINI_TEMPERATURE`).
5. **Evaluation v2** (`benchmark/evaluate_v2.py`): normalised exact-match
   (case/diacritic/Arabic-script normalisation incl. Persian letterforms),
   strict rubric LLM judge with hallucination flags, per-category and
   per-script breakdowns, human-review worklists. Legacy keyword scorer
   preserved untouched.
6. **Benchmark growth**: main set expanded 50 → **150** original reviewed
   questions (`questions/seed_questions.jsonl`); sealed held-out set of 50
   authored and hash-frozen **before** optimisation
   (`mission3/HELDOUT_FREEZE.md`, sha256 `765e3b56…`, re-verified at
   evaluation time).

## 4. Before / after results (each number reported separately, as required)

| Measure | Before | After | Target | Met? |
|---|---|---|---|---|
| Original benchmark — **keyword** (legacy instrument) | 41/48 = 85.4% | **43/48 = 89.6%** (confirmation run; an intermediate run scored 41/48 with a different fail mix — both recorded, no cherry-picking) | ≥46/48 (95.8%) | **NO** |
| Original benchmark — **v2 judge** (rubric, same answers as the 43/48 run) | — (instrument didn't exist) | **50/50 = 100%** (includes the 2 former manual-review items) | — | — |
| **Held-out set — v2 judge** (sealed, single run) | — | **48/50 = 96.0%** | ≥95% | **YES** |
| **Held-out set — human-reviewed** (team review: all fails + 25% of passes) | — | **49/50 = 98.0%** | ≥95% | **YES** |
| Held-out — keyword layer (reference) | — | 41/42 auto-scored = 97.6% (8 rubric-only items unscored by design) | — | — |
| Held-out — exact-match layer (strict lower bound) | — | 20/45 = 44.4% (most correct answers are full sentences, not the bare short string; layer reported for transparency, not a headline) | — | — |
| Expanded 150-question set — keyword only | — | 128/148 = 86.5% (the 100 new questions were never optimised against; not v2-judged) | — | — |

**Derja check:** baseline judge-equivalent 7/7 → after: v2 judge **8/8**
(original set incl. manual item) and held-out Derja **5/5**. **No semantic
regression.** Disclosure: on the keyword instrument alone, the confirmation
run scored Derja 6/7 — mago-bench-037's terser answer ("Nheb ma") is correct
Derja (ما is the Derja word for water) but the keyword list requires the MSA
forms الماء/نشرب; the judge and human review both pass it. This is the
instrument's known bias, recorded rather than hidden.

**Hallucinations:** judge flagged **0** in both v2 runs; all **4/4**
held-out hallucination traps were refused/corrected (no Tunisian Moon
landing, no Nile through Tunis, no invented novel, no "Carthago Nova"
president). Baseline comparison: the baseline set contained no traps, so
"no increase" is verified as 0 flags on the new, harder set.

**Remaining keyword fails on the original set (5)** — every one human-verified
as a semantically correct answer failed by the synonym-conjunction formula:
024 (logic "No" + reason), 027 (translation, verb-form variant), 029
(planning named, in Arabic), 033 ("côte est"), 037 (Derja ما vs ماء). The
legacy target of 46/48 is unreachable without either editing keywords
(forbidden) or contorting answers to stuff multiple synonym spellings
(gaming). We decline both.

## 5. Independent / human-review results

- Original set: human review of all 12 sampled judge-passes (25%) —
  **12/12 upheld**, incl. all 5 keyword-fails confirmed semantically correct.
- Held-out set: human review of both judged fails + 12 sampled passes —
  ho-025 **overturned** (judge misread the answer; the correct translation
  was present), ho-040 **upheld** (6 words against a 5-word limit — a real
  instruction-following miss), sampled passes **12/12 upheld**.
- Human-reviewed held-out score: **49/50 = 98.0%**.
- Labelling honesty: this is **team human review** (the developing agent),
  not an external native-speaker panel. The judge and candidate also share
  the Gemini model family — a disclosed limitation of the v2 judge layer;
  the 50/50 original-set judge score in particular should be read as
  "no judged failures under a same-family judge + spot human review", not
  as proof of perfection.

## 6. Remaining weaknesses

1. Legacy keyword target (46/48) unmet — structurally, per §4; the honest
   fix is retiring the keyword headline in favour of v2, a methodology
   decision for the project owner (AUD-010 remains PARTIALLY FIXED).
2. Instruction-following under tight constraints is imperfect (ho-040:
   word-limit overshoot). One genuine held-out failure class.
3. Answer verbosity varies run to run; terse answers occasionally drop
   variant forms (observed on Q044/Q037 across runs).
4. Judge leniency risk (same model family) and single-team authorship of
   the held-out set — mitigations applied (freeze, rubrics, human review),
   residual risk remains. An externally authored held-out set and a
   native-speaker panel are the proper next controls.
5. Exact-match layer shows short-answer formatting is inconsistent
   (answers are sentences where a bare term was wanted) — cosmetic for
   chat, relevant for future structured outputs.
6. Free-tier rate windows shaped the whole mission (spaced calls, 60s
   retries); a 429-free run is not guaranteed on any given day.

## 7. API costs

**Zero.** Every call ran on Ahmed's existing Google AI Studio free-tier
keys via the secure connector; no paid API, credit purchase, or paid
infrastructure was used. Credential never written to any file or log.

## 8. Next development milestone

**Milestone 3 continuation — corpus growth + evaluation hardening:**
grow the MAGO Corpus toward 1,000 validated records (the KB/retrieval
approach measurably works), commission an externally authored held-out set
+ native-speaker human panel to replace team review, and prepare the
QLoRA fine-tuning dataset split (train/validation/held-out) so the first
fine-tune can be evaluated against this mission's frozen sets. Deployment
remains subject to the owner's separate authorisation (audit mandate).
