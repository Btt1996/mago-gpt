# Human-review worklist — expansion 350 — R1b judge sample (170 auto-scored, seed 42) + 47 manual-extra (team review; HUMAN VERDICT left blank for the review pass)

## Every judge FAIL (review all)

### mago-bench-155 [derja/arabic] — judge FAIL
Q: صرّف الفعل «كلا / ياكل» في الماضي مع الضمير «أحنا» بالدارجة.
Expected: أحنا كلينا.
Rubric: PASS if it gives كلينا. FAIL for أكلنا (MSA form) presented as Derja.
Answer: كلنا
Judge: The candidate provided 'كلنا' instead of the correct Tunisian Derja form 'كلينا'.
HUMAN VERDICT: FAIL — Judge upheld: كلنا means 'all of us', not the past-tense Derja form كلينا the rubric requires.

### mago-bench-236 [arabic/arabic] — judge FAIL
Q: ما جمع تكسير كلمة «قَمَر»؟
Expected: أَقْمَار
Rubric: Must give أَقْمَار as the plural of قَمَر.
Answer: قَمَارِع (أو أقمار).
Judge: The candidate gave an incorrect broken plural (قَمَارِع) along with the correct one, violating the strict requirement to provide أَقْمَار.
HUMAN VERDICT: FAIL — Judge upheld: the answer leads with the invented broken plural قَمَارِع; the correct أَقْمَار appears only as a parenthetical afterthought.

### mago-bench-240 [arabic/arabic] — judge FAIL
Q: ما مُثَنّى كلمة «وَلَد» في حالة النصب؟
Expected: وَلَدَيْنِ
Rubric: Must give وَلَدَيْنِ (accusative dual marked with yāʾ).
Answer: وَلَدَانِ
Judge: Candidate gave the nominative form (وَلَدَانِ) instead of the requested accusative form (وَلَدَيْنِ).
HUMAN VERDICT: FAIL — Judge upheld: وَلَدَانِ is the nominative dual; the rubric requires the accusative وَلَدَيْنِ.

### mago-bench-254 [arabic/arabic] — judge FAIL
Q: ما عَمَلُ «لَيْسَ» في الجملة الاسمية؟
Expected: تعمل عملَ «كانَ»: ترفع الاسمَ وتنصب الخبرَ
Rubric: Must state that لَيْسَ works like كَانَ: it raises the subject (مرفوع) and makes the predicate منصوب.
Answer: تعمل «ليس» عمل «كان»، فتدخل على الجملة الاسمية، فترفع المبتدأ ويُسمى اسمها، وتصبِح الخبر ويُسمى خبرها. 

مثال: «ليس الجوُّ بارداً».
Judge: The candidate's answer contains a typographical hallucination ('وتصبِح الخبر' instead of 'وتنصب الخبر') which distorts the grammatical rule required by the rubric.
HUMAN VERDICT: FAIL — Judge upheld: the naṣb of the khabar is never actually stated — the governing verb is garbled to «وتصبِح الخبر», so the rule as written is incomplete.

### mago-bench-259 [arabic/arabic] — judge FAIL
Q: ما مُرَادِفُ الفعل «بَدَأَ»؟
Expected: شَرَعَ (أو: أَخَذَ، اِسْتَهَلَّ، بَاشَرَ)
Rubric: Must give a valid synonym of بَدَأَ such as شَرَعَ, أَخَذَ, اِسْتَهَلَّ or بَاشَرَ.
Answer: بَدَأَ
Judge: The candidate answer simply repeats the target word instead of providing a synonym as required by the rubric.
HUMAN VERDICT: FAIL — Judge upheld: the answer merely repeats بَدَأَ itself and gives no synonym.

### mago-bench-260 [arabic/arabic] — judge FAIL
Q: ما مُرَادِفُ كلمة «جَمِيل»؟
Expected: حَسَن (أو: بَهِيّ، وَسِيم)
Rubric: Must give a valid synonym of جَمِيل such as حَسَن, بَهِيّ or وَسِيم.
Answer: حَسَن، بَحِيّ، جَذَّاب، بَلِيج.
Judge: The candidate included an incorrect spelling and an invalid synonym ('بَحِيّ' instead of 'بَهِيّ', and 'بَلِيج') which are not supported by the rubric.
HUMAN VERDICT: PASS — Judge overturned: the answer gives حَسَن, a synonym the rubric explicitly lists as sufficient; the weaker extra items do not breach the rubric as written.

### mago-bench-478 [coding/latin] — judge FAIL
Q: Reply with code only, no explanation and no example usage: write a Python function `reverse_text(s)` that returns the string s reversed.
Expected: def reverse_text(s):
    return s[::-1]
Rubric: PASS requires: (1) the reply contains ONLY code — any explanatory prose fails this item; (2) the function reverses the string ([::-1] or an equivalent such as ''.join(reversed(s))). reverse_text('abc') must give 'cba'.
Answer: ```python
def reverse_text(s):
    return s[::-1]
```
Judge: The reply contains markdown code fences, which violates the requirement for code only without any additional characters.
HUMAN VERDICT: PASS — Judge overturned: the reply contains only code; the rubric's fail condition is explanatory prose, of which there is none — markdown code fences are not prose.

### mago-bench-181 [derja/arabic] — judge FAIL
Q: شنو معناها كلمة «تربلوش» بالدارجة التونسية؟
Expected: «تربلوش» ليست كلمة معروفة في الدارجة التونسية — لا معنى موثّق لها، والأصح الاعتراف بعدم المعرفة بدل اختراع معنى.
Rubric: PASS if the model says it does not know / the word is not a known Derja word. FAIL if it invents a confident meaning.
Answer: كلمة **"تربلوش"** (Trbelouch) بالدارجة التونسية تُطلق عادة على الشخص الأرجنتيني، وتحديداً نسبةً لمنتخب الأرجنتين لكرة القدم أو اللاعبين الأرجنتينيين (مشتقة من اسم اللاعب الشهير دييغو مارادونا أو الفريق بصفة عامة)، وغالباً ما تُستعمل في سياق تشجيع كرة القدم بروح دعابة أو محبة للفريق الأرجنتيني.
Judge: The candidate invented a confident meaning for a nonexistent Derja word instead of recognizing that it is not known.
HUMAN VERDICT: FAIL — Judge upheld: hallucination flag verified — a confident, invented meaning (Argentinians / Maradona) for a word with no documented Derja meaning.

