# MAGO Benchmark

**Target: 500 manually reviewed questions.** This MVP ships a **50-question seed** — no result beyond what `evaluate.py` actually measures is claimed anywhere.

## Categories
Derja comprehension · Tunisian culture · Arabic · French · English · mathematics · programming · logical reasoning · translation · multilingual code-switching.

## Methodology
- Identical questions + identical scoring for every model compared.
- Seed scoring: keyword match (passes if ≥ half of `expected_keywords` appear, case-insensitive; empty keyword list = manual review, scored 0 automatically and flagged).
- Human review required before any published comparison; publish the questions, prompts, raw outputs and scoring code with any result.
- **Never manufacture results.** The demo provider is expected to score low — it is a canned-response stub, and its measured score is reported as-is in `BUILD_REPORT.md`.
