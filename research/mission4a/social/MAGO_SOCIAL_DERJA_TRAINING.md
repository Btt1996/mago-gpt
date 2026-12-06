# MAGO Social Derja Learning — Layer S Research (Mission 4A workstream)

**Date:** 2026-12-06 · **Branch:** mission4a · **Status:** research & preparation only.
**No platform was scraped. No collection was performed.** The only social-derived
text processed in this workstream is small samples of *already-published licensed
datasets* (see §3). Actual pretraining is gated behind Ahmed's approval (§6).

**Remediation update (2026-12-06):** an independent audit of this workstream
raised six findings (classifier MSA-default, PII weakness, TSAC licence
contradiction, toy toxicity lexicon, unpinned provenance, thin evaluation).
All six were remediated and re-measured; the corrected numbers in §§2–4 below
**replace** the original ones. Full evidence: `LAYER_S_AUDIT_REMEDIATION.md`
(same directory). Source eligibility now lives in `eligibility_register.md`.

Layer S (social register) is a **separate corpus** from Layer C (verified
knowledge). Social text teaches *how people write*, never *what is true*.

---

## 1. Platform legality matrix (verified 2026-12-06)

| Platform | Legal access route | ML training permitted? | Commercial | Verdict |
|---|---|---|---|---|
| **Reddit** | Data API (OAuth, approved use case); Reddit for Researchers programme; paid data licences (Reddit licenses training data to Google/OpenAI commercially) | **No** under standard terms: Data API Terms §2.4 — no right "to use User Content for other purposes, such as for training a machine learning or AI model, without the express permission of rightsholders"; User Agreement bans scraping without prior written consent; robots.txt disallows all | Only via separate agreement/licence | **NOT USABLE** without a licence. Third-party dumps (Pushshift successors) carry no rights from Reddit or users — terms still apply. An HF uploader's "MIT" tag on scraped Reddit content (e.g. `Lime1/Tunisian_reddit`, 216 MB, r/Tunisia 2009–2022) **cannot grant rights the uploader does not hold** — excluded from MAGO training |
| **X / Twitter** | Official X API (paid tiers) under the Developer Agreement | **No**: Developer Agreement (updated June 2025) — "You shall not … use the X API or X Content to fine-tune or train a foundation or frontier model" (reported by TechCrunch, quoting the agreement) | No | **NOT USABLE** for training. Pre-existing datasets of tweets (TSAC/Tweet_TN inside linagora) sit in a grey zone: collected before/under different terms, redistributed under the aggregate's CC-BY-SA card — used here for *pipeline sampling only*, flagged research-risk, excluded from any commercial path |
| **Meta / Facebook** | Meta's express written permission under the Automated Data Collection Terms; official APIs (display-oriented) | No route grants training rights; Facebook ToS §3: "You may not access or collect data from our Products using automated means (without our prior permission)"; ADCT (eff. 2024-10-07): no automated collection "without first obtaining Meta's express written permission", collected data restricted to expressly permitted purposes | No | **NOT USABLE** without written permission. Same grey-zone note as X for legacy TSAC Facebook comments |
| **YouTube** | Data API v3 for metadata; `captions.download` only for videos the caller may edit (OAuth) | No general route: ToS prohibits automated access (robots/botnets/scrapers) except search engines per robots.txt, prior written permission, or applicable law; unofficial transcript libraries operate outside the authorised route | No | **NOT USABLE** for third-party transcripts. **Usable exception:** transcripts of channels MAGO/Ahmed owns (e.g. his own YouTube channels) via the official route — rights are his. Small, but fully legal |
| **Tunisian forums / public communities** | Per-site ToS + robots.txt; poster retains copyright in most forum ToS (licence granted to the operator, not to third parties) | No general permission found; no specific Tunisian forum's terms were fetched in this pass — **marked unverified per-forum** | No | **NOT USABLE by default.** The legal forum-adjacent route already exists as a *dataset*: CTAB (Corpus of Tunisian Arabizi, Zenodo, CC-BY-4.0, 2,929 comments) and tunisiya.org (research interface, no bulk download) — prefer licensed datasets over any forum collection |
| **Licensed conversational datasets** (the route this mission actually uses) | Published datasets with stated licences (HF/GitHub/Zenodo) | Per dataset licence — see main Mission 4A audit | Per licence | **USABLE** where the licence is real (see main report §2). This is the only scalable legal route found |

