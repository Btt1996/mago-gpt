# Mission 3 — Baseline Analysis (written BEFORE any change)

**Date:** 2026-12-06 · **Baseline run:** `benchmark/results/gemini-2026-12-06.json`
(provider gemini, model `gemini-3.5-flash-lite`, original keyword scorer in
`benchmark/evaluate.py`, unchanged). **Baseline: 41/48 auto-scored = 85.4%**,
2 manual-review (mago-bench-012, mago-bench-048), 0 errors. Per-category
(published): derja 7/7, math 7/7, coding 4/4, logic 3/3, culture 7/8,
geography 1/3, arabic 1/2.

Method: every failed question below was re-read against its **actual recorded
answer** in the results file. Root cause classes: model-knowledge-gap /
model-reasoning / arabic-grammar / prompt-or-instruction / generation-params /
scorer-artifact (answer actually correct, keyword formula failed it — proven
from the recorded text).

## The 7 failures

### mago-bench-010 — culture — keywords [zitouna, ez-zitouna, zaytuna]
- **Actual answer:** "The historic medina university in Tunis is **Al-Zaytuna
  University** (جامعة الزيتونة). Founded in the 8th century…" — **correct.**
- **Why it failed:** only `zaytuna` matched (inside "Al-Zaytuna"); the scorer
  needs ≥2 of 3 listed *alternative surface forms* of the same name.
- **Root cause: scorer-artifact** (AUD-010 flaw 2: synonym lists scored as
  conjunctions — the audit itself cited this exact question).

### mago-bench-011 — arabic — keywords [كتب]
- **Actual answer:** "جمع كلمة كتاب هو **كُتُب**…" — the primary answer كُتُب is
  **correct** (standard broken plural of كتاب).
- **Why it failed:** the answer is fully vowelised (كُتُب); the bare keyword
  كتب is not a substring of the diacritic-interleaved text, so 0 hits.
- **Root cause: scorer-artifact** (diacritic sensitivity of substring match).
  Secondary note (model): the answer adds rare/dubious extra plurals (أَكْتُب,
  كُتُبَات) — over-generation worth discouraging via instruction (answer the
  question, don't pad with rare forms), but the scored answer was right.

### mago-bench-013 — french — keywords [yaichek, يعيشك, ye3aychek]
- **Actual answer:** lists "Barakallahu fik", "Yatik essaouha" (sic), and
  French "Merci" — **يعيشك, the canonical everyday Derja word for "merci",
  never appears.** 0 keyword hits, and this time the miss is real.
- **Root cause: model-knowledge-gap** (Derja core-vocabulary prioritisation:
  the model reached for formal/religious formulas instead of the everyday
  word). This is the one unambiguous genuine quality failure in the set.

### mago-bench-029 — code_switching — keywords [plan, objectif, تنظيم, خط]
- **Actual answer:** (Arabizi Derja) "Aham haja ki tebda projet jdid, hia el
  **planning** wella el foumda…" — names planning + setting priorities.
- **Why it failed:** `plan` matched (inside "planning") = 1 hit; needs ≥2 of 4
  *alternatives for one concept* ("one thing" was asked for).
- **Root cause: scorer-artifact** (synonym conjunction), with a quality note:
  the Derja is garbled in places ("el foumda") — fluency, not content, is the
  real weakness here.

### mago-bench-032 — geography — keywords [north-west, northwest, north west]
- **Actual answer:** "Béja is in the **north-west** (الشمال الغربي) of
  Tunisia." — **correct, verbatim keyword present.**
- **Why it failed:** 1 hit of 3 alternative spellings; needs ≥2.
- **Root cause: scorer-artifact.** The published "geography 1/3" is, for this
  item, an instrument error, not a knowledge error.

### mago-bench-033 — geography — keywords [est, orientale, east]
- **Actual answer:** "Sousse se trouve sur la **côte est** de la Tunisie…"
  — **correct.**
- **Why it failed:** `est` = 1 hit of 3 alternatives; needs ≥2.
- **Root cause: scorer-artifact** (same as Q032). Both geography "failures"
  are artifacts; the model's recorded geography answers were both right.

### mago-bench-047 — translation — keywords [ye3aychek, يعيشك, barsha]
- **Actual answer:** offers "Barakallahu fik", "3aychik" (عيشك), and "Merci
  barcha" (مرسي برشا) — semantically a correct rendering of "Thank you very
  much", but never in the exact expected forms: `ye3aychek` (it wrote
  3aychik), `يعيشك` (it wrote عيشك without the initial ي), `barsha` (it wrote
  the transliteration "barcha" and the Arabic برشا, neither equal to the
  Latin keyword "barsha"). 0 hits.
- **Root cause: mixed — scorer-artifact (transliteration/spelling variants:
  barcha vs barsha, 3aychik vs ye3aychek) + prompt-or-instruction** (leading
  with the single most canonical form, يعيشك برشا / "ye3aychek barcha", would
  have been both better UX and a match).

## Baseline summary (honest)

| Class | Count | Questions |
|---|---|---|
| Scorer-artifact (answer correct) | 5 | 010, 011, 029, 032, 033 |
| Genuine model gap | 1 | 013 |
| Mixed artifact + instruction | 1 | 047 |

**Implication, stated plainly:** the model's *semantic* baseline on this set
is approximately 46–47/48 (≈96–98%), while the *keyword* baseline is 85.4%.
Mission 3 therefore has two distinct jobs, and conflating them would be
dishonest:
1. Fix the one genuine gap class (Derja core vocabulary first-answer
   prioritisation, Q013/Q047 pattern) and the fluency/over-generation notes —
   via general system instructions and general corpus knowledge, never via
   benchmark answers.
2. Measure truthfully with evaluation v2 (exact-match + rubric judge + human
   review) and a sealed held-out set, and report the keyword number as the
   legacy instrument it is. A general answer-style rule — give the key term in
   its canonical form plus common script/transliteration variants, as a good
   multilingual assistant should — is expected to raise the legacy keyword
   score as a *side effect*; that effect will be disclosed, not hidden, and
   the v2 semantic numbers are the primary claim.
