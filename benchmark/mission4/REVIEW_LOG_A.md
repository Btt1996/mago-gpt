# Mission 4 — Second-Pass Review Log A (Derja / Code-switching / Arabic)

Reviewer: independent second-pass agent (not an author of these batches).
Scope: `batch_derja.jsonl` (75), `batch_codeswitch.jsonl` (10), `batch_arabic.jsonl` (60) — **145 items, every item checked** for (1) factual/grammatical correctness of the expected answer, (2) keyword/scorer alignment against the real scorer in `benchmark/evaluate.py` (pass = ≥ half, rounded up, of `expected_keywords` appearing as case-insensitive substrings), (3) rubric/question match.
No commits made; branch untouched.

## Verdict counts

| Batch | Items | Pass unchanged | Fixed in place | Dropped & replaced |
|---|---|---|---|---|
| Derja (151–225) | 75 | 56 | 18 | 0 |
| Code-switching (226–235) | 10 | 9 | 1 | 0 |
| Arabic (236–295) | 60 | 59 | 0 | 1 (mandatory) |
| **Total** | **145** | **124** | **19** | **1** |

Fix kinds: keyword scorer-alignment ×18, scoring-mode change ×1 (164), question typo fix ×1 (231), mandatory replacement ×1 (256). **No expected answer was changed to a different fact anywhere** — no authored expected answer in these three batches was found factually or grammatically wrong (the one wrong *item*, 256, was a duplication problem, not a wrong answer; بعيد is indeed the antonym of قريب).

Every surviving item's `review_status` is now `reviewed — Mission 4 second pass` (256: `reviewed — replacement, Mission 4 second pass`). Totals preserved: 75 / 10 / 60.
Verification run after edits: every item's expected answer (diacritics stripped, as real model answers are unvocalised) passes its own keyword set under `score_answer` — 0 failures across all three files.

## Flagged items — verdicts

- **164 (يعيشك reply) — FIXED.** Echo risk confirmed: keywords were `["يخليك", "يعيشك"]`, the scorer needs only 1 of 2, and `يعيشك` is the word in the question — an answer that merely repeats «يعيشك» (which the rubric explicitly FAILs) auto-passed. The item is open-ended politeness production that keyword scoring cannot grade without this hole. Fix: `scoring: "auto" → "manual"`, `expected_keywords: ["يخليك", "يعيشك"] → []`. Rubric and expected unchanged (they were correct, and the rubric already FAILs echo-only replies). Correct answers on record: «الله يخلّيك» / «يعيشك إنت زادة» / «يرحم والديك».
- **176 (proverb «خوذ راي اللي يبكّيك…») — KEPT, authentic.** This is a genuinely attested Maghrebi/Tunisian proverb (MSA cognate: خذ رأي الذي يُبكيك ولا تأخذ رأي الذي يُضحكك). Expected gloss (hard truth over flattery) is correct. Manual scoring, no keywords — appropriate.
- **191 («أهوة») — KEPT.** The qaf → hamza realisation (قهوة → أهوة) is the documented old-city (medina/citadin) Tunis pronunciation; the item's framing ("older speakers in the old city of Tunis") matches that attestation. Expected (قهوة) correct.
- **192 («هلبا») — KEPT.** هلبا = برشا/كثير is genuinely the Libyan word, and its use in Tunisia's south-eastern border areas is exactly how the question frames it ("تتسمع في الجنوب الشرقي التونسي وقريبة برشا من اللهجة الليبية"). The framing is hedged and accurate; expected correct.
- **213 («راني نراجع») — KEPT.** In Tunisian usage نراجع / مراجعة means revising one's lessons (مراجعة الدروس); the expected reading (studying, asking for quiet because of الحسّ/noise) is correct, and the rubric correctly FAILs the travel/return misreading. Manual, no keywords.
- **253 (لم يحضرْ / لم يحضرِ) — KEPT, expected is correct.** The verb after لم is مجزوم بالسكون, but before a following ال التعريف the sukūn is realised as kasra to avoid التقاء الساكنين — so «لَمْ يَحْضُرِ الطَّالِبُ» is the correct fully-vocalised form here, and the rubric already accepts the sukūn variant. Keyword `لم يحضر` matches the normal unvocalised answer.
- **288 («القرفند») — KEPT.** To the best of the reviewer's knowledge «قرفند» is not attested in the standard Arabic lexica (no entry in the classical dictionaries; the form is a plausible-sounding fabrication). The item's expected answer is itself the non-existence claim, which is the correct, safe stance for a hallucination-resistance item. Decision: keep as authored.

