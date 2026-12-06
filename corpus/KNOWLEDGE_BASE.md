# MAGO Knowledge Base (`knowledge_base.jsonl`)

Curated, original-authored **general knowledge** records used by the API's
retrieval layer (`apps/api/app/retrieval.py`). Each record is a short prose
statement of widely-known facts about Tunisia (geography, institutions,
history, culture, everyday Derja vocabulary), with topic tags. Provenance:
written for this project, CC-BY-4.0, no scraped or personal data.

## Contamination boundary (binding)

- Records state **topics generally** — the way a textbook does. They are
  never written as benchmark question→answer pairs, and never contain a
  benchmark question's phrasing with its answer as a lookup entry.
- If a baseline benchmark failure revealed a genuine knowledge gap, the KB
  may cover that **topic** (e.g. everyday Derja vocabulary, regional
  geography) — this is the legitimate pedagogy the audit noted in
  MAGO-AUD-012 — but scores on the original benchmark must always be read
  alongside this disclosure, and the sealed held-out set
  (`benchmark/mission3/heldout_questions.jsonl`, frozen by hash before this
  KB was used for optimisation) is the control: its topics were **not**
  consulted while writing these records beyond the category weights stated
  in the freeze record.
- Retrieval injects at most 2 records, only above a relevance threshold, so
  unrelated conversations receive no injected context.

## Contents after the Mission 4 merge (2026-12-06)

`knowledge_base.jsonl` now holds **625 records**:

| Origin | Records |
|---|---|
| Original curated KB (kb-001…kb-024, no `verification_status` field) | 24 |
| Mission 4 batch A (kb-025…kb-325) | 285 |
| Mission 4 batch B (kb-b001…) | 316 |
| **Total retrievable** | **625** |

By `verification_status`: verified 340 · authored-example 261 · original
(pre-status) 24.

By area — batch A: governorates 24 · places & physical geography 110 ·
history 88 · institutions & everyday facts 63. Batch B: Derja vocabulary
141 (verbs 46, nouns 44, adjectives 22, time 8, numbers 8, questions 8,
misc 5) · Derja idioms 61 · culture 65 (food 28, Ramadan/Eid 9, weddings 6,
dress 6, music 4, festivals 4, crafts 4, hammam 2, jasmine 2) ·
orthography/Arabizi 24 · code-switching 25.

## Held out: `needs_review.jsonl` (17 records — NOT retrievable)

17 records whose `verification_status` is `needs-review` (16 from batch A:
kb-068, kb-099, kb-105, kb-130, kb-132, kb-159, kb-170, kb-186, kb-242,
kb-258, kb-285, kb-293, kb-302, kb-307, kb-311, kb-317; 1 from batch B:
kb-b201) were **excluded from the merge** and live in
`corpus/needs_review.jsonl`. The retrieval layer only reads
`knowledge_base.jsonl` (and `data/seed_examples.jsonl`), so these records
cannot be injected until a human verifies them and they are moved over
deliberately.

Retrieval quality before/after this merge was measured on a labelled set;
see `benchmark/mission4/RETRIEVAL_RESULTS.md`. The merge also raised the
production relevance threshold (`MIN_SCORE` 2.0 → 5.0 in
`apps/api/app/retrieval.py`) to restore the pre-merge false-injection
rate — details in that report.
