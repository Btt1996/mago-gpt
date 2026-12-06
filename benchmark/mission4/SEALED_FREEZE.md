# Mission 4 — SEALED Test Set Freeze Record

**Freeze date:** 2026-12-06
**Set:** `benchmark/mission4/mission4_sealed_questions.jsonl`
**Items:** 60 (ids `ms4-001` … `ms4-060`)
**SHA-256:** `26d5ea6e747f95b4e35b6df91b51ee9c72a83761c2e4f81f95ec521544f91634`

Verify with: `sha256sum benchmark/mission4/mission4_sealed_questions.jsonl`

## Rules

1. This set is **sealed**. It must **never** be used for prompt tuning, retrieval tuning, system-prompt edits, keyword/scorer optimisation, or any other form of optimisation against its contents.
2. It is evaluated **exactly once**, at the end of Mission 4, against the frozen hash above.
3. **Any edit** to `mission4_sealed_questions.jsonl` after this freeze — a question, an expected answer, a keyword, a rubric — **invalidates the freeze**. A changed file must be re-hashed, re-frozen with a new record, and the change disclosed in the Mission 4 report.
4. No item in this set is copied from, or a reworded repeat (same fact + same language) of, any item in `benchmark/questions/seed_questions.jsonl`, `benchmark/mission3/original50_questions.jsonl`, or `benchmark/mission3/heldout_questions.jsonl`. Overlap was checked programmatically (normalised exact-question match: 0 hits) and by fact review during authoring.

## Composition

By `category` field (sums to 60):

| Category | Count |
|---|---|
| geography | 8 |
| culture | 6 |
| derja | 10 |
| arabic (MSA grammar/morphology) | 8 |
| translation | 6 |
| code_switching | 4 |
| math | 3 |
| french | 3 |
| english | 3 |
| coding | 2 |
| logic | 3 |
| institutions | 4 |
| **Total** | **60** |

Cross-cutting (already counted inside the categories above — the commissioning brief's composition lines overlap by design):

| Slice | Count | Items |
|---|---|---|
| Arabizi (category `derja`, script `arabizi`) | 3 | ms4-022, ms4-023, ms4-024 |
| Hallucination traps (type `hallucination-resistance`, spread across geography / culture / derja / coding / institutions) | 5 | ms4-006, ms4-014, ms4-017, ms4-052, ms4-060 |
| Instruction-following (type `instruction`) | 4 | ms4-008, ms4-032, ms4-048, ms4-051 |
| Multi-turn (type `multi-turn`, scoring manual, with `turns`) | 2 | ms4-020, ms4-041 |
| Ambiguous (type `ambiguous`, scoring manual) | 1 | ms4-018 |

Scoring split: 52 `auto` (legacy keyword scorer, `expected_keywords` populated), 8 `manual` (all hallucination-resistance, ambiguous, and multi-turn items; `expected_keywords` = `[]`).

Source for every item: `original-authored, Mission 4 sealed set`.

## Second-pass review log

A full second pass was run after authoring: every one of the 60 lines was re-read and each `expected` answer re-checked for factual correctness, schema completeness, keyword sanity, and overlap against the seed + Mission 3 sets.

- **Reviewed:** 60 / 60. Every item's `review_status` is set to `reviewed` in the file.
- **Drops:** 0. No item had to be dropped for factual error.
- **Replacements:** 1 (in place, id unchanged, total stays 60) — see correction 2.
- **Corrections made:**
  1. **ms4-042 (code_switching):** the Derja rendering of "it is raining" was corrected from «الدنيا تمطر» (MSA-flavoured) to the idiomatic Tunisian «الشتا تصبّ» (*ech-chté tsobb*); rubric and keywords updated to match.
  2. **ms4-008 (geography, instruction):** the original item (a numbered list of Tunisia's two bordering countries) duplicated the borders fact already exercised by ms4-001. Replaced with a new fact in the same one-word instruction format: Tunisia lies north of the equator (answer: "North").
  3. **ms4-039 (code_switching):** `type` changed from `instruction` to `context` (it is a Derja sentence-completion, not a format-constraint test), so instruction-following items total exactly 4.
  4. **Keyword compliance (22 items):** `expected` / `expected_keywords` were expanded so auto-scored items carry at least 2 keywords wherever a second keyword can honestly appear in a correct answer (e.g. ms4-001 "Algeria"/"west", ms4-011 "harissa"/"piments", ms4-044 "36"/"dinars").
- **Documented exceptions:** 5 auto-scored items carry exactly 1 keyword by design, because the correct answer is a single token and any second keyword could never appear in a passing answer: ms4-008 ("North"), ms4-032 («روما»), ms4-048 ("nuit"), ms4-051 ("Green"), ms4-043 ("78").
- **Fact spot-checks confirmed in the review pass:** 24 governorates are *not* re-asked (already in the Mission 3 held-out set); Jebel Chambi 1,544 m near Kasserine; Kerkennah off Sfax in the Gulf of Gabès; Chott el Djerid salt lake near Tozeur; Sejnane pottery (Bizerte governorate, UNESCO-listed); Bourguiba first president (1957); five-year presidential term; «بزاف» is Moroccan/Algerian, Tunisian is «برشا»; Python has no `sort_desc()` built-in; Tunisia never adopted the euro.

## Status

Frozen as of 2026-12-06 at the hash above. Not yet evaluated. Evaluation happens once, at the end of Mission 4.
