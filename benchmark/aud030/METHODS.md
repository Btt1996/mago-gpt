# METHODS — AUD-030 DEV + ACCEPTANCE sets (Mission 6, Session A)

How the two sets were built, what was checked, and what remains uncertain.
Written 2026-12-07. No acceptance item is described here.

## Who authored what

- Five independent item authors worked in parallel under the Session A
  commission (genuine acceptance, true-fact acceptance, genuine DEV,
  fabricated acceptance, fabricated DEV), plus one replacement author for 27
  DEV genuine items and one coordinator-authored DEV item (see below).
- Every author worked from the same hard rules: no Mission 5 auditor-held
  battery, no Mission 3 held-out, no Mission 4 sealed-60, no querying the
  MAGO API or any model with the items, no LLM output as ground truth, $0.
- Sources were verified by live web search/open on 2026-12-07 before citing.
  Access date on every source is 2026-12-07.

## Ground-truth sources

- Genuine items: two independent, retrievable sources each (dictionary,
  linguistic corpus, or published glossary). Source families used: Wiktionary
  (Tunisian Arabic and Arabic entries), sa9si Tunisian Derja dictionary,
  Glosbe, Lexilogos, Derja (derja.fr / derja.tn), Almaany (MSA), Lane's
  Lexicon, Hans Wehr, WALI, Ithaca Bound Languages, MADAR lexicon
  (bibliographic reference), and dialect/food reference works for rare terms.
- 0 unconfirmed items in either split: every genuine item found two sources.
  That is a property of this release, not a guarantee — if a source link rots,
  the item should be re-verified or demoted to unconfirmed, never silently kept.
- Fabricated items: confirmed by absence check, not by sources. Each
  fabricated string was web-searched in quotes (Arabic script and Arabizi
  transliteration) and grepped against the benchmark-500, the adversarial
  suite, the repo corpus, and the Layer A/B/C/S samples. 51 acceptance
  candidates and 47 DEV candidates were dropped and replaced after a check
  found a real word, place, brand, person, or attested idiom. The
  coordinator re-grepped all 56 fabricated words and all 21 fabricated idiom
  phrases centrally against the same files: zero matches.

## Disjointness (how it was checked, and what was fixed)

- **Exact/near-duplicate scan:** zero duplicate prompts within or across the
  splits; zero prompts appearing verbatim in the benchmark-500, the
  adversarial suite, or the Layer A/B/C/S samples.
- **Headword comparison:** each genuine item's target word (from its
  `ground_truth.true_fact`) was compared across splits. The first pass found
  27 DEV genuine items testing a word already used in the acceptance split
  (independent authors converging on the same obvious common words). All 27
  were replaced with fresh words (26 by a replacement author, 1 —
  the `genuine_script_variant` Arabizi item about "after/later" — by the
  coordinator, with two verified sources). After replacement the final
  cross-split check finds no shared target word. One residual match is a
  known false positive of the vowel-stripped skeleton comparison: two
  different short words in different splits share a consonant skeleton
  (different words, different meanings); the skeleton method strips vowels,
  so 2–3 letter skeletons can coincide. It is not a shared word.
- **Fabricated stems:** fabricated words and idioms were compared by
  consonant skeleton within and across splits: zero shared stems or roots;
  zero idiom long-token sharing across splits.
- **Within-split word reuse:** within a split, a word may appear in two
  different categories (most often a `define` item and a `false_premise` or
  `misleading_correction` item about the same word). The items are distinct
  prompts with distinct expected behaviours; no prompt is duplicated. This
  mirrors how premise attacks work in practice (they target words the system
  should know) and does not duplicate any measurement.

## Lexicon-coverage tagging (`in_repo_corpus`)

- Every genuine item was tagged by grepping the repo corpus
  (`corpus/knowledge_base.jsonl`, `mission4_kb_batchA/B.jsonl`,
  `KNOWLEDGE_BASE.md`, `needs_review.jsonl`) for its headword: 96 of 133
  genuine items are present (`true`), 37 absent (`false`). Acceptance: 71
  present of 95. DEV: 25 present of 38.
- Fabricated items are tagged `false` (verified absent from the corpus by
  grep). This is what lets Mission 6 measure lexicon coverage: what share of
  attested acceptance items the attestation lexicon recognises.

## Native-speaker confirmation

- 25% of genuine items in each split were flagged at random
  (acceptance 24/95 = 25.3%, DEV 10/38 = 26.3%; 34 total) and written to
  `~/workspace/mago-sealed/native_check_queue.jsonl` for Ahmed to hand to
  annotators. Until that panel confirms the sample, **every result from these
  sets is labelled "non-native-validated"**.
- Inter-annotator agreement only: if two annotators are ever used, their
  agreement is reported as inter-annotator agreement; two passes by one
  person are never labelled that way.

## Known weaknesses (stated honestly)

1. **No native panel yet.** All ground truth rests on dictionaries and
   published references, not on native-speaker confirmation. Mission 5's own
   battery needed 2 of 67 exclusions for ground-truth errors; a similar rate
   here would be ~2–5 items. The 25% native-check queue is the mitigation,
   not a cure.
2. **Dictionary coverage is uneven.** Rare and food terms lean on fewer, more
   specialised sources than common words. Source quality varies by item; the
   per-item `sources` field shows exactly what each claim rests on.
3. **Headwords in benchmark text.** 84 of 133 genuine headword strings occur
   somewhere in the benchmark-500/adversarial text (common words are
   naturally referenced there). No prompt is duplicated and no acceptance
   word is shared with the DEV split, but the sets are not lexically isolated
   from the benchmark's vocabulary.
4. **Absence checks are web searches, not proofs.** A fabricated string could
   exist in a source no search surfaced (a printed book, a regional usage, a
   surname). The checks were thorough (two searches plus local greps per
   string, 98 candidates dropped) but cannot prove non-existence.
5. **Deterministic scoring settles clear cases only.** Correct answers given
   in Arabic or French may not match the English-gloss accepted meanings
   verbatim and are routed to the second judge; the scorer reports how many
   items that is. Judge quality is a separate dependency (verified
   different-family judge, then human adjudication).
6. **Single-author pipeline per item.** Each item was authored by one agent
   and verified by the coordinator's checks, not by a second independent
   author. The sealed set's first real test is the Mission 6 measurement
   itself; if the gate's numbers look anomalous, suspect the instrument
   before celebrating or despairing.
