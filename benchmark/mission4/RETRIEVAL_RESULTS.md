# Mission 4 Phase 2 — Corpus Merge & Retrieval Measurement

Date: 2026-12-06 · Repo state: branch `mission4a`, **nothing committed**
(this phase's outputs are working-tree files, per instructions).

## 1. Validation of the incoming batches

Scripted validation (JSON per line, required schema fields
`id/topic/text/tags/source/license`, ID uniqueness, normalised-topic
duplicates across files, exact-text duplicates) over all three files
(24 + 301 + 317 = 642 records):

- **Problems found: none.** Every line parses, every record carries the
  full schema, all 642 IDs are unique across the three files, no topic
  appears in more than one file, no exact text duplicates.
- Note (not a problem): batch B reuses 19 topic labels across its 317
  records (e.g. `derja-vocab-verbs` ×46) — topic is a category there, not
  a key. Batch A and the original KB use one topic per record.
- No mechanical fixes were needed, so none were applied.

## 2. Merge

- Backup of the pre-merge KB: `/tmp/knowledge_base_24.jsonl` (24 records).
- Merged `corpus/knowledge_base.jsonl`: **625 records**
  = 24 original + 285 batch A + 316 batch B.
- **Held out: 17 `needs-review` records** (16 batch A, 1 batch B) →
  `corpus/needs_review.jsonl`. They are **not** in the retrievable KB;
  retrieval only reads `knowledge_base.jsonl` (+ the seed overlay), and a
  regression test asserts their absence from the loaded corpus.
- Final counts by `verification_status`: **verified 340 ·
  authored-example 261 · original pre-status records 24**. Area totals
  are in `corpus/KNOWLEDGE_BASE.md`. `corpus/README.md` states no KB
  counts (only the unchanged 40 seed records), so it was not edited.

## 3. Labelled test set

`benchmark/mission4/retrieval_queries.jsonl` — **64 queries authored for
this phase**: 48 relevant (each labelled with acceptable relevant record
IDs; alternatives covering the same fact all count) + 16 irrelevant
(France/Paris, Python, Tokyo weather, bitcoin, cricket, …). Languages
mix English, French, Arabic, Derja and Arabizi; areas span geography,
history, vocabulary, idioms, food/culture and institutions. Queries are
phrased as natural questions, not copied record text.

## 4. Method

`benchmark/mission4/measure_retrieval.py` copies the KB file under test
alone into a temp dir (`MAGO_CORPUS_DIR`) and scores
`app/retrieval.retrieve_records` at the production top-k (**k = 2**):

- **precision@k** — retrieved slots that are labelled-relevant ÷ all
  retrieved slots (relevant queries only).
- **recall@k** — share of relevant queries with ≥1 labelled record in
  the top-k (success@k; expected sets are any-of alternatives, so
  per-record recall against the full set would be meaningless at k=2).
- **false-injection rate** — share of irrelevant queries that retrieved
  anything (production would inject that context into the prompt).

Per-query detail: `retrieval_before.json`, `retrieval_after.json`,
`retrieval_after_tuned.json` in this directory.

**This labelled set is the only tuning signal used. The sealed benchmark
sets (`benchmark/mission3/`, held-out included) were never consulted for
the merge, the queries, or the threshold decision.**

## 5. Results

| Run | KB records | Threshold | precision@2 | recall@2 | false-injection |
|---|---|---|---|---|---|
| BEFORE (pre-merge KB, then-production threshold) | 24 | 2.0 | 0.1429 | 0.1667 (8/48) | 0.2500 (4/16) |
| AFTER merge, untuned | 625 | 2.0 | 0.5895 | 0.9792 (47/48) | **0.8125 (13/16)** |
| AFTER merge, tuned (now production) | 625 | **5.0** | **0.6420** | **0.9375 (45/48)** | **0.2500 (4/16)** |

Threshold sweep on the merged KB (same script, `--min-score`):
3.0 → P 0.5914 / R 0.9583 / FI 0.6875 · 4.0 → P 0.6279 / R 0.9583 /
FI 0.3750 · 5.0 → table above · 6.0 → P 0.6486 / R 0.8542 / FI 0.2500.

## 6. Threshold decision

The untuned merge was a recall triumph and a precision-of-context
failure: with 625 records, generic words ("capital", "first president",
"France") score ≥2 against *some* record for 13 of 16 irrelevant
queries. Scores are integral (weights 1/2 × token counts), so every
threshold in (4, 5] is equivalent; **5.0 was chosen as the smallest step
that restores the pre-merge false-injection rate (0.25)**, at a cost of
2 relevant queries (recall 0.9792 → 0.9375) while *raising* slot
precision. Implemented as the new `MIN_SCORE` default in
`apps/api/app/retrieval.py`, plus a `MAGO_RETRIEVAL_MIN_SCORE` env
override and an id-returning `retrieve_records()` helper (both minimal,
backwards-compatible; `retrieve()` behaviour otherwise unchanged).

Remaining failures at the tuned threshold, for the record:

- Relevant queries with no labelled hit (3/48): rq-13 (Arabic query
  about Gabès — Arabic tokens only match tags, score < 5), rq-28
  ("to wait" — retrieved two near-miss Derja records), rq-33 (Arabic
  «ما فمّاش» — score 3 at the old threshold, filtered at 5.0). All three
  are Arabic/Arabizi-script matching weaknesses of the tokeniser, not
  missing knowledge.
- Irrelevant queries still injected (4/16): iq-01 (capital of France),
  iq-05 (first US president), iq-06 (Australia wildlife), iq-14
  (pyramids/Nile) — each shares strong topic words with a real Tunisian
  record; a threshold alone cannot separate these without semantic
  scoring.

## 7. Tests

New: `apps/api/tests/test_retrieval_mission4.py` (4 tests — merged KB
loads with unique IDs, needs-review records absent from file *and*
loaded corpus, expected records returned for 3 labelled queries,
nothing injected for 3 irrelevant queries).

Full API suite: **52 passed** (`/tmp/mago-venv/bin/python -m pytest`
in `apps/api`) — the previous 48 all still green, including the
Mission 3 retrieval tests at the new threshold.

## 8. Limitations

- The labelled set (n = 48 relevant / 16 irrelevant) was **authored by
  the same team** that built the KB; queries name their subject (as real
  user questions do), which flatters a token-overlap retriever. Treat
  these numbers as a regression gauge, not an unbiased quality estimate.
- Measurement loads the KB **alone**; production retrieval also overlays
  `corpus/data/seed_examples.jsonl` (40 records, no IDs), which can only
  add injections — production false-injection may be slightly higher.
- precision@k is slot precision against any-of labels; a second-slot
  near-neighbour (e.g. the neighbouring governorate) counts as a miss
  even when top-1 is correct — most relevant queries do have the
  labelled record at rank 1 (see per-query JSON).
- Small n: one irrelevant query = 6.25 points of false-injection rate.
