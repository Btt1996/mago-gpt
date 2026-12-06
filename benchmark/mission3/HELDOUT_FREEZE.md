# Held-Out Test Set — FREEZE RECORD

**File:** `benchmark/mission3/heldout_questions.jsonl` (50 questions, ho-001…ho-050)
**SHA-256:** `765e3b569500d0f56ffe98caff4b924673eaefd5a997315a8ae4f51a2bb2c579`
**Frozen:** 2026-12-06, before any Mission-3 optimisation work began.

## Rules

1. This set is **never** used for prompt optimisation, retrieval/KB design, or
   generation-parameter tuning. Optimisation decisions may cite only the
   BASELINE failure analysis (`BASELINE_ANALYSIS.md`) and general knowledge.
2. It is evaluated **once**, at the end of Mission 3, with evaluation v2 +
   human review. The result is reported whatever it is.
3. Any post-freeze edit invalidates the freeze: the hash above must match the
   file at evaluation time (the v2 runner verifies and logs it).

## Composition

Geography ×8, Arabic grammar/morphology ×7, Derja ×5, translation ×5,
code-switching ×3, Arabizi ×3, culture ×5, instruction-following ×4,
hallucination traps ×4, math ×2, French ×2, English ×2. Extra weight sits on
the baseline's weak categories (geography, Arabic, translation,
code-switching), as specified by the mission.

## Second-pass review (independence control)

Each question was re-read in a separate pass after authoring, checking the
factual correctness of the expected answer (governorate count = 24; Sfax =
east coast & second city; Medjerda = principal river through Béja; Cap Bon =
north-east; Djerba = Gulf of Gabès; independence 1956; Dido/Elissa; brik;
all Arabic plurals/dual/conjugations; all translations). **Drops: 0** — no
question had to be removed or corrected.

## Disclosed limitation

The held-out set was authored by the same team (this agent) that performs the
optimisation — it is *not* an external native-speaker panel. Mitigations:
freeze-before-optimisation (this record + hash), the no-citation rule above,
rubric-based judging, and human review of results. An externally authored
held-out set remains a recommended future control (see MISSION3_REPORT).
