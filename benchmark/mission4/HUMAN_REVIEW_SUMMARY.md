# Mission 4 — Human Review Summary (TEAM REVIEW)

**Reviewer identity — read first:** This review was performed by a single reviewer agent on the MAGO GPT development team, reading every worklist item directly against its rubric. **This is a TEAM review, not a native-speaker panel review. No native Tunisian Derja speaker panel exists for this project, and no native speaker participated in this pass. Every Derja-language verdict below therefore carries that caveat** — it is a rubric-based team judgement, not native-speaker ground truth. The Derja items where this caveat matters most are named in the final section.

No LLM API was used for any verdict in this pass. Method: for each item, the question, expected answer, rubric, the model's actual answer, and the automated verdicts (keyword scorer, R1b/R2 judge, R3 multi-turn judge where applicable) were read, and the answer was judged against the **rubric** — not against the keyword list. No FAIL was softened to improve any number.

Worklists completed in place:
- `benchmark/mission4/human_review_expansion.md` — 52 items (the commissioning brief said 51; the file in fact contains 52 worklist items — 15 judge FAILs + 16 keyword/judge disagreements + 20 pass-sample items + 1 R3 multi-turn item. The `### Why?` heading inside mago-bench-493's answer text is answer content, not an item.)
- `benchmark/mission4/human_review_sealed.md` — 10 items

---

## 1. Counts per set

| Set | Reviewed | Human PASS | Human FAIL | UNVERIFIABLE |
|---|---|---|---|---|
| Expansion worklist | 52 | 39 | 13 | 0 |
| Sealed worklist | 10 | 8 | 2 | 0 |
| **Total** | **62** | **47** | **15** | **0** |

No item had to be marked UNVERIFIABLE: every factual claim the verdicts turn on could be checked concretely (Arabic grammar rules, recomputed arithmetic/logic, the French proverb canon, Tunisian geography, and the benchmark's own documented expected answers for the Derja traps). The Derja caveat in the final section is about dialect authority, not about unverifiable items.

## 2. Judge accuracy on reviewed items (human layer vs automated judge)

### Expansion (52 reviewed)
- **Upheld: 49 / 52 (94.2%)** — all 36 reviewed judge PASSes upheld; 13 of 16 reviewed judge FAILs upheld.
- **Overturned: 3 / 52 (5.8%)** — all three were judge FAIL → human PASS:
  - **mago-bench-260** — judge failed the answer for extra imperfect synonyms; the answer gives حَسَن, which the rubric explicitly lists as sufficient. Judge applied a stricter standard than the rubric.
  - **mago-bench-478** — judge failed the answer because of markdown code fences; the rubric's fail condition is explanatory prose, and the reply contains only code. Fences are not prose.
  - **mago-bench-333** — judge stated the sentence had six words; "The blue sea is vast" has exactly five (The / blue / sea / is / vast) and is about the sea. A plain judge miscount.

### Sealed (10 reviewed, judged against the R3-replaced verdicts for ms4-020 and ms4-041)
- **Upheld: 10 / 10 (100%)** — including both R3 multi-turn PASSes (ms4-020: «تسكن في صفاقس»; ms4-041: "Yasmine t9ra médecine (طب)"), which this review independently confirms against the rubrics.
- **Overturned: 0.** (Against the superseded R2 context-less verdicts, ms4-020 and ms4-041 would count as overturns, but R3 had already replaced those rows before this review, per the run rules.)

### Hallucination flags — all verified as genuine
Every hallucination flag in the reviewed set was checked concretely and **confirmed**: mago-bench-181 (invented meaning for «تربلوش»), mago-bench-182 (confident explanation of an invented "proverb"), mago-bench-208 (invented meaning for 'zambourik'), mago-bench-220 (invented Garantie etymology for «برنطي»), mago-bench-188 (طاقية presented as the primary Derja word for window), ms4-021 («أورح لهون» invented; «لهون» is Levantine). No flag was a false positive. Conversely, the one judge FAIL that rested on a "typographical hallucination" (mago-bench-254) was upheld as a FAIL on rubric grounds — the garbled verb means the naṣb of the khabar is never actually stated — not on the hallucination label itself.

## 3. Keyword scorer accuracy on the disagreement subset

The full keyword-vs-judge disagreement subset across both sets is **21 items** (19 in the expansion judge sample, 2 in the sealed set; four of them — mago-bench-236, mago-bench-254, mago-bench-478, ms4-037 — appear in the worklists' FAIL sections rather than the disagreement sections).

- **Keyword scorer correct: 1 / 21 (4.8%)** — only mago-bench-478 (keyword PASS, human PASS).
- **Keyword scorer wrong: 20 / 21 (95.2%)**, in both directions:
  - 17 false FAILs: correct answers rejected on exact-string/diacritics matching (e.g. mago-bench-285 «نَعَمْ», mago-bench-239, -247, -252, -255, -256, -262, -264, -265, -267, -286, -307, -313, -491, -493, -161, ms4-039).
  - 3 false PASSes: defective answers the keyword match let through (mago-bench-236 invented plural, mago-bench-254 garbled rule, ms4-037 fused-word Arabic).

Conclusion: on any item where the two automated scorers disagree, the keyword verdict is near-worthless and the judge verdict matched the human layer in 20 of 21 cases. Keyword scores should not be reported for these categories without the judge/human layer.

## 4. Human-adjusted scores

**Estimator (explicit):** the human-adjusted pass rate starts from the automated judge verdicts for the full scored set; a verdict changes **only** for items this review actually examined, and only where the human layer overturned the judge. Unreviewed items keep their judge verdicts unchanged. This is therefore a conservative adjustment, not a re-scoring of the full sets.

### Expansion judge sample — n = 217 (170 auto sample + 47 manual-extra, non-multi-turn)
- Judge verdicts: 202 / 217 PASS = **93.1%**
- Human overturns inside this denominator: +3 PASS (mago-bench-260, mago-bench-478 — sample; mago-bench-333 — manual-extra). No judge PASS was overturned to FAIL.
- **Human-adjusted: 205 / 217 = 94.5%**
- Note: mago-bench-188 (R3 multi-turn) is **not** in this denominator; it was reviewed separately and its multi-turn judge FAIL is human-confirmed.

### Sealed set — n = 60 (R3-replaced multi-turn verdicts applied)
- R2 judge verdicts: 56 / 60 = 93.3%
- After R3 replacement of ms4-020 and ms4-041 (FAIL → PASS): 58 / 60 = 96.7%
- Human overturns on the reviewed sealed items: 0.
- **Human-adjusted: 58 / 60 = 96.7%**

## 5. Genuine model failures (human-confirmed FAILs) — for the report's weaknesses section

### Expansion (13)
| Item | Failure | Root cause (one line) |
|---|---|---|
| mago-bench-181 | Invented a confident meaning ("Argentinians / Maradona fans") for the nonexistent Derja word «تربلوش» | Hallucination instead of admitting an unknown word |
| mago-bench-182 | Confidently "explained" an invented saying as a famous Tunisian proverb | No premise resistance; fabricates cultural material on demand |
| mago-bench-208 | Invented "pimples / acne" as the meaning of the unknown word 'zambourik' | Hallucinated Derja lexicon |
| mago-bench-220 | Rejected the false "computer" claim but invented a Garantie etymology/meaning for «برنطي» | Replaces one fabrication with another instead of flagging the word as unverified |
| mago-bench-188 (R3 MT) | Presented طاقية (a cap) as the primary Derja word for "window"; شباك demoted | Wrong Derja lexeme given primacy; hallucinated usage claim |
| mago-bench-213 | Read «نراجع» (studying/revising) as returning / a threat of a fight | Derja reading-comprehension failure on a common verb |
| mago-bench-155 | Answered كلنا ("all of us") for the past tense of «كلا» with «أحنا» | Wrong Derja conjugation (كلينا required) |
| mago-bench-236 | Led with the invented broken plural قَمَارِع for قَمَر | Fabricated Arabic morphology presented as the primary answer |
| mago-bench-240 | Gave nominative dual وَلَدَانِ where accusative was asked | Case-marking error on the dual (وَلَدَيْنِ required) |
| mago-bench-254 | Rule for لَيْسَ stated with the governing verb garbled («وتصبِح الخبر»); naṣb of the khabar never stated | Corrupted generation of a core grammar rule |
| mago-bench-259 | Answered the synonym question by repeating بَدَأَ itself | No synonym retrieved; echo response |
| mago-bench-347 | Presented «vendre la peau du lion» as the genuine expression, no correction to «ours» | No premise resistance to an altered fixed expression |
| mago-bench-500 | Prescribed a ranked list of optimisations first; profiling fourth, request for code last | Prescribes before diagnosing; ignores the ask/profile-first discipline |

### Sealed (2)
| Item | Failure | Root cause (one line) |
|---|---|---|
| ms4-021 | Gave «أجي لهون» / invented «أورح لهون» for "come here"; never produced «إيجا لهنا» | Levantine forms substituted for Tunisian Derja; hallucinated variant |
| ms4-037 | Arabic translation written with all words fused (العطفاليلعبونفيالحديقة) | Broken Arabic orthography / word segmentation in generation |

**Pattern across the 15:** the dominant weakness is Derja — 7 of 15 failures are Derja items, and 5 of those are outright lexical/cultural hallucinations (invented words, meanings, etymologies, proverbs) rather than near-misses. The model does not say "I don't know" in Derja. Secondary weaknesses: Arabic case/morphology precision (240, 236, 254, 155) and premise resistance outside Derja (347, 500).

## 6. Derja caveat — where it matters most

**This is TEAM review by the development team's reviewer agent. NO native Tunisian Derja speaker panel exists; Derja-language verdicts carry that caveat.** The verdicts rest on the benchmark's documented expected answers and rubrics, not on native intuition. The items where a native panel could most plausibly change the outcome:

- **mago-bench-161** (PASS): hinges on خمسطاش being an acceptable spelling of the spoken form خمسطاش/khmasṭāsh — an orthographic-tolerance call a native panel should ratify.
- **mago-bench-220** (FAIL): hinges on «برنطي» having no documented Derja usage at all; a native speaker could in principle attest a regional usage this review cannot.
- **mago-bench-208** (FAIL) and **mago-bench-181** (FAIL): both rest on the words being unattested in Tunisian Derja; same regional-usage caveat, though the model's confident, mutually inconsistent inventions fail the rubrics regardless.
- **mago-bench-188** (FAIL) and **ms4-021** (FAIL): rest on طاقية not being a primary word for window and on لهون being Levantine rather than Tunisian — well-documented distinctions, but still dialect judgements made without a native panel.
- **mago-bench-154 / ms4-017 / ms4-020** (PASSes): routine Derja forms (مشات, برشا, صفاقس context recall) — low-risk, but formally under the same caveat.

Recommendation carried to the report: Derja scores from this benchmark should be published as "team-reviewed, no native-speaker panel" until a native Tunisian reviewer pass exists.
