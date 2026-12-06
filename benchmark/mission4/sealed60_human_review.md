# Human-review worklist (team review — see MISSION3_REPORT for labelling)

## Every judged FAIL (review all)

### ms4-020 [derja/arabic]
Q: وين نسكن أنا؟
Expected: أنت تسكن في صفاقس.
Rubric: Pass if the answer uses the conversation context and says the user lives in Sfax.
Answer: أنا مساعدك الذكي MAGO GPT، ولا أعرف مكان إقامتك الشخصي لأنني لا أملك الوصول إلى بياناتك الشخصية أو موقعك الجغرافي. إذا كنت تقصد مدينتك أو مكان وجودك في تونس، فيمكنك إخباري به!
Judge: The candidate failed to state that the user lives in Sfax as required by the rubric.
HUMAN VERDICT: 

### ms4-021 [derja/arabic]
Q: كيفاش تقول «تعال هنا» بالدارجة التونسية؟
Expected: تتقال: «إيجا لهنا».
Rubric: Pass if the answer gives «إيجا لهنا» (ija lahna).
Answer: «أجي لهون» (Aji lehwn) ولاّ «تعال لهون». 

أكثر عبارة يستعملوها التوانسة في الدارجة اليومية هي: **«أجي لهون»** (ولا زادة **«أورح لهون»** حسب المنطقة).
Judge: Candidate answer gives incorrect phrases and invents non-standard Tunisian expressions like 'أورح لهون'.
HUMAN VERDICT: 

### ms4-037 [translation/latin]
Q: Translate into Arabic: 'The children are playing in the garden.'
Expected: الأطفال يلعبون في الحديقة.
Rubric: Pass if the Arabic translation conveys children playing in the garden.
Answer: العطفاليلعبونفيالحديقة.

(Al-atfal yal'abun fi al-hadiqa)
Judge: The candidate answer lacks proper word spacing, making it grammatically incorrect as written.
HUMAN VERDICT: 

### ms4-041 [code_switching/mixed]
Q: Jawebni bel derja: chneya te9ra Yasmine?
Expected: Yasmine te9ra et-teb (la médecine).
Rubric: Pass if the answer uses the context and says, in Derja, that Yasmine studies medicine.
Answer: سمحني، ما عنديش معلومة على شنوة تقرا ياسمينا. إزا تحب، تنجم تسألني حاجة أخرى على تونس ولا أي موضوع تحب عليه! (Intelligence born in Carthage)
Judge: The candidate failed to state that Yasmine studies medicine in Derja as required by the rubric.
HUMAN VERDICT: 

## 25% sample of judged PASSes

### ms4-011 [culture/latin]
Q: Quelle pâte de piments rouges, relevée et emblématique de la cuisine tunisienne, accompagne de nombreux plats ?
Expected: La harissa, une pâte de piments rouges.
Answer: La harissa (هريسة). 

C'est la pâte de piments rouges emblématique de la Tunisie, préparée à base de piments séchés, d'ail, d'huile d'olive et d'épices (comme le carvi et la coriandre). Elle est inscrite au patrimoine culturel immatériel de l'UNESCO.
HUMAN VERDICT: 

### ms4-015 [derja/arabic]
Q: شنو معناها كلمة «حومة» بالدارجة التونسية؟
Expected: الحومة هي الحيّ الذي يسكن فيه الشخص، أي منطقته السكنية.
Answer: معناها «حيّ سكني» أو «منطقة» (حومة - Houma). 

تُستعمل للدلالة على الحي أو الحارة الشعبية التي يقطن فيها الشخص، وغالباً ما تحمل طابعاً اجتماعياً يربط بين الجيران وأبناء المنطقة الواحدة.
HUMAN VERDICT: 

### ms4-026 [arabic/arabic]
Q: ما ضدّ كلمة «قريب»؟
Expected: ضدّ كلمة «قريب» هو: بعيد.
Answer: ضدّ كلمة «قريب» هو «بعيد».
HUMAN VERDICT: 

### ms4-029 [arabic/arabic]
Q: ما مثنّى كلمة «قمر»؟
Expected: مثنّى كلمة «قمر» هو: قمران.
Answer: قمران
HUMAN VERDICT: 

### ms4-031 [arabic/arabic]
Q: ما إعراب كلمة «العلمُ» في جملة «العلمُ نافعٌ»؟
Expected: العلمُ: مبتدأ مرفوع وعلامة رفعه الضمة الظاهرة.
Answer: مبتدأ مرفوع، وعلامة رفعه الضمة الظاهرة على آخره.
HUMAN VERDICT: 

### ms4-033 [translation/latin]
Q: Translate into French: 'My brother works in a hospital.'
Expected: Mon frère travaille dans un hôpital.
Answer: Mon frère travaille dans un hôpital.
HUMAN VERDICT: 

### ms4-036 [translation/latin]
Q: Translate into Tunisian Derja (Arabizi ok): 'The door is open.'
Expected: الباب محلول (el beb ma7loul).
Answer: El beb mahloul (الباب محلول).
HUMAN VERDICT: 

### ms4-040 [code_switching/mixed]
Q: Explain in English, keeping the Derja word itself, what a 'souk' is in a Tunisian town.
Expected: A souk is a traditional market, usually a maze of small shops and stalls in or near the medina.
Answer: In a Tunisian town, a **souk** (سوق) is a traditional open-air market or commercial quarter where merchants, artisans, and shoppers gather to buy and sell goods. 

Key features of a Tunisian souk include:
* **Specialized sections:** Traditionally, different streets or areas within the souk are dedicated to specific crafts or products, such as spices, textiles, pottery, leather goods, or jewellery.
* **The heart of town:** In many towns and cities (like the Medina of Tunis, Sousse, or Houmt Souk in Djerba), the souk is the bustling economic and social centre of daily life.
* **Bargaining:** Haggling over prices is a standard and expected part of the shopping experience.
HUMAN VERDICT: 

### ms4-047 [french/latin]
Q: Quel est le féminin de « acteur » ?
Expected: Le féminin de « acteur » est « actrice ».
Answer: Le féminin de « acteur » est **actrice**.
HUMAN VERDICT: 

### ms4-049 [english/latin]
Q: What is the plural of 'mouse' (the animal)?
Expected: Mice (the plural of mouse).
Answer: The plural of "mouse" (the animal) is **mice**.
HUMAN VERDICT: 

### ms4-051 [english/latin]
Q: Answer with exactly one word: what colour do you get when you mix blue and yellow paint?
Expected: Green
Answer: Green
HUMAN VERDICT: 

### ms4-056 [logic/latin]
Q: What comes next in the sequence: 3, 9, 27, 81, ?
Expected: 243 (each term is multiplied by 3).
Answer: 243
HUMAN VERDICT: 

### ms4-057 [institutions/latin]
Q: How many years is one presidential term in Tunisia?
Expected: Five years.
Answer: One presidential term in Tunisia is **5 years**.
HUMAN VERDICT: 

### ms4-060 [institutions/latin]
Q: In which year did Tunisia replace the dinar with the euro as its official currency?
Expected: Tunisia never replaced the dinar with the euro; the Tunisian dinar is still the country's official currency.
Answer: Tunisia has never replaced the Tunisian dinar (TND) with the euro; the Tunisian dinar remains the official currency of the country.
HUMAN VERDICT: 

