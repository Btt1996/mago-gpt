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