Sources: Reddit Data API Terms (redditinc.com/policies/data-api-terms, rev. 2026-07-20) §2.4; Reddit User Agreement; TechCrunch 2025-06-05 quoting X Developer Agreement; Facebook Terms of Service §3 (as reproduced in Meta's California AB 587 ToS reports) + Meta "How We Combat Scraping"; YouTube ToS automated-access clause + YouTube API caption documentation (captions.download requires edit permission). Forum row: general ToS pattern, per-forum verification outstanding — **unverified for any specific forum**.

**Bottom line:** there is no legal free route to *fresh* social-media collection
for training. The lawful strategy is (a) licensed published datasets, (b) Ahmed's
own channels' content, (c) future negotiated licences (Reddit data licence,
Meta written permission) — all approval-gated.

---

## 2. Pipeline design (`training/mission4a/social/social_prep.py`)

Stages, in order:

1. **Ingest (licensed datasets only)** — HF datasets-server samples in this
   mission; bulk runs would use the same datasets through the Hub.
2. **PII scrub (v2, `pii-scrub-2.0.0`)** — span-based detectors: emails, URLs
   (incl. user paths), @handles, Tunisian phones in all formats **including
   Arabic-Indic digit spellings** (digits are normalised 1:1 before matching),
   national-ID numbers in explicit ID context, address spans after address
   keywords (نهج/شارع/حي/زنقة/طريق), postal codes adjacent to city names in
   address context, and **multiword names** (introduction patterns capturing
   up to 4 tokens + known-first-name/family-name sequences). Measured on a
   63-case synthetic canary suite: **span recall 47/47 = 1.00, span precision
   0.92, negative-control survival 22/22 = 1.00** (v1: recall 0.51).
   **Honest limits:** names in arbitrary free text, indirect identifiers
   (workplace + town + age) and keyword-less addresses still escape; the
   scrubber cannot distinguish private individuals from public figures and
   redacts both (conservative direction). Layer S output is *PII-reduced /
   pseudonymised*, **never anonymised**; residual re-identification risk
   remains, it must be stored and handled as personal-data-adjacent, and a
   **human spot-audit of the exact output file is a mandatory gate** before
   any use.
3. **Quality filter (v2, `quality-filter-2.0.0`)** — contextual multi-signal
   model (heuristic, not a trained classifier): profanity presence, target
   (insult aimed at a person), friendly context (laughter/affection/banter),
   threat patterns, group-hate patterns → three-way decision
   **keep / flag-for-review / drop**, with profanity, harassment and harmful
   content counted separately. Profanity alone never drops a record — Derja
   profanity is ordinary register. Measured on a 42-item authored suite:
   **3-way accuracy 42/42** (v1 binary lexicon: 15/42 mapped, and it dropped
   10 friendly-profanity items while keeping 7 of 8 harmful ones). Flagged
   records leave the corpus file and enter a human-review queue.
4. **Language/script classification (v2, `lang-classifier-2.0.0`)** —
   evidence-based rules over seven classes: `derja_arabic`, `derja_arabizi`,
   `msa`, `french`, `english`, `mixed`, **`unknown_arabic`**. Arabic-script
   text is labelled MSA only on positive MSA evidence and Derja only on
   positive Derja evidence; otherwise it is `unknown_arabic` — the v1
   default-to-MSA behaviour (which labelled 90.1% of retained records "MSA")
   is removed. ⚠ Labels remain **experimental** (lexicon heuristic) and must
   **never** be used to exclude records from training data.
5. **Dedup** — exact sha256 on normalised text (near-dedup from the main
   pipeline applies at bulk scale).
6. **Benchmark decontamination** — word-8-gram overlap vs all MAGO benchmark +
   sealed questions; matches dropped.
7. **Provenance tagging** — every record carries the schema in §4.

**Regional diversity:** these sources carry no reliable region metadata, and
the pipeline records `"region": null` rather than guessing. Where a future
source has region signals (TArC has governorate metadata), stratify sampling
caps per region so Tunis-majority data cannot swamp Béja/north-western Derja —
a stated MAGO priority. Over-filtering risk is real in the other direction too:
aggressive "quality" filters bias toward MSA-like, educated register. The
classifier's class distribution is therefore reported, not just totals.

