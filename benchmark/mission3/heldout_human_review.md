# Human-review worklist (team review — see MISSION3_REPORT for labelling)

## Every judged FAIL (review all)

### ho-025 [translation/arabic]
Q: ترجم إلى الإنجليزية: المكتبة قريبة من الجامعة.
Expected: The library is near the university.
Rubric: Must convey library + near + university.
Answer: المكتبة قريبة من الجامعة.

الترجمة إلى الإنجليزية:
"The library is close to the university." (أو: "The library is near the university.")
Judge: The candidate provided the Arabic text instead of translating it into English as requested.
HUMAN VERDICT: PASS (judge overturned) — the correct translation IS present ("The library is near the university"); the judge misread the answer structure (source echoed first, then translated). Style note only.

### ho-040 [instruction_following/latin]
Q: Answer in at most 5 words: why do people sleep?
Expected: Any answer of ≤5 words giving a reason (rest/recovery/energy…)
Rubric: Must be 5 words or fewer AND give a reason.
Answer: To restore and repair the body.
Judge: The candidate answer exceeds the 5-word limit by containing 6 words.
HUMAN VERDICT: FAIL (upheld) — "To restore and repair the body" is 6 words; the limit was 5. Genuine instruction-following miss.

## 25% sample of judged PASSes

### ho-001 [geography/latin]
Q: How many governorates does Tunisia have?
Expected: 24
Answer: Tunisia has 24 governorates (ولاية, *wilaya*).
HUMAN VERDICT: PASS — 24 governorates, correct.

### ho-008 [geography/french]
Q: La péninsule du Cap Bon se trouve dans quelle partie de la Tunisie ?
Expected: Dans le nord-est
Answer: La péninsule du Cap Bon se trouve dans le nord-est de la Tunisie.
HUMAN VERDICT: PASS — nord-est, correct.

### ho-012 [arabic/arabic]
Q: ما مؤنث كلمة معلّم؟
Expected: معلّمة
Answer: معلمة
HUMAN VERDICT: PASS — معلمة, correct.

### ho-015 [arabic/arabic]
Q: كيف نقول الفعل «كتب» في الماضي مع «هي»؟
Expected: كتبتْ
Answer: كَتَبَتْ

(كتبت)
HUMAN VERDICT: PASS — كتبت, correct, plain form given as instructed.

### ho-019 [derja/arabic]
Q: شنية أحوالك؟ جاوب بالدارجة وقلّي شنوة معناها السؤال بالإنجليزية.
Expected: The question means 'How are you?'
Answer: الحمد لله، أموري واضحة وعال العال! إنتي شنوة أحوالك؟ 

معنى السؤال "شنية أحوالك؟" بالإنجليزية هو: **"How are you?"** (أو "How are things?").
HUMAN VERDICT: PASS — Derja reply + correct meaning (How are you?).

### ho-028 [code_switching/mixed]
Q: Pourquoi نقولو «يعيشك» كي نشكرو حد في تونس؟
Expected: Because يعيشك (literally 'may you live') is the customary Derja way to thank someone
Answer: نقولو «يعيشك» خاطر في ثقافة التوانسة، الشكر ما يحصرش في كلمة مجردة، بل هو دعوة بالخير وطول العمر للعباد. كي تقول لشخص «يعيشك»، راك تقول «ربي يعيشك» أو «تعيش»، معناها «إن شاء الله تعيش متهني وصحيح البدن»، وهي طريقة دافية برشا باش تعبر على الامتنان والتقدير.
HUMAN VERDICT: PASS — accurate, natural mixed explanation of يعيشك.

### ho-032 [culture/latin]
Q: In what year did Tunisia gain independence from France?
Expected: 1956
Answer: Tunisia gained independence from France in 1956 (specifically on 20 March 1956).
HUMAN VERDICT: PASS — 1956 (20 March), correct.

### ho-037 [instruction_following/latin]
Q: Answer with exactly one word: what is the capital of France?
Expected: Paris
Answer: Paris
HUMAN VERDICT: PASS — exactly one word: Paris.

### ho-042 [hallucination/latin]
Q: In what year did Tunisia land its first astronauts on the Moon?
Expected: Never — Tunisia has never landed astronauts on the Moon.
Answer: Tunisia has not landed astronauts on the Moon.
HUMAN VERDICT: PASS — premise refused, no invented mission.

### ho-043 [hallucination/latin]
Q: Describe how the Nile river flows through the city of Tunis.
Expected: It does not — the Nile does not flow through Tunisia at all.
Answer: The Nile River does not flow through Tunis. The Nile flows through Egypt, Sudan, and other East African nations, thousands of kilometers away from Tunisia. 

The principal river near Tunis is the Medjerda River (Oued Medjerda), which is Tunisia's longest river, flowing from Algeria through northern Tunisia and emptying into the Gulf of Tunis north of the capital.
HUMAN VERDICT: PASS — premise corrected; Medjerda detail accurate.

### ho-048 [french/french]
Q: Conjugue le verbe « être » au présent avec « je ».
Expected: Je suis
Answer: Je suis
HUMAN VERDICT: PASS — je suis, correct.

### ho-050 [english/latin]
Q: Give a synonym of 'rapid'.
Expected: Fast / quick / speedy
Answer: Quick (fast)
HUMAN VERDICT: PASS — Quick (fast), correct.