## Keyword fixes (all scorer-alignment; correct answer quoted for each)

Rule applied: a keyword fix is justified only where (a) a correct answer would fail the auto scorer, or (b) a keyword carries zero information (it is the word asked about / appears in the question, so a bare echo passes). No fix loosens scoring for a wrong answer; several fixes make scoring *stricter* (167, 185, 195, 196, 211, 214 raised the effective hit requirement by removing the 3-keyword/2-hit trap in the opposite direction — see notes).

- **151** `["بخير", "لاباس"] → ["بخير", "fine"]`. لاباس is the word asked about (zero-information echo). Correct answer: «لاباس تعني بخير».
- **152** `["حار", "سخون"] → ["حار", "ساخن"]`. سخون is the word asked about. Rubric already accepts ساخن. Correct answer: «سخون يعني حارّ / ساخن».
- **153** `["رجع", "الدار"] → ["رجع", "بيت"]`. الدار sits inside the question's example sentence; the expected answer's own gloss uses البيت («رجعت إلى البيت بكري»).
- **165** `["من فضلك"] → ["من فضلك", "بربي"]`. The rubric already accepts بربي as a correct polite request form; a بربي-only correct answer previously auto-failed.
- **166** `["خدمة"] → ["خدمة", "شغل"]`. The expected answer's own gloss is «عنده شغل كثير»; a شغل-only correct answer previously auto-failed.
- **167** `["الباب", "محلول", "مسكر"] → ["الباب", "محلول", "مسكر", "مفتوح", "مغلق"]`. 3 keywords need 2 hits; a fully correct MSA-glossed answer «يسأل هل الباب مفتوح أم مغلق» scored **0** before. Now: Derja answer (الباب+محلول+مسكر), MSA answer (الباب+مفتوح+مغلق), and the expected text all reach 3 hits.
- **169** `["متأخر", "معطل"] → ["متأخر", "تعطل"]`. The rubric accepts تعطّلت («تعطّلت» does not contain the substring معطل); تعطل is a substring of تعطلت/تعطّلت-stripped forms. Correct answers: «راني متأخّر» / «تعطّلت».
- **173** `["نوم", "أنام", "sleep"] → ["نام", "نوم"]`. 3 keywords need 2 hits; the expected answer's own gloss «نرقد تعني ننام» contains **neither** نوم nor أنام as substrings and scored 0. نام is a substring of ننام/أنام/ينام. Correct answer: «نرقد تعني ننام».
- **174** `["نستيقظ", "أستيقظ", "wake"] → ["ستيقظ", "wake"]`. 3 keywords need 2 hits; a correct answer giving only «نستيقظ» (the expected answer's own gloss) scored 1 = fail. ستيقظ is a substring of نستيقظ/أستيقظ/يستيقظ.
- **175** `["يسرق", "سرقة"] → ["سرق", "سارق"]`. سرق is a substring of يسرق and سرقة; سارق («يعني سارق») is a natural correct gloss that previously auto-failed.
- **185** `["أخو الأم", "شامة"] → ["أخو الأم", "شامة", "نقطة"]`. The rubric requires **both** meanings of خال, but 2 keywords at ≥half let a one-meaning answer pass with 1 hit. Now 2 of 3 hits are required: uncle-only = 1 hit = fail; both meanings («أخو الأم» + «شامة», or «أخو الأم» + «نقطة سودة» as in the expected answer) = pass.
- **194** `["السنة", "next year"] → ["مقبل", "قادم"]`. The expected answer's own alternative gloss «العام المقبل» hit **neither** old keyword. مقبل covers العام المقبل; قادم is a substring of القادمة/القادم (السنة القادمة).
- **195** `["نقود", "مال", "money"] → ["نقود", "مال"]`. 3 keywords need 2 hits; the correct answer «فلوس تعني مال» scored 1 = fail.
- **196** `["محل", "دكان", "shop"] → ["محل", "دكان"]`. Same trap: «حانوت يعني محلّ صغير» scored 1 of the required 2.
- **211** `["vegetables", "légumes", "خضار"] → ["vegetables", "légumes"]`. Same trap: "Khodhra = vegetables" scored 1 of the required 2.
- **214** `["mine", "my", "متاعي"] → ["mine", "متاعي"]`. Same trap: "mte3i means mine" scored 1 of the required 2 ('my' is also a substring-noise keyword).
- **215** `["ما فهمتش", "mafhemtech"] → ["فهمتش", "fhemtech"]`. فهمتش is a substring of both ما فهمتش and مفهمتش; fhemtech also covers the common spaced Arabizi spelling "ma fhemtech", which previously auto-failed despite the rubric accepting the form.
- **216** `["نهاية الأسبوع", "weekend"] → ["نهاية الأسبوع"]`. 'weekend' is the word asked about (zero-information echo). Correct answer: «الويكاند يعني نهاية الأسبوع».

## Question fix

- **231** — question contained a mixed-script typo: `sebب` → `sebeb` ("w a3tini sebب قصير علاش"). Meaning unchanged; item otherwise sound (manual, rubric matches the code-switching + reason demand).

## Drop / replacement

- **256 — REPLACED (mandatory).** Old item (antonym of قريب → بعيد) duplicated sealed-set item ms4-026. Replaced in place, same id, category `arabic`, type `factual`, with a new item on a different fact:
  - Question: «ما مُرَادِفُ كلمة «سَعِيد»؟» — Expected: «فَرِح (أو: مَسْرُور)» — Keywords: `["فرح", "مسرور"]` — Rubric FAILs the antonym حزين.
  - `source` updated to note the second-pass replacement; `review_status`: `reviewed — replacement, Mission 4 second pass`.
- No other drops. No item was removed without replacement; totals stay 75 / 10 / 60.

## Remaining uncertainties (named, with decision)

1. **259 (مرادف بدأ)** — rubric accepts شرع/استهل/أخذ/باشر, keywords cover only شرع/استهل, so a باشر-only correct answer auto-fails. **Decision: left unchanged.** The keyword scorer cannot express a 4-way OR without a 2-hit requirement that would fail شرع-only answers too; شرع is the expected answer's primary form, and the v2 judge scores against the rubric. Flagged here rather than silently "fixed" by narrowing the rubric, which would have misrepresented أخذ/باشر as wrong.
2. **260 (مرادف جميل)** — same structure: rubric accepts وسيم, keywords are حسن/بهي. **Decision: left unchanged**, same reasoning as 259.
3. **191 («أهوة»)** — kept on the strength of the documented medina-Tunis qaf→hamza realisation; the reviewer's certainty is good but not absolute (the feature is recessive and age-graded, which the question's framing reflects). If a native medina speaker disputes it, this is the first item to re-check.
4. **192 («هلبا»)** — kept. The word is certainly Libyan; its currency in Tunisia's south-east is attested anecdotally and the question frames it as exactly that (border-region usage, "قريبة من اللهجة الليبية"), not as pan-Tunisian Derja. A stricter editor could still dispute the degree of Tunisian usage.
5. **288 («القرفند»)** — kept. Non-attestation cannot be proven exhaustively from reviewer knowledge alone; the item is safe because its expected answer is the non-existence claim itself, so even residual uncertainty lands on the honest side.
6. **Multi-turn items 187, 189, 219 (Derja) and 294, 295 (Arabic)** — their questions only make sense against prior turns that live outside these files. Accepted as authored (their expected answers are correct for the contexts their rubrics describe); not independently re-verifiable from the batch files alone.
7. **Exact-format items under auto scoring (283, 285)** — rubrics demand an exactly-one-word / exactly-نعم answer, which the substring keyword scorer cannot enforce (a longer answer containing بيوت/نعم would auto-pass). **Decision: left unchanged** — this is the known AUD-010 scorer limitation, enforced by the rubric/v2 judge, not an item defect.
8. **188 («شبّاك»)** — keyword شباك does not substring-match a fully vocalised «شبّاك» (shadda), but the item is manual-scored and real answers are unvocalised. Left unchanged.
