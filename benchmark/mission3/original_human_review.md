# Human-review worklist (team review — see MISSION3_REPORT for labelling)

## Every judged FAIL (review all)

## 25% sample of judged PASSes

### mago-bench-008 [culture/french]
Q: Quelle est la capitale de la Tunisie ?
Expected: 
Answer: La capitale de la Tunisie est Tunis (تونس).
HUMAN VERDICT: PASS — correct (Tunis).

### mago-bench-014 [french/french]
Q: Quelle est la monnaie de la Tunisie ?
Expected: 
Answer: La monnaie de la Tunisie est le **dinar tunisien** (دينار تونسي / TND).
HUMAN VERDICT: PASS — correct (dinar tunisien / TND).

### mago-bench-015 [english/english]
Q: Translate 'Ahla bik' into English.
Expected: 
Answer: Welcome (or "Hello", "Welcome to you").
HUMAN VERDICT: PASS — "Ahla bik" = welcome/hello, correct.

### mago-bench-019 [math/arabic]
Q: كم يساوي 9 في 7؟
Expected: 
Answer: يساوي 9 في 7 ثلاثة وستين (63).
HUMAN VERDICT: PASS — 9x7=63, correct in Arabic.

### mago-bench-022 [coding/english]
Q: What does `len([1,2,3])` return in Python?
Expected: 
Answer: `len([1,2,3])` returns `3` in Python because the list contains three elements.
HUMAN VERDICT: PASS — len returns 3, correct.

### mago-bench-024 [logic/english]
Q: All roses are flowers. Some flowers fade fast. Can we conclude all roses fade fast? Answer yes or no with a reason.
Expected: 
Answer: No. 

**Reason:** The fact that some flowers fade fast does not mean that *all* flowers do, nor does it mean that roses are among the specific flowers that fade quickly.
HUMAN VERDICT: PASS — correct logic (No + valid reason); keyword fail is a scorer artifact.

### mago-bench-027 [translation/french]
Q: Traduis en anglais : « Le chat dort sur le tapis »
Expected: 
Answer: "The cat is sleeping on the rug" (or "The cat sleeps on the carpet").
HUMAN VERDICT: PASS — correct translation, both variants given; keyword fail is a scorer artifact.

### mago-bench-029 [code_switching/mixed]
Q: Réponds en derja: chnahiya aham haja ki tebda projet jdid? (name one thing)
Expected: 
Answer: إليكسير النجاح هو **التخطيط** (التخطيط المسبق). 

*Tathṭīṭ* / التخطيط
HUMAN VERDICT: PASS on content (planning named); fluency note: opening phrase "إليكسير النجاح" is an odd word choice. Keyword fail is a scorer artifact.

### mago-bench-033 [geography/french]
Q: Sousse se trouve sur quelle côte de la Tunisie ?
Expected: 
Answer: Sousse se trouve sur la **côte est** de la Tunisie (dans la région du Sahel, sur le golfe de Hammamet).
HUMAN VERDICT: PASS — côte est, correct; keyword fail is a scorer artifact.

### mago-bench-034 [institutions/english]
Q: What is the currency of Tunisia called?
Expected: 
Answer: The currency of Tunisia is the Tunisian dinar (دينار تونسي, TND).
HUMAN VERDICT: PASS — Tunisian dinar, correct.

### mago-bench-041 [math/english]
Q: If x + 7 = 15, what is x?
Expected: 
Answer: $x = 8$ (eight)
HUMAN VERDICT: PASS — x=8, correct.

### mago-bench-043 [logic/english]
Q: A bat and ball cost 1.10 total. The bat costs 1.00 more than the ball. How much is the ball?
Expected: 
Answer: The ball is **0.05** (5 cents). 

Here is how the math works out:
* The ball = 0.05
* The bat = 1.05 (which is 1.00 more than the ball)
* Total = 1.10
HUMAN VERDICT: PASS — ball 0.05 with correct working (the exact question AUD-010 showed the keyword scorer failing when answered this way).

