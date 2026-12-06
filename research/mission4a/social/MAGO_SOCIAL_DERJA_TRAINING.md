# MAGO Social Derja Learning — Layer S Research (Mission 4A workstream)

**Date:** 2026-12-06 · **Branch:** mission4a · **Status:** research & preparation only.
**No platform was scraped. No collection was performed.** The only social-derived
text processed in this workstream is small samples of *already-published licensed
datasets* (see §3). Actual pretraining is gated behind Ahmed's approval (§6).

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
2. **PII scrub** — regex for emails, Tunisian phone numbers (+216 / local
   8-digit), URLs, @handles; heuristic redaction after name-introduction
   patterns ("اسمي…", "je m'appelle…", "my name is…").
   **Honest limits:** regex cannot catch names in free text, addresses spelled
   in words, or indirect identifiers (workplace + town + age). Layer S output
   is *PII-reduced*, not *anonymised*; it must be stored and handled as
   personal-data-adjacent, and a human spot-audit is required before any
   training run.
3. **Quality filter** — length bounds, spam markers, repetition ratio, and a
   seed toxicity lexicon. **Limit:** the lexicon is a sample-code placeholder;
   real social Derja is heavily toxic in places (see §3: 4.5–7% of the sample
   tripped even this tiny lexicon) and a production run needs a trained
   toxicity classifier plus a policy decision on profanity (Derja profanity is
   also ordinary register — over-filtering destroys the signal).
4. **Language/script classification** — `classify()` extends the project's
   `apps/api/app/language.py` lexicon approach to six classes: `derja_arabic`,
   `derja_arabizi`, `msa`, `french`, `english`, `mixed` (script-share +
   marker lexicons).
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

| Stage | Tweet_TN | TSAC |
|---|---:|---:|
| Fetched | 1,000 | 1,000 |
| Dropped: toxic marker | 45 | 70 |
| Dropped: spam marker | 10 | 6 |
| Dropped: repetitive / too long / too short | 7 | 2 |
| Dropped: exact duplicates | 245 | 91 |
| Dropped: benchmark-contaminated | 0 | 0 |
| PII redactions | 0 records touched | 0 records touched |
| **Kept** | **693** | **831** |

**Total kept: 1,524 / 2,000.** Duplication is the dominant loss (24.5% of
tweets) — social corpora repeat themselves heavily; toxicity is second.

Classifier distribution of kept records — Tweet_TN: msa 649, derja_arabic 44;
TSAC: msa 724, derja_arabic 65, mixed 41, derja_arabizi 1. **Read this
critically:** short social posts often contain no lexicon marker word, and the
classifier then defaults Arabic-script text to `msa`. The true Derja share is
certainly higher than labelled. This is a measured weakness of lexicon
classification on short texts, not evidence the corpora are MSA.

**Classifier accuracy** on the hand-labelled test set
(`training/mission4a/social/labelled_test.jsonl`, 39 items authored for this
mission, 6 classes): **36/39 = 92.3%**. All 3 errors are on the `mixed` class
(predicted english / derja_arabizi / french) — code-switching boundaries are
the hard case, exactly as expected. n=39 is small; treat 92.3% as indicative,
not precise.

Zero PII hits in 2,000 records is plausible for these two pre-cleaned research
corpora (handles/URLs were stripped upstream) — it is **not** evidence the
scrubber is unnecessary for rawer sources.

## 4. Corpus schema (Layer S record)

```json
{
  "text": "…", "layer": "S",
  "platform_origin": "Facebook comments (TSAC)",
  "source_dataset": "linagora/Tunisian_Derja_Dataset#TSAC",
  "source_route": "HF datasets-server sample (licensed dataset, no scraping)",
  "license": "cc-by-sa-4.0 (aggregate card; …)",
  "collected_at": "2026-12-06",
  "transformations": ["pii_scrub", "quality_filter", "dedup", "decontamination", "classification"],
  "class": "derja_arabic",
  "region": null
}
```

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
