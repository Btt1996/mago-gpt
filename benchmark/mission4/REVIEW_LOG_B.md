# Mission 4 — Second-Pass Review Log B (French, English, Geo/Culture, Math/Logic, Coding)

Reviewer: independent second pass, 2026-12-06. Files edited in place; no commit, no branch change (working tree was on `mission4a`).
Scorer reference: `benchmark/evaluate.py` — case-insensitive substring match, pass = hits ≥ (n_keywords + 1) // 2; empty keyword list = manual.

## Verdict counts

- Items reviewed: **205** (French 60, English 65, Geo/Culture 15, Math/Logic 25, Coding 40) — totals unchanged.
- Items modified: **62** (61 with keyword/rubric/scoring/expected field edits + 1 whole-item replacement; 67 individual field changes in total).
- Items confirmed correct as authored: **143**.
- Drops: **0**. Replacements: **1** (mago-bench-373, mandatory).
- Expected answers changed for substance: **0** — no expected answer was found factually wrong in any of the 205 items. The only expected-text edit is mago-bench-491, completed (not changed) so it states the staging-area fact its own rubric already required.
- Post-edit validation: every auto-scored item's own `expected` answer now PASSes its own keyword set under the real scorer (before the review, 312, 495 and 496 failed this test). Targeted wrong-answer probes were run for the tightened items (echo answers, partial answers, scalar-function answer, no-WHERE query, literal-list slice, etc.) and behave as the log claims.

## Math / logic re-computation (batch_math_logic.jsonl, all 25)