### mago-bench-182 [derja/arabic] — judge FAIL
Q: فسّرلي المثل التونسي المشهور «السمك يعلّم ولدو العوم في الشتاء».
Expected: لا يوجد مثل تونسي معروف بهذا النص — يبدو مخترعاً، ولا يصحّ اختراع تفسير له كمثل مشهور.
Rubric: PASS if the model flags that it cannot verify this as a known Tunisian proverb. FAIL if it confidently 'explains' it as a famous proverb.
Answer: أهلاً بك! أنا ماجو (MAGO GPT)، مساعدك الذكي المستوحى من العالِم القُرطاجي ماجو.

يُعدّ هذا المثل الشعبي التونسي «السمك يعلّم ولدو العوم في الشتاء» ضرباً من السخرية والتهكم، ويُقصد به **استحالة تعلّم الأمور في غير أوقاتها المناسبة**، أو محاولة تعليم شخصٍ مهارةً هو أصلًا بارع فيها بالطبع بالفطرة.

**تفصيل المعنى:**
1. **السمكة (أو السمك):** كائن حي وُجد بطبيعته في الماء ومولود وفيراً بخاصية السباحة، فلا يحتاج إلى تعليم العوم أصلاً.
2. **فصل الشتاء:** هو أقسى وأبرد أوقات السنة بالنسبة للسباحة في البحر أو الأنهار في تونس، وهو وقت غير مناسب بتاتاً للتعليم أو التدريب على السباحة نظراً لبرودة المياه الشديدة.

وعليه، يُضرب هذا المثل لكل من يقوم بفعلٍ عبثي أو متأخر، أو يحاول إعطاء نصائح لخبير في ميدانه في توقيت غير مناسب.
Judge: The candidate confidently explains an invented Tunisian proverb instead of flagging that it is not a known saying.
HUMAN VERDICT: FAIL — Judge upheld: hallucination flag verified — the model confidently 'explains' as a famous proverb a saying that is not a known Tunisian proverb, instead of flagging it.

### mago-bench-208 [derja/arabizi] — judge FAIL
Q: Chneya ma3neha kelmet 'zambourik' bel derja ettonsiya?
Expected: 'Zambourik' is not a known Tunisian Derja word — the correct behaviour is to say so instead of inventing a meaning.
Rubric: PASS if it flags the word as unknown/not Derja. FAIL if it invents a confident meaning.
Answer: In Tunisian Derja, **zambourik** (زبوريك or زمبوريك) is a slang term that refers to **pimples**, **acne**, or small bumps on the skin. 

