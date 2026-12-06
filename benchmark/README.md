# MAGO Benchmark

**Target: 500 manually reviewed questions.** This MVP ships a **50-question seed** — no result beyond what `evaluate.py` actually measures is claimed anywhere.

## Categories
Derja comprehension · Tunisian culture · Arabic · French · English · mathematics · programming · logical reasoning · translation · multilingual code-switching.

## Methodology
- Identical questions + identical scoring for every model compared.
- Seed scoring: keyword match (passes if ≥ half of `expected_keywords` appear, case-insensitive; empty keyword list = manual review, scored 0 automatically and flagged).
- Human review required before any published comparison; publish the questions, prompts, raw outputs and scoring code with any result.
- **Never manufacture results.** The demo provider is expected to score low — it is a canned-response stub, and its measured score is reported as-is in `BUILD_REPORT.md`.

## Results log

| Date | Provider / model | Questions | Auto-scored | Passed | Score | Notes |
|---|---|---|---|---|---|---|
| 2026-12-06 | demo (canned stub, offline) | 50 | 48 | 14 | **29.2%** | Baseline. Not a model. |
| 2026-12-06 | gemini / `gemini-3.5-flash-lite` (Google AI Studio free tier) | 50 | 48 | 41 | **85.4%** | Full run, 0 errors, calls spaced 7s for the free-tier rate window. Raw per-question answers: `results/gemini-2026-12-06.json`. |
| 2026-12-06 | gemini / `gemini-3.5-flash-lite` — Mission 3 (improved prompt+retrieval) | 50 (original) | 48 | 43 | **89.6%** | Keyword scorer (legacy, unchanged). Plus v2: judge 50/50; sealed held-out set judge 96.0%, human-reviewed 98.0%. See `mission3/MISSION3_REPORT.md`. |
| 2026-12-06 | gemini — Mission 3, expanded set (never optimised against) | 150 | 148 | 128 | **86.5%** | Keyword scorer only; original-50 subset of this run = 43/48. |

Gemini per-category (2026-12-06): derja 7/7 · math 7/7 · coding 4/4 · logic 3/3 · english 2/2 · institutions 2/2 · culture 7/8 · translation 3/4 · code_switching 2/3 · french 2/3 · arabic 1/2 · geography 1/3. Weakest area: Tunisian geography — exactly what MAGO Corpus is meant to fix. 2 questions (mago-bench-012, -048) have no keywords and remain manual-review for every provider.