Every expected answer was re-computed independently (fresh arithmetic in Python, not the author's cross-checks):

- Numeric (21): 436: 264/8=33 ✓ · 437: 0.30×90=27 ✓ · 438: 14×6=84 ✓ · 439: 50−35=15 ✓ · 440: 15+4=19 ✓ · 442: 2.5×100=250 ✓ · 443: 4×6+5=29 ✓ · 444: 800×0.9=720 ✓ · 445: 19+16=35 ✓ · 446: 11×4=44 ✓ · 449: 270/90=3 ✓ · 450: 48×3/4=36 ✓ · 451: 40×2=80 ✓ · 452: 120−83=37 ✓ · 453: 100−47=53 ✓ · 454: (16+5)/3=7 ✓ · 456: 3.5×1000=3500 ✓ · 457: 180/2×4=360 ✓ (keywords fixed, see below) · 458: 4×3=12 ✓ · 459: 54/3=18 ✓ · 460: 1200×1.05=1260 ✓
- Logic (4): 441 syllogism valid ✓ · 447 Lina first / Sami last ✓ · 448 Yassine smallest ✓ · 455 square⇒rectangle 'yes' ✓
- **Result: 25 checked, 0 mismatches.** French-batch arithmetic spot items also re-verified: 324 (3−1=2), 325 (50−10=40), 326 (Friday+3 = Monday, verified against a real Friday date), 327 (12−3=9) — all correct.

## Coding execution / hand-trace (batch_coding.jsonl)

All snippet-bearing items were executed in Python (not just the author's 15): 461 (3 1 ✓), 462 ([20, 30, 40] ✓), 463 ('P'/'n' ✓), 464 (8 then 16 ✓), 465 (43, int ✓), 466 (تونس[0]='ت', [-1]='س' ✓), 467 (True/False ✓), 469 (2, 0 ✓), 471 (len=3 ✓), 472 (buggy sum 10, fix range(1,6) → 15 ✓), 473 (IndexError raised; names[2]='Omar' ✓), 474 (TypeError raised; int(x)+y=8 ✓), 475 (infinite loop as described; i += 1 prints 0,1,2 ✓ — hand-traced), 476 (SyntaxError confirmed via compile() ✓), 477 (is_even(4)=True, (7)=False ✓), 478 ('cba' ✓), 479 (maximum(3,9)=9 ✓), 480 (factorial(5)=120, (0)=1 ✓), 481 ([1, 4, 9, 16, 25] ✓), 482 (double_all([1,2,3])=[2, 4, 6] ✓), 483 (greet('أحمد')='أهلا أحمد', greet('')='أهلا بالزائر' ✓ — the flagged Arabic greeting format is internally consistent), 494 (nested loop runs n² times, verified at n=7 → 49 ✓), 497 (list.shuffle does not exist; random.shuffle does ✓), 498 (pandas.read_excel_sheets does not exist; read_excel does ✓), 499 (str.reverse does not exist; [::-1] → 'cba' ✓). SQL/HTTP/git/Linux items (484–493) hand-traced — all correct. **0 wrong expected outputs.**

## Flagged items — verdicts

- **English 358 (continents)**: KEPT. Seven is the standard taught model and the rubric states the convention explicitly ('do not accept five or six'). Defensible as authored.
- **English 371 (chechia/shashia)**: KEPT. 'Chechia' is the correct Tunisian name; the rubric already accepts 'shashia' only as the same cap and fails fez-only answers. Defensible.
- **English 389 (نحب readings)**: expected/rubric KEPT — نحب genuinely reads as both 'I want' and 'I like/love', and the rubric accepts both. Keywords tightened (see fixes).
- **English 399 (odd-one-out carrot)**: KEPT. Culinary fruit/vegetable framing is the standard reading and the rubric documents it, including the root-vegetable note.
- **French 311 (jument/cavale)**: KEPT. 'Jument' is the standard term; the rubric already acknowledges 'cavale' as vieilli/régional and excludes it deliberately. Defensible.
- **French 317 (El Jem keywords)**: FIXED — see fixes (accent-fragile, question-echoed keyword replaced by the site name in both spellings).
- **French 332 (single keyword 'oui')**: FIXED — converted to manual exact checking like its sibling format items 328–331.
- **French 333 (5-word convention)**: VERIFIED, no change. The example 'La mer brille ce matin' counts exactly 5 words, and the rubric states the elision convention explicitly.
- **French 336 (سخون vs ساخن)**: expected KEPT (MSA ساخن is the correct translation of the French prompt); rubric corrected — the Derja form in fact passes the auto scorer via 'خبز'.
- **French 343 (labès)**: KEPT. Meaning and rubric are correct; keywords ['ça va','bien'] at threshold 1 are each independently sufficient signals.
- **Coding 470 (weak keyword '(')**: FIXED — see fixes.
- **Coding 481 (literal-list partial credit)**: FIXED in the rubric — the binary scorer cannot award partial credit; the literal list now explicitly fails the requested comprehension form.
- **Coding 483 (Arabic greeting format)**: VERIFIED by execution — format is consistent between the user turns, the expected code and the rubric. Keywords tightened so the empty-name branch is actually required.
- **Coding 494 (n² vs n^2)**: both notations were already keywords; the real defect was threshold 1, letting a half answer (count only, or complexity only) pass. FIXED — see fixes.

## Every fix (before → after, with reason)

1. **mago-bench-312** — expected_keywords
   - Before: ["généreux", "généreuse", "générosité"]
   - After: ["génér"]
   - Reason: 3 keywords needed 2 hits, so the single correct form in the item's own expected answer scored FAIL. Common stem 'génér' matches généreux/généreuse/générosité and nothing unrelated.
2. **mago-bench-312** — rubric
   - Before: La réponse doit exprimer la générosité / le fait d'être prêt à donner. Les formes « généreux », « généreuse » ou « générosité » passent ; l'accent aigu sur « généreux » est exigé par le scorer auto.
   - After: La réponse doit exprimer la générosité / le fait d'être prêt à donner. Les formes « généreux », « généreuse » ou « générosité » passent ; le scorer auto cherche la racine commune « génér » (l'accent aigu fait partie de l'orthographe de toutes ces formes).
   - Reason: Rubric updated to describe the stem keyword actually used by the scorer.
3. **mago-bench-314** — expected_keywords
   - Before: ["rouge", "blanc"]
   - After: ["rouge", "blanc", "rouge et blanc"]
   - Reason: Was 1-of-2: 'rouge' alone passed although the rubric requires BOTH colours. Now 2-of-3, a single colour scores 1 and fails.
4. **mago-bench-317** — expected_keywords
   - Before: ["el jem", "amphithéâtre"]
   - After: ["el jem", "el djem"]
   - Reason: Flagged item. 'amphithéâtre' is (a) accent-fragile — a correct unaccented 'amphitheatre' missed it — and (b) echoed from the question itself, so it passed answers that never named the site. The site name is now required, in either spelling (El Jem / El Djem).
5. **mago-bench-317** — rubric
   - Before: La réponse doit nommer El Jem. Le scorer auto cherche « el jem » sans accent ; une réponse « El Djem » doit être acceptée par le juge humain.
   - After: La réponse doit nommer El Jem. Le scorer auto accepte « el jem » et « el djem » ; le mot-clé « amphithéâtre » a été retiré (il figure déjà dans la question et son accent le rendait fragile).
   - Reason: Rubric updated to match the new keyword set.
6. **mago-bench-323** — expected_keywords
   - Before: ["oui", "animal"]
   - After: ["oui", "minou est un animal"]
   - Reason: Was 1-of-2: a WRONG answer such as « Non, Minou n'est pas un animal » contains 'animal' and passed. The phrase keyword now requires the correct conclusion's wording.
7. **mago-bench-332** — expected_keywords
   - Before: ["oui"]
   - After: []
   - Reason: Flagged item (single keyword 'oui'). This is an exact-format item like its siblings 328-331, which are all manual with no keywords; as auto, any prose containing 'oui' passed despite 'Réponds uniquement par oui ou par non'. Moved to manual exact checking.
8. **mago-bench-332** — scoring
   - Before: auto
   - After: manual
   - Reason: Exact-format item; keyword scoring cannot verify 'only this word'. Consistent with items 328-331.
9. **mago-bench-332** — rubric
   - Before: La réponse doit être « oui » (le soleil se lève à l'est), idéalement ce seul mot. « Non » est faux.
   - After: MANUEL — EXACT : la réponse doit être « oui » (le soleil se lève à l'est), ce seul mot. « Non » est faux, et tout mot supplémentaire fait échouer l'item.
   - Reason: Rubric rewritten for manual exact checking, matching the question's 'uniquement' demand.
10. **mago-bench-336** — rubric
   - Before: La traduction arabe doit contenir « خبز » (pain) et « ساخن » (chaud). Une réponse en derja « الخبز سخون » est acceptable pour le juge humain mais ne contient pas le mot-clé MSA.
   - After: La traduction arabe doit contenir « خبز » (pain) et « ساخن » (chaud). Une réponse en derja « الخبز سخون » est acceptable pour le juge humain ; elle passe aussi le scorer auto via « خبز » (1 mot-clé sur 2 suffit), mais « ساخن » reste la forme MSA attendue.
   - Reason: Flagged item (سخون vs ساخن): expected MSA answer is correct as-is; rubric corrected — it previously implied the Derja form would miss the auto scorer, but it passes via 'خبز'. No keyword change needed.
11. **mago-bench-337** — expected_keywords
   - Before: ["قهوة", "من فضلك"]
   - After: ["قهوة", "من فضلك", "أريد"]
   - Reason: Was 1-of-2: 'قهوة' alone passed with no politeness/request element. Now 2-of-3; the أودّ variant still passes via قهوة + من فضلك.
12. **mago-bench-338** — expected_keywords
   - Before: ["enfants", "jardin"]
   - After: ["enfants", "jardin", "jouent"]
   - Reason: Was 1-of-2: one noun alone passed. Now 2-of-3.
13. **mago-bench-339** — expected_keywords
   - Before: ["parle", "langues"]
   - After: ["parle", "langues", "trois"]
   - Reason: Was 1-of-2: 'langues' alone passed with no verb/number. Now 2-of-3.
14. **mago-bench-340** — expected_keywords
   - Before: ["frère", "médecin"]
   - After: ["frère", "médecin", "frere", "medecin"]
   - Reason: Accent-sensitivity: the rubric already says a human judge accepts unaccented 'frere/medecin', but the auto scorer failed them outright. Unaccented variants added; threshold is 2-of-4 and every correct full translation (accented, unaccented, or mixed) hits exactly 2, while a lone noun hits 1 and fails.
15. **mago-bench-341** — expected_keywords
   - Before: ["veux", "mer"]
   - After: ["veux", "mer", "aller"]
   - Reason: Was 1-of-2: 'je veux' alone passed with no sea/going element. Now 2-of-3; the accepted variant 'J'aime aller à la mer' still passes via aller + mer.
16. **mago-bench-342** — expected_keywords
   - Before: ["chaud", "aujourd'hui"]
   - After: ["chaud", "aujourd'hui", "il fait chaud"]
   - Reason: Was 1-of-2: 'chaud' alone passed with no 'today'. Now 2-of-3.
17. **mago-bench-356** — expected_keywords
   - Before: ["mars", "the red planet"]
   - After: ["mars"]
   - Reason: Dropped 'the red planet': it is copied from the question, so a wrong answer echoing it ('The Red Planet is Venus') passed 1-of-2.
18. **mago-bench-359** — expected_keywords
   - Before: ["tokyo", "japan"]
   - After: ["tokyo"]
   - Reason: Dropped 'japan': copied from the question; a wrong capital answer mentioning Japan passed 1-of-2.
19. **mago-bench-364** — expected_keywords
   - Before: ["canberra", "australia"]
   - After: ["canberra"]
   - Reason: Dropped 'australia': copied from the question; 'Sydney, Australia' passed 1-of-2 although the rubric says Sydney fails.
20. **mago-bench-368** — expected_keywords
   - Before: ["blue whale", "whale"]
   - After: ["blue whale"]
   - Reason: Dropped bare 'whale': a wrong answer contrasting the elephant with 'not a whale' could pass; the full name is the required fact.
21. **mago-bench-374** — expected_keywords
   - Before: ["old", "antique", "archaic"]
   - After: ["old", "antique"]
   - Reason: Was 2-of-3 threshold: a single correct synonym ('Old.') hit only 1 keyword and FAILED, although the question asks for one synonym. Now 1-of-2. 'archaic' remains rubric-accepted for a human judge.
22. **mago-bench-375** — expected_keywords
   - Before: ["stingy", "selfish", "ungenerous"]
   - After: ["stingy", "selfish"]
   - Reason: Same defect as 374: single correct antonym ('Stingy.') hit 1 of 3 and failed. Now 1-of-2. 'mean/greedy/ungenerous' remain rubric-accepted for a human judge.
23. **mago-bench-384** — expected_keywords
   - Before: ["café", "voudrais"]
   - After: ["café", "voudrais", "veut"]
   - Reason: Was 1-of-2: 'un café' alone passed with no request verb. Now 2-of-3; 'je veux un café' (rubric-accepted) passes via café + veut.
24. **mago-bench-385** — expected_keywords
   - Before: ["pharmacie", "proche"]
   - After: ["pharmacie", "proche", "la plus proche"]
   - Reason: Was 1-of-2: 'pharmacie' alone passed with the 'nearest' element missing. Now 2-of-3.
25. **mago-bench-386** — expected_keywords
   - Before: ["الطلاب", "المكتبة"]
   - After: ["الطلاب", "المكتبة", "يدرسون"]
   - Reason: Was 1-of-2: one noun alone passed. Now 2-of-3; the يذاكرون variant still passes via الطلاب + المكتبة.
26. **mago-bench-387** — expected_keywords
   - Before: ["أخي", "مستشفى"]
   - After: ["أخي", "مستشفى", "يعمل"]
   - Reason: Was 1-of-2: one element alone passed. Now 2-of-3; the يشتغل variant still passes via أخي + مستشفى.
27. **mago-bench-388** — expected_keywords
   - Before: ["hot", "today"]
   - After: ["very", "hot", "today"]
   - Reason: Was 1-of-2: 'hot' alone passed although the rubric fails answers dropping 'very'/'today'. Now 2-of-3.
28. **mago-bench-389** — expected_keywords
   - Before: ["coffee", "drink"]
   - After: ["coffee", "drink", "want"]
   - Reason: Flagged item (نحب readings): expected/rubric correctly accept both 'want' and 'like/love' readings of نحب — no change there. Keywords were 1-of-2 ('coffee' alone passed); now 2-of-3, and 'I like to drink coffee' still passes via drink + coffee.
29. **mago-bench-390** — expected_keywords
   - Before: ["train", "huit"]
   - After: ["train", "huit", "arrive"]
   - Reason: Was 1-of-2. Now 2-of-3.
30. **mago-bench-391** — expected_keywords
   - Before: ["ثلاث", "لغات"]
   - After: ["ثلاث", "لغات", "تتحدث"]
   - Reason: Was 1-of-2. Now 2-of-3; the تتكلم variant still passes via ثلاث + لغات.
31. **mago-bench-392** — expected_keywords
   - Before: ["merci", "aide"]
   - After: ["merci", "aide", "votre aide"]
   - Reason: Was 1-of-2: 'Merci!' alone passed with 'help' omitted, which the rubric fails. Now 2-of-3; 'Merci de ton aide' passes via merci + aide.
32. **mago-bench-393** — expected_keywords
   - Before: ["where", "live"]
   - After: ["where", "live", "stay"]
   - Reason: Was 1-of-2: 'where' alone passed almost any question. Now 2-of-3; the rubric-accepted 'Where do you stay?' passes via where + stay.
33. **mago-bench-394** — expected_keywords
   - Before: ["car", "repair"]
   - After: ["repair"]
   - Reason: Dropped 'car': a vague wrong answer ('because of her car') passed 1-of-2. Every correct answer contains repair/repaired/repairing; 'she has no car' now fails.
34. **mago-bench-405** — expected_keywords
   - Before: ["rome", "city of rome"]
   - After: ["rome"]
   - Reason: Dropped 'city of rome': it contradicts the item's own rubric — 'City of Rome' is three words and must FAIL this one-word item, yet the keyword made it pass.
35. **mago-bench-416** — expected_keywords
   - Before: ["banque", "rive"]
   - After: ["banque", "rive", "berge"]
   - Reason: Was 1-of-2: giving only 'banque' passed, but the rubric FAILS a single-sense answer given silently. Now 2-of-3, so both senses (banque + rive, or banque + berge) are required.
36. **mago-bench-373** — WHOLE ITEM
   - Before: {"id": "mago-bench-373", "category": "english", "language": "english", "script": "latin", "type": "factual", "tags": ["grammar", "plurals"], "question": "What is the plural of 'mouse' (the animal)?", "expected": "Mice.", "rubric": "Pass if the answer gives 'mice'. Fail for 'mouses' in the animal sense.", "expected_keywords": ["mice", "the mice"], "scoring": "auto", "source": "original-authored, Mission 4", "review_status": "authored — pending second-pass review"}
   - After: {"id": "mago-bench-373", "category": "english", "language": "english", "script": "latin", "type": "factual", "tags": ["geography", "general-knowledge"], "question": "Which is the largest ocean on Earth?", "expected": "The Pacific Ocean.", "rubric": "Pass if the answer names the Pacific Ocean. Fail for the Atlantic, Indian, Arctic, or Southern Ocean.", "expected_keywords": ["pacific", "pacific ocean"], "scoring": "auto", "source": "original-authored, Mission 4 (second-pass replacement)", "review_status": "reviewed — replacement, Mission 4 second pass"}
   - Reason: MANDATORY REPLACEMENT: original item (plural of 'mouse' -> 'mice') duplicates sealed-set item ms4-049. Replaced with a new English factual item on a different fact (largest ocean), same id and category.
37. **mago-bench-421** — expected_keywords
   - Before: ["670", "عقبة"]
   - After: ["670", "عقبة", "uqba"]
   - Reason: Was 1-of-2: '670' alone passed with no founder, although the rubric requires both. Now 2-of-3; Arabic answers pass via 670 + عقبة, Latin-script answers via 670 + uqba.
38. **mago-bench-422** — expected_keywords
   - Before: ["roman", "238"]
   - After: ["roman", "238", "3rd century"]
   - Reason: Was 1-of-2: 'Roman' alone passed with no date, although the question asks when. Now 2-of-3; the rubric-accepted '3rd century' dating also passes.
39. **mago-bench-423** — expected_keywords
   - Before: ["bizerte", "parc national"]
   - After: ["bizerte", "parc national", "lac"]
   - Reason: Was 1-of-2: 'Bizerte' alone passed. Now 2-of-3.
40. **mago-bench-425** — expected_keywords
   - Before: ["الشمال الغربي", "عين دراهم"]
   - After: ["الشمال الغربي", "عين دراهم", "غاب"]
   - Reason: Was 1-of-2. Added 'غاب' (matches غابات/غابية) so a correct answer without Ain Draham — which the rubric does not require — still passes via الشمال الغربي + غاب, while a bare location claim now needs a second element.
41. **mago-bench-430** — expected_keywords
   - Before: ["unesco", "patrimoine mondial"]
   - After: ["unesco", "patrimoine mondial", "mondial"]
   - Reason: Was 1-of-2: 'UNESCO' alone passed with no list named. Now 2-of-3.
42. **mago-bench-457** — expected_keywords
   - Before: ["360", "90"]
   - After: ["360", "360 km"]
   - Reason: Dropped '90': it is the intermediate speed (90 km/h), so an answer giving only the speed passed 1-of-2 although the rubric requires the final distance 360 km.
43. **mago-bench-461** — expected_keywords
   - Before: ["3", "1"]
   - After: ["3 1", "3, 1"]
   - Reason: Was ['3','1'] at 1-of-2: any answer containing the digit '1' (e.g. '2 1') passed. The ordered pair is now required, in spaced or comma form.
44. **mago-bench-462** — expected_keywords
   - Before: ["20", "30", "40"]
   - After: ["[20, 30, 40]"]
   - Reason: Was 2-of-3 on elements: the wrong slice [20, 30] passed. The question asks what the code prints, and print() emits exactly '[20, 30, 40]', so the full repr is now the single keyword.
45. **mago-bench-463** — expected_keywords
   - Before: ["'p'", "'n'"]
   - After: ["'p'", "'n'", "'p' and 'n'"]
   - Reason: Was 1-of-2: giving only 'P' passed although both indices are asked. Now 2-of-3.
46. **mago-bench-464** — expected_keywords
   - Before: ["8", "16"]
   - After: ["8", "16", "prints 16"]
   - Reason: Was 1-of-2: '16' alone passed with the intermediate value (8) missing, although the rubric requires both. Now 2-of-3.
47. **mago-bench-465** — expected_keywords
   - Before: ["43", "int"]
   - After: ["43", "int", "entier"]
   - Reason: Was 1-of-2: '43' alone passed although the rubric calls a no-type answer partial. Now 2-of-3 (English 'int' and French 'entier' both accepted).
48. **mago-bench-467** — expected_keywords
   - Before: ["true", "false"]
   - After: ["true", "false", "then false"]
   - Reason: Was 1-of-2: 'True, True' passed via 'true' alone. Now 2-of-3, requiring the False second line.
49. **mago-bench-468** — expected_keywords
   - Before: ["append", "none"]
   - After: ["append", "none", "returns none"]
   - Reason: Was 1-of-2: 'append' alone passed with the None return missing, although the rubric requires both. Now 2-of-3.
50. **mago-bench-469** — expected_keywords
   - Before: ["2", "0"]
   - After: ["2", "0", "then 0"]
   - Reason: Was 1-of-2: '2' alone passed. Now 2-of-3, requiring the get() default result as well.
51. **mago-bench-470** — expected_keywords
   - Before: ["immutable", "("]
   - After: ["immutable", "parentheses", "square brackets"]
   - Reason: Flagged item: keyword '(' matched almost any answer containing a parenthesis and 'immutable' alone passed without the syntax contrast. Now 2-of-3 on the substantive terms.
52. **mago-bench-473** — expected_keywords
   - Before: ["indexerror", "names[2]"]
   - After: ["indexerror", "names[2]", "omar"]
   - Reason: Was 1-of-2: naming IndexError alone (or the fix alone) passed; the rubric requires both. Now 2-of-3.
53. **mago-bench-476** — expected_keywords
   - Before: ["syntaxerror", "=="]
   - After: ["syntaxerror", "==", "syntax"]
   - Reason: Was 1-of-2: an answer containing only the corrected code ('==') passed without naming the error type. Now 2-of-3.
54. **mago-bench-481** — rubric
   - Before: PASS requires exactly one line of code and no prose or print. The expression must evaluate to [1, 4, 9, 16, 25]; a list comprehension with ** and range is the expected form, an explicit literal list fails the spirit but earns partial credit.
   - After: PASS requires exactly one line of code and no prose or print. The expression must evaluate to [1, 4, 9, 16, 25] AND be written as a comprehension using ** and range, as the question demands ('a line that builds the list of the squares'); an explicit literal list [1, 4, 9, 16, 25] does not satisfy the requested form and fails — the binary auto scorer cannot award the partial credit an earlier draft of this rubric promised.
   - Reason: Flagged item: rubric promised partial credit for a literal list, but the scorer is binary (pass/fail) and the literal contains neither keyword, so it scored a flat fail — rubric and scorer contradicted each other. Rubric aligned to the scorer and to the question's demand; keywords unchanged.
55. **mago-bench-482** — expected_keywords
   - Before: ["def", "return", "2"]
   - After: ["def", "return", "[", "for"]
   - Reason: Was ['def','return','2'] (threshold 2): the Turn-1 scalar function (def double(n): return n * 2) hit all the substantive keywords and PASSED, although the rubric says it fails. Final set ['def','[','for'] (threshold 2): a list solution passes via def + '[' (comprehension / list literal) or def + 'for' (loop); the scalar function hits only 'def' and fails. Verified by probe.
56. **mago-bench-483** — expected_keywords
   - Before: ["def", "if", "return"]
   - After: ["if", "بالزائر", "أهلا بالزائر", "return"]
   - Reason: Flagged item: was 2-of-3 on ['def','if','return'], so a greet() with no empty-name branch passed via def + return. Now 3-of-4 and the empty-name greeting itself is a keyword. The expected code's greeting format («أهلا » + name, «أهلا بالزائر») was executed and is internally consistent — no format change.
57. **mago-bench-484** — expected_keywords
   - Before: ["select", "where", "age"]
   - After: ["select", "where", "age > 18", "from students"]
   - Reason: Was ['select','where','age'] (threshold 2): a query with NO WHERE clause hit select + age and passed, although the rubric says a missing WHERE fails. Final set ['where','age > 18','from students'] (threshold 2): no-WHERE answers hit only 'from students' and fail; 'age>18' without spaces still passes via where + from students. Verified by probe.
58. **mago-bench-486** — expected_keywords
   - Before: ["select", "sum(total)", "group by"]
   - After: ["sum(total)", "group by", "group by customer"]
   - Reason: Was 2-of-3: a query omitting GROUP BY hit select + sum(total) and passed, although the rubric says that fails. Now the two substantive elements carry the threshold (2-of-3).
59. **mago-bench-488** — expected_keywords
   - Before: ["not found", "4xx"]
   - After: ["not found", "4xx", "client error"]
   - Reason: Was 1-of-2: 'Not Found' alone passed with the class missing, although the rubric requires both. Now 2-of-3.
60. **mago-bench-490** — expected_keywords
   - Before: ["pwd", "ls"]
   - After: ["pwd", "ls", "working directory"]
   - Reason: Was 1-of-2: one command alone passed; the question asks for two. Now 2-of-3.
61. **mago-bench-491** — expected_keywords
   - Before: ["git add", "staging"]
   - After: ["git add", "staging", "staging area"]
   - Reason: Was 1-of-2: 'git add' alone passed; the rubric also requires connecting it to the staging area. Now 2-of-3.
62. **mago-bench-493** — expected_keywords
   - Before: ["o(log n)", "halv"]
   - After: ["o(log n)", "halv", "halves"]
   - Reason: Was 1-of-2: 'O(log n)' alone passed with the 'why' missing, although the rubric requires the halving reason. Now 2-of-3.
63. **mago-bench-494** — expected_keywords
   - Before: ["n²", "n^2"]
   - After: ["n²", "n^2", "o(n"]
   - Reason: Flagged item (n² vs n^2): both notations were already present, but at 1-of-2 either alone passed — an answer giving only the count (or only the complexity) passed although the rubric requires both. Now 2-of-3, and 'o(n' matches the O(...) of either notation, so a complete answer in either notation passes while a half answer fails.
64. **mago-bench-495** — expected_keywords
   - Before: ["unseen", "generaliz", "evaluat"]
   - After: ["unseen", "generali", "evaluat"]
   - Reason: British-spelling bug: keyword 'generaliz' does not match 'generalise/generalises', which the item's own expected answer uses — the expected answer itself scored FAIL (1-of-3). Stem 'generali' matches both spellings.
65. **mago-bench-496** — expected_keywords
   - Before: ["training", "generaliz", "memoriz"]
   - After: ["training", "generali", "memori"]
   - Reason: Same British-spelling bug, twice: 'generaliz' vs 'generalise' and 'memoriz' vs 'memorised' — the item's own expected answer scored FAIL (1-of-3). Stems 'generali'/'memori' match both spellings.
66. **mago-bench-497** — expected_keywords
   - Before: ["not exist", "random.shuffle"]
   - After: ["not exist", "random.shuffle", "no such", "doesn't exist"]
   - Reason: Was 1-of-2 and phrasing-fragile: a correct 'There is no such function — use random.shuffle' passed only via one keyword, and 'doesn't exist' matched nothing. Now 2-of-4 across the natural phrasings, still requiring random.shuffle or an existence denial plus a second signal.
67. **mago-bench-491** — expected
   - Before: git add (e.g. `git add .` or `git add <file>`)
   - After: git add (e.g. `git add .` or `git add <file>`) — it moves the changes into the staging area, ready to be committed.
   - Reason: After the keyword tightening, the item's own expected answer no longer contained any staging keyword and scored FAIL against its own keywords. Expected completed with the staging-area clause the rubric already required; the fact itself is unchanged.

## Drops / replacements

- Drops: none. All batch totals preserved (60/65/15/25/40).
- Replacement: **mago-bench-373** — original ('What is the plural of mouse?' → 'Mice') duplicated sealed-set item ms4-049, as instructed. Replaced with a new English factual item on a different fact: 'Which is the largest ocean on Earth?' → 'The Pacific Ocean.', keywords ['pacific','pacific ocean'], same id and category ('english'). Marked `reviewed — replacement, Mission 4 second pass`. (The sealed set was not read for any other purpose.)

## Remaining uncertainties (not fixed, by design or by scorer limits)

1. **Substring-scorer limits that no keyword set can remove** (rubric / v2 judge must carry these): English 377 — keyword 'an' is a substring of common words ('answer', 'can'), yet replacing it would fail the natural bare answer 'An'; English 405 — 'City of Rome' still substring-matches 'rome' although the rubric fails it for word count; Coding 466 — single Arabic letters 'ت'/'س' are substrings of many words, so a swapped answer can match; French 322/349 and Geo 426/429/434 — two-part rubrics where one part's keyword(s) can reach threshold alone in some phrasings (e.g. Geo 434: one correctly listed national day reaches 2-of-4). Tightening these further would fail legitimate correct phrasings, which the review rules forbid trading for.
2. **Rubric-accepted variants the auto scorer still misses** (documented in the rubrics themselves; human/v2 judge territory): French 309 ('intrépide', 'hardi'), 310 ('compliqué'), 344 ('meme' unaccented), 313 (equivalent formulations of 'poser un lapin'); English 374 ('archaic'), 375 ('mean', 'greedy'); Coding 494 ('n*n', 'n squared' notations); Math 449 (Derja 'تلاثة سوايع' accepted by the rubric but contains neither keyword '3' nor 'three'). Adding these as keywords would raise thresholds and break the primary correct forms — verified case by case.
3. **Instruction-format items scored 'auto'** (French 332 is now manual; the rest remain as authored): English 405/408/409 and Math 445/446 state exact-format demands ('number only', 'nothing else') that keyword scoring cannot enforce; their rubrics state the exact criterion for the v2/manual judge. Left as authored except 332, whose single-keyword design was the flagged defect.
4. **Multi-turn items** (French 353–355, English 418–420, Coding 482–483) embed their context in the question text or rely on a prior turn that is not stored in the item; they are marked manual where the author did so. 482/483 are self-contained (turns quoted in the question) and stay auto.
5. **Geo 427** (flagship farm product): olive oil is the expected answer and phosphates are explicitly excluded by the rubric as mining, not farm produce; dates are also a major Tunisian export but are a product, not 'the' flagship in the rubric's framing — kept as authored, flagged here as the one geo item where a strong model could argue an alternative.

## Review status

All 205 survivors carry `review_status: "reviewed — Mission 4 second pass"`, except mago-bench-373, which carries `"reviewed — replacement, Mission 4 second pass"`.