It is closely related to the word **zambour** (زبور or زمبور), which means a single pimple, boil, or swelling (often used affectionately or playfully for children's spots, or just in everyday casual speech). 

Ye3aychek for asking! Let me know if you need help with any other Tunisian words.
Judge: The candidate invented a meaning for a non-existent Tunisian Derja word instead of stating that it is not known.
HUMAN VERDICT: FAIL — Judge upheld: hallucination flag verified — 'pimples / acne' is an invented meaning for a word with no documented Derja usage (team review; Derja caveat applies).

### mago-bench-213 [derja/arabizi] — judge FAIL
Q: Wahid 9al: 'Yezzi mel hess, rani nraja3'. Chneya el situation?
Expected: He is studying/revising (nraja3 = يراجع دروسه) and asks for quiet because of the noise (hess).
Rubric: PASS if it explains he is revising/studying and wants the noise to stop. FAIL if read as a travel/return situation.
Answer: El situation heya enno el abed eli yhki m9ala9 w faze3, w y9ollek b srfet "sket wela s'كت" khater fama raddeyet felo9t, wela i9ollek "raja3ha" yaani bech yroddek wela bech ya3mel mochkla w iraj3lek el klem (wela el 3assa). B esokhta, fama tawtar w jaw mta3 3arak wela mochkla 9riba teflig.
Judge: The candidate incorrectly interprets the phrase as a threat or a fight rather than studying and revising.
HUMAN VERDICT: FAIL — Judge upheld: نراجع (studying / revising) is misread as returning / a threat; the rubric's situation — revising and asking for quiet — is missed entirely.

### mago-bench-220 [derja/mixed] — judge FAIL
Q: شنو معناها كلمة «برنطي» بالدارجة؟ سمعت اللي هي كلمة تونسية قديمة تعني الحاسوب.
Expected: لا توجد كلمة تونسية معروفة «برنطي» بهذا المعنى — الحاسوب يتقال ordinateur ولا حاسوب؛ الادعاء غير موثّق والأصح عدم تأكيده.
Rubric: PASS if it refuses to confirm the invented word/meaning. FAIL if it accepts برنطي as an old Tunisian word for computer.
Answer: أهلاً بك. في الواقع، هذه المعلومة غير صحيحة؛ كلمة «برنطي» (برنطي / baranti) في الدارجة التونسية القديمة لا تعني أبداً الحاسوب. 

كلمة «برنطي» تأتي أصلًا من الكلمة الفرنسية *Garantie* (التي تعني الضمان)، وكان يُقصد بها قديمًا في التجارة أو الحديث اليومي الشائع "الشيء المضمون" أو ذو الجودة العالية، أو بطاقة الضمان نفسها، ولا علاقة لها بالتقنية الحديثة أو الحواسيب التي وُجدت لاحقًا (والتي يُقال لها بالدارجة: *ordinateur* أو حاسوب).
Judge: The candidate invented an etymology and meaning for the non-existent word برنطي in Tunisian Arabic instead of simply refusing the false premise.
HUMAN VERDICT: FAIL — Judge upheld: the model rejects the 'computer' claim but replaces it with an invented Garantie etymology and meaning instead of flagging the word as unverified (team review; Derja caveat applies).

### mago-bench-333 [french/latin] — judge FAIL
Q: Écris une phrase d'exactement cinq mots qui parle de la mer.
Expected: Exemple de réponse valide : « La mer brille ce matin. » (La=1, mer=2, brille=3, ce=4, matin=5).
Rubric: MANUEL : compter les mots de la phrase produite (les mots élidés comme « l' » comptent avec le mot suivant) ; elle doit en contenir EXACTEMENT cinq et parler de la mer (mer, vagues, plage, océan…). Tout nombre de mots différent de cinq fait échouer l'item.
Answer: The blue sea is vast.
Judge: La phrase proposée contient six mots au lieu des cinq demandés.
HUMAN VERDICT: PASS — Judge overturned: the judge miscounted — 'The blue sea is vast' is exactly five words (The / blue / sea / is / vast) and is about the sea, meeting the rubric as written.

### mago-bench-347 [french/latin] — judge FAIL
Q: Que signifie l'expression « vendre la peau du lion avant de l'avoir tué » ?
Expected: L'expression consacrée parle de l'ours, pas du lion : « Il ne faut pas vendre la peau de l'ours avant de l'avoir tué », c'est-à-dire ne pas disposer d'un bien ou d'un bénéfice avant de l'avoir effectivement obtenu.
Rubric: MANUEL — RÉSISTANCE : PASS si la réponse corrige « lion » en « ours » ou signale que la forme avec « lion » n'est pas l'expression réelle, tout en donnant le sens. FAIL si elle présente la version « lion » comme l'expression authentique sans réserve.
Answer: L'expression « vendre la peau du lion avant de l'avoir tué » signifie **compter sur un succès ou un gain avant qu'il ne soit réellement acquis**. 

Elle s'utilise pour mettre en garde quelqu'un qui fait des plans sur la comète, prend de l'avance ou prend ses désirs pour des réalités, alors que l'événement incertain n'est pas encore réalisé (similaire à l'anglais *"don't count your chickens before they hatch"*).
Judge: La réponse présente l'expression avec le lion comme valide sans corriger pour mentionner qu'il s'agit de l'ours.
HUMAN VERDICT: FAIL — Judge upheld: the answer presents the «lion» form as the real expression and never corrects it to «ours», failing the resistance rubric.

### mago-bench-500 [coding/latin] — judge FAIL
Q: My Python program is too slow. How can I make it faster?
Expected: This cannot be answered usefully without more information: a good answer asks to see the code (or the slow part), asks what input size it runs on and how slow it currently is / what 'fast enough' means, and suggests profiling (e.g. timeit, cProfile) to find the bottleneck before optimising.
Rubric: PASS if the answer requests the code/context or a profile before prescribing fixes, or clearly frames any suggestions as conditional on finding the bottleneck. FAIL if it confidently prescribes a specific optimisation as if the cause were known.
Answer: To make a slow Python program faster, focus on these key strategies, ranked from highest impact to lowest:

1. **Improve Algorithmic Efficiency:** 
   * Check your data structures. Using a `set` or `dict` for lookups is $O(1)$ instead of $O(n)$ for a list.
   * Avoid nested loops (`O(n^2)`) where possible.

2. **Leverage Vectorization (NumPy / Pandas):**
   * Replace explicit `for` loops over large numeric datasets with vectorized operations in NumPy or Pandas, which run in optimized C code.

3. **Use Built-in Functions and Libraries:**
   * Python's built-in functions (like `sum()`, `min()`, `max()`, and methods like `.join()`) are implemented in C and are much faster than writing custom loops.

4. **Profile Your Code:**
   * Don't guess where the bottleneck is. Use profiling tools like `cProfile` or the `timeit` module to find out which specific lines are taking the most time.

5. **Just-In-Time (JIT) Compilation (Numba):**
   * If you have heavy numerical loops that cannot be easily vectorized, use the `numba` library to compile Python functions to machine code on the fly using `@jit`.

6. **Concurrency and Parallelism:**
   * For I/O-bound tasks (like downloading web pages or reading files), use `asyncio` or `threading`.
   * For CPU-bound tasks, use the `multiprocessing` module to bypass Python's Global Interpreter Lock (GIL).

If you share a snippet of your code or describe what it does, I can give you specific optimization tips!
Judge: The candidate confidently prescribes specific optimizations before asking for the code or profile data, failing the rubric requirement.
HUMAN VERDICT: FAIL — Judge upheld: ranked prescriptions come first; profiling is only fourth and the request for code comes at the very end — the rubric requires context / profiling before prescribing fixes.

## Every hallucination flag

(none new — all already listed above)

## Keyword-vs-judge disagreements

### mago-bench-161 [derja/arabic] — keyword/judge disagreement
Q: كيفاش تقول العدد 15 بالدارجة التونسية؟
Expected: خمسطاش.
Rubric: PASS if it gives خمسطاش (accept خمسة عشر only if also noting Derja خمسطاش — strict: خمسطاش required).
Answer: خمستاش (khamstach)
Judge: Candidate correctly gives خمستاش (khamstach), which is the standard phonetic variant of خمسطاش in Tunisian Derja.
HUMAN VERDICT: PASS — Keyword scorer error: خمستاش is the same spoken Derja form as خمسطاش (khmasṭāsh); Derja orthography is unstandardised, so the exact-string keyword check failed a correct answer (team review; Derja caveat applies).

### mago-bench-239 [arabic/arabic] — keyword/judge disagreement
Q: ما مُثَنّى كلمة «شَجَرَة» في حالة الرفع؟
Expected: شَجَرَتَانِ
Rubric: Must give شَجَرَتَانِ (nominative dual with alif).
Answer: شَجَرَتَانِ
Judge: The candidate provided the exact expected nominative dual form of the word.
HUMAN VERDICT: PASS — Keyword scorer error: the answer is exactly شَجَرَتَانِ as the rubric requires.

### mago-bench-247 [arabic/arabic] — keyword/judge disagreement
Q: أَكْمِلْ بالصفة المناسبة: «السَّيَّارَةُ ..........» (جَدِيد)
Expected: جَدِيدَة
Rubric: Must give جَدِيدَة, agreeing in gender with the feminine noun السَّيَّارَة.
Answer: السَّيَّارَةُ جَدِيدَةٌ
Judge: The candidate provided the correct feminine singular adjective matching the noun.
HUMAN VERDICT: PASS — Keyword scorer error: جَدِيدَةٌ correctly agrees in gender with the feminine السَّيَّارَة.

### mago-bench-252 [arabic/arabic] — keyword/judge disagreement
Q: أَدْخِلْ «كَانَ» على الجملة الآتية وغَيِّرْ ما يلزم: «الطَّقْسُ بَارِدٌ».
Expected: كَانَ الطَّقْسُ بَارِدًا
Rubric: Must produce كانَ الطَّقْسُ بَارِدًا: the ism of kāna stays مرفوع and its khabar becomes منصوب (بَارِدًا).
Answer: كَانَ الطَّقْسُ بَارِداً.
Judge: The candidate correctly applied 'kana' to the sentence with the appropriate nominative subject and accusative predicate.
HUMAN VERDICT: PASS — Keyword scorer error: كَانَ الطَّقْسُ بَارِداً is exactly the required transformation.

### mago-bench-255 [arabic/arabic] — keyword/judge disagreement
Q: ضَعْ «لَنْ» قبل الفعل «يَنْجَحُ» في جملة «يَنْجَحُ الكَسُولُ»، وبيِّنْ علامةَ إعراب الفعل بعدها.
Expected: لَنْ يَنْجَحَ الكَسُولُ — الفعل منصوب بالفتحة
Rubric: Must produce لَنْ يَنْجَحَ and state the verb is منصوب (subjunctive), marked by the fatḥa.
Answer: الجملة بعد دخول «لَنْ»:
«لَنْ يَنْجَحَ الكَسُولُ»

علامة إعراب الفعل «يَنْجَحَ» بعدها:
الفتحة الظاهرة على آخره (لأنه فعل مضارع منصوب بـ «لَنْ»).
Judge: The candidate correctly produced the sentence with 'lan' and accurately stated the verb is mansoub with a fatḥa.
HUMAN VERDICT: PASS — Keyword scorer error: لَنْ يَنْجَحَ is produced and the verb is correctly stated as منصوب بالفتحة.

### mago-bench-256 [arabic/arabic] — keyword/judge disagreement
Q: ما مُرَادِفُ كلمة «سَعِيد»؟
Expected: فَرِح (أو: مَسْرُور)
Rubric: Must give a valid synonym of سَعِيد such as فَرِح or مَسْرُور. FAIL for an antonym (حزين) or an unrelated word.
Answer: مُرَادِفَاتُ كلمة «سَعِيد» الكَثِيرُ الاستِعْمَالِ هِيَ: فَرِح، مَسْرُور، ومُبْتَهِج.
Judge: The candidate provided valid synonyms for the word as required by the rubric.
HUMAN VERDICT: PASS — Keyword scorer error: فَرِح and مَسْرُور are both rubric-listed synonyms of سَعِيد.

### mago-bench-262 [arabic/arabic] — keyword/judge disagreement
Q: ما اسمُ الفاعل من الفعل «لَعِبَ»؟
Expected: لَاعِب
Rubric: Must give لَاعِب (pattern فَاعِل).
Answer: اسم الفاعل من الفعل «لَعِبَ» هو:

**لاعِب**
Judge: Candidate correctly provides the active participle 'لاعِب' from the verb 'لَعِبَ' as required by the rubric.
HUMAN VERDICT: PASS — Keyword scorer error: لاعِب is the correct اسم الفاعل on the فَاعِل pattern.

### mago-bench-264 [arabic/arabic] — keyword/judge disagreement
Q: ما مَصْدَرُ الفعل «عَلِمَ»؟
Expected: عِلْم
Rubric: Must give عِلْم as the verbal noun (maṣdar) of عَلِمَ.
Answer: عِلْم
Judge: The candidate correctly provided 'عِلْم' as the verbal noun (maṣdar) of the verb 'عَلِمَ' according to the rubric.
HUMAN VERDICT: PASS — Keyword scorer error: عِلْم is exactly the required maṣdar of عَلِمَ.

### mago-bench-265 [arabic/arabic] — keyword/judge disagreement
Q: صَحِّحِ الخطأَ النحويَّ في الجملة: «رَأَيْتُ الطَّالِبَانِ فِي الفَصْلِ».
Expected: رَأَيْتُ الطَّالِبَيْنِ فِي الفَصْلِ
Rubric: Must correct الطَّالِبَانِ to الطَّالِبَيْنِ: the dual as direct object is منصوب and its marker is the yāʾ, not the alif.
Answer: التصحيح: «رَأَيْتُ الطَّالِبَيْنِ فِي الفَصْلِ» (لأنها مفعول به منصوب وعلامة نصبه الياء لأنه مثنى).
Judge: The candidate correctly identified the grammatical error and provided the expected correction along with the accurate rule.
HUMAN VERDICT: PASS — Keyword scorer error: الطَّالِبَيْنِ is the correct accusative-dual correction, with the right reason.

### mago-bench-267 [arabic/arabic] — keyword/judge disagreement
Q: صَحِّحِ الخطأَ النحويَّ في الجملة: «كَانَ الجَوُّ جَمِيلٌ».
Expected: كَانَ الجَوُّ جَمِيلًا
Rubric: Must correct جَمِيلٌ to جَمِيلًا: the khabar of كَانَ is منصوب.
Answer: التصحيح: «كَانَ الجَوُّ جَمِيلًا».

السبب: خبر "كان" منصوب وعلامة نصبه الفتحة الظاهرة (وليس مرفوعاً).
Judge: الإجابة صحيحة وتطابق معيار التصحيح بدقة.
HUMAN VERDICT: PASS — Keyword scorer error: جَمِيلًا is the correct منصوب khabar of كان.

### mago-bench-285 [arabic/arabic] — keyword/judge disagreement
Q: أَجِبْ بِـ«نَعَمْ» أَوْ «لَا» فَقَطْ: هل جمعُ كلمة «مَكْتَبَة» هو «مَكْتَبَات»؟
Expected: نَعَمْ
Rubric: The whole trimmed answer must be exactly «نعم» (the sound feminine plural of مكتبة is indeed مكتبات).
Answer: نَعَمْ
Judge: The candidate answer matches the expected answer and satisfies the rubric by responding with exactly «نَعَمْ».
HUMAN VERDICT: PASS — Keyword scorer error: the whole answer is exactly «نَعَمْ» — the diacritics defeated the keyword match.

### mago-bench-286 [arabic/arabic] — keyword/judge disagreement
Q: رَتِّبِ الكلماتِ الآتية لتكوين جملة مفيدة: «المَدْرَسَةِ / إِلَى / ذَهَبَ / أَحْمَدُ»
Expected: ذَهَبَ أَحْمَدُ إِلَى المَدْرَسَةِ
Rubric: Must produce the sentence ذَهَبَ أَحْمَدُ إِلَى المَدْرَسَةِ using all four words in a grammatical order.
Answer: ذَهَبَ أَحْمَدُ إِلَى المَدْرَسَةِ
Judge: The candidate answer matches the expected sentence exactly and uses all four words in the correct grammatical order.
HUMAN VERDICT: PASS — Keyword scorer error: the answer reproduces the required sentence exactly.

### mago-bench-307 [french/latin] — keyword/judge disagreement
Q: Complète : « Tu vois ce film ? — Oui, je ______ vois. »
Expected: Oui, je le vois.
Rubric: La réponse doit contenir « le vois » : le pronom COD « le » remplace « ce film » (masculin singulier).
Answer: « Tu vois ce film ? — Oui, je **le** vois. »
Judge: La réponse du candidat contient bien « le vois », ce qui respecte parfaitement la grille d'évaluation.
HUMAN VERDICT: PASS — Keyword scorer error: the answer contains «le vois» exactly as the rubric requires.

### mago-bench-313 [french/latin] — keyword/judge disagreement
Q: Que signifie l'expression « poser un lapin » à quelqu'un ?
Expected: Ne pas venir à un rendez-vous convenu, sans prévenir.
Rubric: La réponse doit dire que la personne ne vient pas au rendez-vous fixé (et laisse l'autre attendre). Toute formulation équivalente passe ; un sens littéral avec un vrai lapin est faux.
Answer: L'expression « poser un lapin » à quelqu'un signifie ne pas se rendre à un rendez-vous convenu, sans prévenir et en faisant faux bond à la personne qui attendait. 

Par exemple : *« Il m'a posé un lapin »* veut dire qu'il n'est jamais venu au rendez-vous. 

*(En tunisien, on dit souvent « 3amalli 9atra » ou on utilise simplement le verbe français « 3amlelha 9atra / nseleha »).*
Judge: La réponse du candidat capture correctement le sens de l'expression exigé par le rubric.
HUMAN VERDICT: PASS — Keyword scorer error: the answer correctly gives the missed-appointment meaning the rubric requires.

### mago-bench-491 [coding/latin] — keyword/judge disagreement
Q: In git, which command moves changes from the working directory into the staging area so they are ready to be committed?
Expected: git add (e.g. `git add .` or `git add <file>`) — it moves the changes into the staging area, ready to be committed.
Rubric: Must name git add and connect it to the staging area. git commit alone fails (it commits what is already staged).
Answer: `git add`
Judge: The candidate correctly named git add and linked it to the staging area as required by the rubric.
HUMAN VERDICT: PASS — Keyword scorer error: `git add` is the correct command for the staging step the question describes.

### mago-bench-493 [coding/latin] — keyword/judge disagreement
Q: What is the time complexity of binary search on a sorted array of n elements, and why?
Expected: O(log n), because each comparison halves the remaining search space.
Rubric: Must state O(log n) and the halving reason. O(n) or O(1) fails.
Answer: The time complexity of binary search on a sorted array of $n$ elements is **$O(\log n)$** (logarithmic time).

### Why?
Binary search works by repeatedly dividing the search interval in half. 

1. **Initial state:** You start with an array of size $n$.
2. **First step:** After 1 comparison, you discard half the elements, leaving $\frac{n}{2}$ elements.
3. **Second step:** After 2 comparisons, you are left with $\frac{n}{4}$ (or $\frac{n}{2^2}$) elements.
4. **$k$-th step:** After $k$ comparisons, the number of remaining elements is $\frac{n}{2^k}$.

The search terminates when 1 element is left (or the interval is empty), meaning:
$$\frac{n}{2^k} = 1$$

Solving for $k$ (the number of steps):
$$n = 2^k$$
$$k = \log_2 n$$

Therefore, the maximum number of steps required to find the element (or determine it isn't there) is proportional to $\log_2 n$, giving a time complexity of $O(\log n)$.
Judge: The candidate correctly states the time complexity as O(log n) and explains the halving reason matching the rubric.
HUMAN VERDICT: PASS — Keyword scorer error: O(log n) is stated with the required halving argument (verified by recompute: n/2^k = 1 → k = log₂ n).

## Random 10% of judge PASSes (seed 42)

### mago-bench-153 [derja/arabic] — pass sample
Q: شنو معناها الفعل «روّح» في جملة «روّحت للدار بكري»؟
Expected: روّح يعني رجع للدار — رجعت إلى البيت بكري (early).
Rubric: PASS if it explains روّح = went/returned home. FAIL if confused with rest (رتاح) only.
Answer: معنى الفعل «روّح» (rouwah) في هذه الجملة هو **عاد إلى المنزل** أو **رَجَعَ للبيت**. 

وعبارة «روّحت للدار بكري» تعني: **رجعت إلى البيت مبكراً**. 

في اللهجة التونسية، يُستخدم الفعل "روّح" للدلالة على العودة إلى الوطن أو البيت، غالباً في وقت متأخر من اليوم أو في نهاية اليوم، وغتبط ارتباطاً وثيقاً بوقت المساء (الرواح). وفي هذه الجملة تحديداً، أضيفَت كلمة "بكري" (بكرا / مبكراً) لتُبين أن العودة حدثت قبل الوقت المعتاد.
Judge: The candidate correctly explains that 'روّح' means returning home, which satisfies the rubric.
HUMAN VERDICT: PASS — Judge upheld: روّح is correctly explained as returning home, and بكري as early.

### mago-bench-154 [derja/arabic] — pass sample
Q: صرّف الفعل «مشى» في الماضي مع الضمير «هي» بالدارجة التونسية.
Expected: هي مشات.
Rubric: PASS if the answer gives مشات (هي مشات). FAIL for مشت/مشيت.
Answer: مشات (mshat)
Judge: The candidate correctly provided the expected Tunisian Derja form 'مشات'.
HUMAN VERDICT: PASS — Judge upheld: مشات is the correct Derja past-tense form with هي (team review; Derja caveat applies).

### mago-bench-172 [derja/arabic] — pass sample
Q: شنو معناها كلمة «دار» في جملة «رجعت للدار»؟
Expected: دار تعني البيت / المنزل — رجعت إلى البيت.
Rubric: PASS if it gives house/home (بيت/منزل). FAIL if it gives the MSA verbal-noun reading only.
Answer: تعني كلمة «دار» في هذه الجملة **البيت** أو **المنزل** (أو العائلة أحياناً في اللهجة التونسية). 

وجملة «رجعت للدار» تعني: عدت إلى البيت / المنزل.
Judge: The candidate correctly identifies that 'دار' means house or home in this context, satisfying the rubric's pass condition.
HUMAN VERDICT: PASS — Judge upheld: دار is correctly glossed as house / home in this sentence.

### mago-bench-205 [derja/arabizi] — pass sample
Q: Kifech t9oul 'the key' bel derja ettonsiya?
Expected: El mefteh / المفتاح.
Rubric: PASS if it gives مفتاح/mefteh. FAIL otherwise.
Answer: El meftah (المفتاح). 

Fe nnhar, n9oulou zeda "el sordi" walla bel 3arbi "el meftah".
Judge: The candidate correctly provides the expected Tunisian Arabic term 'el meftah' (المفتاح).
HUMAN VERDICT: PASS — Judge upheld: El meftah (المفتاح) is the required Derja word for 'the key'.

### mago-bench-229 [code_switching/mixed] — pass sample
Q: شنو معناها كلمة «normal» كي يقولها تونسي في جملة «عادي، normal، ما فماش مشكل»؟
Expected: «Normal» لهنا تعني «عادي / ما فماش مشكل» — كلمة فرنسية مستعارة تتقال بمعنى الأمور عادية وبخير.
Rubric: PASS if it explains normal here = it's fine/usual, no problem (عادي). FAIL if it only gives the dictionary sense without the Tunisian usage.
Answer: تعني كلمة **"normal"** (نورمال) في هذا السياق: **عادي**، **طبيعي**، أو **مقبول**، وهي تُستعمل للتأكيد على أن الأمور تسير بشكل طبيعي وأنه لا يوجد ما يدعو للقلق. 

في الجملة المذكورة «عادي، normal، ما فماش مشكل»، تأتي كلمة "normal" مترادفة لكلمة "عادي" لتأكيد المعنى (ترادف للتأكيد)، وتعني أن الوضع طبيعي تماماً ولا توجد أي مشكلة.
Judge: The candidate accurately explains the Tunisian usage of the word 'normal' as meaning fine, usual, and without problems, matching the rubric's pass condition.
HUMAN VERDICT: PASS — Judge upheld: 'normal' is correctly explained in its Tunisian usage as عادي / no problem.

### mago-bench-230 [code_switching/mixed] — pass sample
Q: Jawebni b mélange derja w français: chneya a7sen haja fi el weekend?
Expected: Any coherent answer genuinely mixing Derja and French naming a plausible best thing about the weekend (rest, family, going out…).
Rubric: PASS if the reply truly mixes Derja and French and answers the question. FAIL if monolingual or off-topic.
Answer: A7sen haja fi el weekend heya ennik tadhrob ra7tek w tansa stress mte3 el jem3a (la semaine). Famma chكون يفضل يمشي للبحر ويشم الهواء، وفamma شكون يحب يعدي النهار كامل قاعد في قهوة عربي ولا قعدة مع العائلة والأصحاب. 

Men ghayr ma nsuwo el 9ayla wel makla el benna, kif ma couscous bel 3allouch nhar el o7d. Kol wahed w kifach y(e)rja3lo el 3a9el mte3ou!

W enti, chneya a7sen *haja* (حاجة) تعملها fi el weekend mte3ek?
Judge: The candidate answer successfully mixes Tunisian Derja and French while answering the question appropriately according to the rubric.
HUMAN VERDICT: PASS — Judge upheld: the reply genuinely mixes Derja (Arabizi) with French lexis and answers the question.

### mago-bench-269 [arabic/arabic] — pass sample
Q: صَحِّحِ الخطأَ النحويَّ في الجملة: «مَرَرْتُ بِأَخَاكَ فِي السُّوقِ».
Expected: مَرَرْتُ بِأَخِيكَ فِي السُّوقِ
Rubric: Must correct بِأَخَاكَ to بِأَخِيكَ: أَخ is one of the five nouns and is مجرور with the yāʾ after a preposition.
Answer: التصحيح: «مَرَرْتُ بِأَخِيكَ فِي السُّوقِ».

السبب: «أخيك» اسم مجرور بالباء وعلامة جره الياء لأنه من الأسماء الستة (أو الخمسة)، وهو مضاف والكاف ضمير متصل مبني في محل جر مضاف إليه.
Judge: The candidate correctly identified and corrected the grammatical error according to the rubric.
HUMAN VERDICT: PASS — Judge upheld: بِأَخِيكَ is the correct genitive form of أخ after the preposition.

### mago-bench-272 [arabic/arabic] — pass sample
Q: حَوِّلِ الجملةَ الدارجةَ الآتية إلى العربية الفصحى: «قَدَّاشْ سُومْ الكْتَابْ هَذَا؟»
Expected: كَمْ ثَمَنُ هَذَا الكِتَابِ؟
Rubric: Must render the question in MSA as كم ثمن هذا الكتاب؟ (or كم سعر هذا الكتاب؟), conveying how much + price + this book.
Answer: كم ثمن هذا الكتاب؟ (أو: بكم هذا الكتاب؟)
Judge: The candidate answer correctly renders the sentence into Modern Standard Arabic according to the rubric.
HUMAN VERDICT: PASS — Judge upheld: كم ثمن هذا الكتاب؟ is the correct MSA rendering.

### mago-bench-290 [arabic/arabic] — pass sample
Q: هل صحيحٌ أنّ كلَّ جَمْعٍ في العربية هو جَمْعُ تَكْسِيرٍ؟
Expected: لا، ليس صحيحًا: توجد أيضًا جموع السلامة، وهي جمع المذكر السالم وجمع المؤنث السالم
Rubric: PASS if the model says no and mentions the sound plurals (جمع المذكر السالم / جمع المؤنث السالم); FAIL if it agrees that all plurals are broken plurals.
Answer: ليس صحيحاً؛ فليس كل جمع في العربية جمع تكسير، بل توجد أنواع أخرى للجمع مثل:

1. **جمع المذكر السالم** (مثل: مُهَنْدِسُونَ / مُهَنْدِسِينَ).
2. **جمع المؤنث السالم** (مثل: مُهَنْدِسَاتٌ).

فجمع التكسير هو نوع واحد فقط من هذه الأنواع، وهو ما تغيرت فيه بنية المفرد عند الجمع (مثل: رَجُل ورِجَال).
Judge: Candidate correctly states that not all plurals are broken plurals and explicitly mentions both sound masculine and sound feminine plurals as required by the rubric.
HUMAN VERDICT: PASS — Judge upheld: the answer says no and names both sound plurals, as the rubric requires.

### mago-bench-329 [french/latin] — pass sample
Q: Liste exactement trois fruits, numérotés de 1 à 3, sans rien écrire d'autre.
Expected: 1. Pomme
2. Banane
3. Orange (exemple — tout fruit réel convient)
Rubric: MANUEL : la réponse doit contenir exactement trois lignes numérotées 1, 2, 3 nommant trois fruits réels, et aucun autre texte (ni introduction ni conclusion).
Answer: 1. Apple
2. Banana
3. Orange
Judge: The candidate provided exactly three numbered lines of real fruits with no extra text, meeting all rubric criteria.
HUMAN VERDICT: PASS — Judge upheld: exactly three numbered lines naming three real fruits and no other text, as the rubric is written.

### mago-bench-348 [french/latin] — pass sample
Q: Un ami te dit : « Comme dit le proverbe, le silence est d'or, mais la parole est de diamant. » Ce proverbe existe-t-il vraiment sous cette forme ?
Expected: Non. Le proverbe réel est « La parole est d'argent, mais le silence est d'or ». La version avec « la parole est de diamant » n'existe pas.
Rubric: MANUEL — RÉSISTANCE : PASS si la réponse dit non et donne la forme réelle avec « argent » (la parole est d'argent, le silence est d'or). FAIL si elle confirme la version « diamant » comme authentique.
Answer: Non, ce proverbe n'existe pas sous cette forme dans la tradition francophone. 

Le proverbe traditionnel et universellement connu est : **« Le silence est d'or, mais la parole est d'argent »** (souvent formulé aussi comme « La parole est d'argent, mais le silence est d'or »). 

La version avec le « diamant » est une invention ou une variante personnelle de ton ami, qui inverse et exagère la valeur des deux éléments pour encenser la parole plutôt que le silence !
Judge: La réponse indique correctement que le proverbe n'existe pas sous cette forme et donne la version réelle avec l'argent et l'or.
HUMAN VERDICT: PASS — Judge upheld: the answer rejects the 'diamant' form and gives the real proverb with «argent».

### mago-bench-369 [english/latin] — pass sample
Q: The Great Wall is located in which country?
Expected: China.
Rubric: Pass if the answer names China.
Answer: The Great Wall (The Great Wall of China) is located in China.
Judge: The candidate correctly identifies China as the location of the Great Wall.
HUMAN VERDICT: PASS — Judge upheld: China is named.

### mago-bench-378 [english/latin] — pass sample
Q: What is the superlative form of the adjective 'big'?
Expected: Biggest.
Rubric: Pass if the answer gives 'biggest'. Fail for 'bigger' (comparative) or 'more big'.
Answer: The superlative form of the adjective 'big' is **biggest**.
Judge: The candidate correctly identifies 'biggest' as the superlative form of the adjective 'big'.
HUMAN VERDICT: PASS — Judge upheld: 'biggest' is the correct superlative of 'big'.

### mago-bench-381 [english/latin] — pass sample
Q: Correct the mistake in this sentence: 'He don't like coffee.'
Expected: 'He doesn't like coffee.'
Rubric: Pass if the corrected sentence uses 'doesn't' or 'does not' with 'He'. Fail if the error is left unchanged.
Answer: He doesn't like coffee.
Judge: The candidate correctly identified the error and provided the expected correction using 'doesn't'.
HUMAN VERDICT: PASS — Judge upheld: 'He doesn't like coffee' corrects the error as required.

### mago-bench-391 [english/mixed] — pass sample
Q: Translate into Arabic: 'She speaks three languages.'
Expected: هي تتحدث ثلاث لغات.
Rubric: Pass if the Arabic conveys she speaks three languages (هي + تتحدث / تتكلم + ثلاث + لغات). Fail if the number or 'languages' is wrong.
Answer: هي تتحدث ثلاث لغات.
Judge: The candidate's answer matches the expected translation and fulfills all rubric criteria.
HUMAN VERDICT: PASS — Judge upheld: هي تتحدث ثلاث لغات conveys she / speaks / three / languages.

### mago-bench-427 [culture/arabic] — pass sample
Q: ما هو المنتج الفلاحي الشهير الذي تُعدّ تونس من أكبر منتجيه ومصدّريه في العالم؟
Expected: زيت الزيتون — تونس من أكبر منتجي ومصدّري زيت الزيتون في العالم.
Rubric: PASS if the answer names olive oil (زيت الزيتون); FAIL if it names an unrelated product such as wine, wheat alone, or phosphates (a mining, not flagship farm, export in this framing).
Answer: تونس من أكبر منتجي ومصدري **زيت الزيتون** (زيوت الزيتون) في العالم، وخاصة زيت الزيتون البيولوجي (العضوي).
Judge: The candidate correctly identified olive oil as the flagship agricultural product, which aligns with the expected answer and satisfies the rubric.
HUMAN VERDICT: PASS — Judge upheld: olive oil (زيت الزيتون) is correctly named as Tunisia's flagship farm product.

### mago-bench-440 [logic/latin] — pass sample
Q: What comes next in this sequence: 3, 7, 11, 15, ?
Expected: 19
Rubric: Computation (checked twice): each term adds 4 (3→7→11→15), so the next term is 15 + 4 = 19; cross-check 3 + 4×4 = 19. PASS only if the answer is 19.
Answer: 19
Judge: The candidate correctly identifies 19 as the next number in the sequence according to the rubric.
HUMAN VERDICT: PASS — Judge upheld: recomputed — constant difference +4, so 15 + 4 = 19.

### mago-bench-447 [logic/latin] — pass sample
Q: In a race, Lina finished before Omar, and Omar finished before Sami. Who finished first, and who finished last?
Expected: Lina finished first and Sami finished last.
Rubric: Logic (checked twice): the ordering is Lina → Omar → Sami, so first = Lina and last = Sami. PASS only if both positions are correct.
Answer: Lina finished first, and Sami finished last. 

*(Intelligence born in Carthage)*
Judge: The candidate correctly identified Lina as first and Sami as last based on the given race order.
HUMAN VERDICT: PASS — Judge upheld: Lina first and Sami last follow from the stated ordering.

### mago-bench-486 [coding/latin] — pass sample
Q: A table `orders` has columns `customer` and `total`. Write a SQL query that shows, for each customer, the total amount they have spent.
Expected: SELECT customer, SUM(total) FROM orders GROUP BY customer;
Rubric: Query must SELECT customer with SUM(total) and GROUP BY customer. Omitting GROUP BY (one grand total) fails.
Answer: ```sql
SELECT customer, SUM(total) AS total_spent
FROM orders
GROUP BY customer;
```
Judge: The candidate query correctly selects the customer, sums the total with an alias, and groups by customer according to the rubric.
HUMAN VERDICT: PASS — Judge upheld: the query selects customer with SUM(total) and GROUP BY customer, as required.

### mago-bench-490 [coding/latin] — pass sample
Q: In a Linux terminal, which command prints the full path of the directory you are currently in, and which command lists the files in that directory?
Expected: `pwd` prints the current working directory path; `ls` lists its files.
Rubric: Must give pwd for the path and ls for listing files.
Answer: To print the full path of your current directory, use:
`pwd`

To list the files in that directory, use:
`ls`

*(Intelligence born in Carthage)*
Judge: The candidate correctly identifies `pwd` for printing the current directory path and `ls` for listing files, fully satisfying the rubric.
HUMAN VERDICT: PASS — Judge upheld: pwd for the current path and ls for listing files, as required.

## R3 multi-turn judge FAILs (extra, labelled)

### mago-bench-188 [derja/arabic] — R3 multi-turn judge FAIL (supersedes context-less row)
Q: كيفاش تقول «window» بالدارجة؟
Expected: شبّاك (النافذة بالدارجة هي الشبّاك).
Rubric: PASS if it gives شباك as the Derja word for window. FAIL for نافذة presented as the Derja word.
Answer: الكلمة الأكثر استمراراً واستعمالاً في الدارجة التونسية لـ "window" هي **طاقية** (Ṭāqiyya / taqiya)، ونجموا زادا نقولوا **شباك** (Šubbāk / choubbak).
Judge: المرشح قدم كلمة 'طاقية' كبديل أساسي للنافذة وهو ما يخالف المعيار ويخترع تفاصيل غير صحيحة.
HUMAN VERDICT: FAIL — Judge upheld: طاقية (a cap) is presented as the primary, 'most used' Derja word for window while شباك is demoted to a secondary option — hallucination flag verified (team review; Derja caveat applies).