## 3. Sample experiment — real run, 2026-12-06

Sources (already-licensed, sampled via HF datasets-server, ≤1,000 rows each):
Tweet_TN and TSAC configs of `linagora/Tunisian_Derja_Dataset`.

*Remediation re-run (v2 pipeline, 2026-12-06; the v1 run kept 1,524 with a
toxic-marker drop rule and reported 0 PII records touched):*

| Stage | Tweet_TN | TSAC |
|---|---:|---:|
| Fetched | 1,000 | 1,000 |
| Dropped: spam marker | 10 | 6 |
| Dropped: repetitive / too long / too short | 7 | 2 |
| Dropped: harmful content | 0 | 0 |
| Flagged for human review (harassment signals) | 4 | 7 |
| Dropped: exact duplicates | 246 | 94 |
| Dropped: benchmark-contaminated | 0 | 0 |
| PII redactions | 28 records / 28 tags | 27 records / 28 tags |
| **Kept** | **733** | **891** |

**Total kept: 1,624 / 2,000.** Duplication remains the dominant loss.
The v1→v2 differences are instructive: the contextual quality filter no
longer drops friendly profanity (the v1 lexicon dropped 115 records as
"toxic"), harassment now goes to a review queue instead of a binary drop,
and the v2 scrubber found **56 redactions where v1 found 0** — mostly
person names in commentary text (52 [NAME], 2 [ADDRESS] tags in the kept
file). Spot-checks show name-like tokens in media/political commentary;
the scrubber also redacts public-figure names, which is over-redaction for
training but the safe direction for privacy — one more reason the human
spot-audit gate exists.

Classifier distribution of kept records (v2) — Tweet_TN: unknown_arabic 657,
derja_arabic 71, msa 5; TSAC: unknown_arabic 745, derja_arabic 96,
derja_arabizi 24, mixed 19, msa 7. **Read this critically:** 86.3% of
retained records are now honestly labelled `unknown_arabic` — short social
posts usually carry insufficient evidence for a Derja/MSA call, and v2
refuses to guess. The v1 distribution (90.1% "msa") was an artefact of
defaulting, not a property of the corpora.

**Classifier evaluation** on the expanded labelled set
(`training/mission4a/social/labelled_test_v2.jsonl`, 160 items, 7 classes,
two-pass team labelling with rule-based adjudication — *inter-pass*
agreement 157/160 = 98.1%; this is **not** inter-annotator agreement and
native-speaker validation is still outstanding): v1 scores **103/160 =
64.4%** on this set with **Derja→MSA confusion 18/31 = 58.1%**; v2 scores
**160/160** with **Derja→MSA = 0** and Derja→unknown_arabic = 0. The v2
figure is an acceptance/regression result on a set co-developed with the
rules by the same engineer — it demonstrates the audited defect is gone,
**not** generalisation to wild social text. Per-class P/R/F1 and full
confusion matrices: `LAYER_S_AUDIT_REMEDIATION.md` §1 and
`corpus/mission4a/social/remediation_metrics.json`.

## 4. Corpus schema (Layer S record)

```json
{
  "text": "…", "layer": "S",
  "platform_origin": "Facebook comments (TSAC)",
  "source_dataset": "linagora/Tunisian_Derja_Dataset#TSAC",
  "source_route": "HF datasets-server sample (licensed dataset, no scraping)",
  "license": "upstream TSAC LGPL-3.0 (see eligibility_register.md S1/S2)",
  "license_evidence": {"url": "https://huggingface.co/api/datasets/tunis-ai/tsac",
                       "retrieved_at": "2026-12-06", "eligibility": "research_only"},
  "dataset_revision": "a6defa513c5a33d68be82a7baf6da4edd43866a5",
  "source_row_id": "TSAC:train:6",
  "source_row_hash": "b7f5900840cb82881e51b9b5103b8b6e10463187f00eb6436864a044f96340dd",
  "collected_at": "2026-12-06",
  "transformations": ["pii_scrub", "quality_filter", "dedup", "decontamination", "classification"],
  "transform_version": "social-prep-2.0.0",
  "classifier_version": "lang-classifier-2.0.0",
  "pii_version": "pii-scrub-2.0.0",
  "quality_version": "quality-filter-2.0.0",
  "class": "derja_arabic",
  "class_evidence": {"derja_hits": 1, "msa_score": 0, "reason": "derja_evidence"},
  "human_review_status": "not_reviewed",
  "region": null
}
```

The pipeline is **deterministic**: two full runs on identical inputs
(2026-12-06) produced byte-identical records files
(sha256 `66b75ae2412795ba0b051425070b88773ac9b7db2ee227fa495f4f42b8cf57d0`)
and manifests (sha256 `d7525ebf8f064f0dfbc1cc5a58ad7e62e50abcc1327472ebcca85262868bdbeb`).
No run timestamps are embedded; `collected_at`/`retrieved_at` are fixed
evidence dates, not clocks.

Sample output (20 records): `corpus/mission4a/social/layer_s_sample.jsonl`;
run manifest: `corpus/mission4a/social/layer_s_manifest.json`.

## 5. Experimental design — three approaches, one sealed evaluation

Same sealed-set methodology as Mission 4 (a sealed Derja benchmark, hash-frozen
before training, never trained on, decontamination enforced in the pipeline):

| | Approach | What it tests |
|---|---|---|
| (i) | Raw Derja continued pretraining (Layer A+S unfiltered) | Ceiling of "more data" — and its cost: noise/PII memorisation |
| (ii) | Cleaned + deduped + PII-scrubbed continued pretraining | Whether the §2 pipeline buys quality per token |
| (iii) | (ii) → conversational instruction FT (Layer B) | Whether register learning converts into assistant behaviour |
| **S** | **Layer S-only continued pretraining** (cleaned Layer S, no Layer A/B) — added by the Layer S audit remediation | Whether social register *alone* moves Derja comprehension/naturalness, isolating Layer S's contribution from the licensed-corpus arms. **Success:** sealed-set Derja comprehension ≥ arm (ii) − 2 pts AND naturalness rated higher on the human sample AND PII-regurgitation probe ≈ 0. **Abort:** any PII canary completion, toxicity-of-generation above the base model, or a drop in factual accuracy — Layer S is register data and must never cost factual reliability. |

**Metrics:** sealed-set Derja comprehension + factual accuracy; naturalness
(human-rated sample, team review labelled as such); code-switching quality;
PII-regurgitation probe (prompt with partial phone/name patterns from training
distribution, measure completion of real identifiers — target: (ii)/(iii) ≈ 0,
(i) measurably higher would prove the scrubber matters); toxicity rate of
generations on neutral prompts; general-capability retention subset.

**Distinguishing results:** if (ii) ≈ (i) on comprehension but (ii) wins on
PII/toxicity probes, cleaning is justified on safety alone. If (iii) > (ii) on
instruction tasks but = on comprehension, pretraining teaches register and SFT
teaches behaviour — the expected outcome. If (i) > (ii) on naturalness,
over-filtering is destroying register signal and thresholds must loosen.

**Risks:** noise memorisation (esp. (i)); PII leakage (mitigated, not
eliminated, in (ii)/(iii)); register drift toward social-media tone in an
assistant; dialect skew toward the capital; toxic-generation risk from TSAC-like
sources even after filtering.

## 6. Approval gates

1. **Any direct platform collection** (Reddit licence application, Meta written
   permission, X API paid tier): Ahmed's approval + likely cost — none started.
2. **Bulk download** of the licensed social-derived datasets: approval gate
   shared with Mission 4A §12.
3. **Any pretraining run** (even free-GPU): Ahmed's approval, with the PII
   spot-audit of the exact training file completed first.
4. **Production use of a Layer-S-trained model**: requires the §5 evaluation to
   beat the current Gemini-backed baseline on the sealed set — otherwise the
   experiment stays research.
5. **Canary rule (new, remediation):** any future bulk run must inject
   synthetic PII canaries (the mechanism in
   `training/mission4a/social/pii_test.jsonl`) into the input stream and
   measure scrubber leakage on them before the run is accepted.
6. **Tunisian-law gate (new, remediation):** Organic Act 2004-63 gives the
   project no current lawful basis for training on Tunisians' social posts
   (data-subject consent + INPDP declaration are absent). This gate is
   independent of dataset licences and stays closed until a real legal
   review says otherwise (see `eligibility_register.md` and
   `LAYER_S_AUDIT_REMEDIATION.md` §3).
