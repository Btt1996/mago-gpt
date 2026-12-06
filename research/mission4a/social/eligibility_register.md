# MAGO — Source Eligibility Register (Layer S + Layer A/B sources touched by Mission 4A)

**Established:** 2026-12-06, Layer S audit remediation · **Branch:** mission4a
**Statuses (exactly four):** `approved` · `research_only` · `unresolved` · `excluded`

> **HARD RULE.** A dataset NEVER inherits commercial eligibility from an
> aggregate dataset's card. Eligibility is determined **per source**, from
> that source's own rights chain (original publication, original repository,
> publisher terms). An aggregate licence (e.g. a CC-BY-SA card over 14
> sub-corpora) governs only what the aggregator itself created. Where a
> source's own declarations conflict, the **most restrictive** declaration
> governs until the rightsholders resolve it in writing.

## Layer S sources

| # | Source | Status | Rights chain (primary sources fetched 2026-12-06) |
|---|---|---|---|
| S1 | TSAC standalone — `tunis-ai/tsac`, `fbougares/tsac` (HF) | **research_only** | Original repo `github.com/fbougares/TSAC`: LICENSE file = **LGPL-3.0** (GitHub API `license.spdx_id = LGPL-3.0`). HF API `cardData.license = lgpl-3.0` for both mirrors (revisions: tunis-ai/tsac `b1c50f8c…`, fbougares/tsac `80e5de38…`). ANLP research-group page (sites.google.com/site/anlprg): "Licence: GNU Lesser General Public License v3.0". Paper (Medhaffar et al. 2017, ACL W17-1307): corpus "freely available for research purpose". **Contradiction:** the `tunis-ai/tsac` card *body* states "License: Apache License 2.0" — conflicts with its own metadata and with the original repo. Most-restrictive rule → LGPL-3.0 + research framing governs; the Apache line is treated as an unresolved error, so commercial training stays blocked until the authors confirm in writing. Confidence: high that LGPL-3.0 is operative. |
| S2 | TSAC as config of `linagora/Tunisian_Derja_Dataset` | **research_only** | Same corpus, same chain as S1. The aggregate's CC-BY-SA card does NOT relicense TSAC (hard rule). The linagora card itself links the TSAC config to `github.com/fbougares/TSAC`. |
| S3 | Tweet_TN as config of `linagora/Tunisian_Derja_Dataset` | **unresolved** | The linagora card documents **no upstream source or licence** for Tweet_TN (its source table links other configs to their origins; Tweet_TN has none). Content is X/Twitter posts; X's Developer Agreement prohibits training use of X content. No rights chain can be constructed from primary sources → excluded from commercial training; research sampling continues only under the standing audit posture, bulk acquisition blocked. |
| S4 | `Lime1/Tunisian_reddit` (HF) | **excluded** | Reddit Data API Terms §2.4 bar training use without rightsholder permission; the uploader's "MIT" tag cannot license Reddit users' content. |
| S5 | CTAB — Corpus of Tunisian Arabizi (Zenodo) | **approved** | CC-BY-4.0 as published on Zenodo by its authors (Gugliotta & Dinarelli) — a first-party licence from the corpus creators. Attribution required. Not yet acquired (no download performed in this remediation). |
| S6 | `arbml/Tunisian_Dialect_Corpus` (HF) | **unresolved** | No licence found in the Mission 4A audit. Absence of a licence = no rights granted. |
| S7 | `arbml/Arabizi_Transliteration` (HF) | **unresolved** | No licence found in the Mission 4A audit. |
| S8 | Ahmed's own YouTube channels (transcripts via official route) | **approved** | First-party content; Ahmed is the rightsholder. Collection has NOT been performed; any collection is a future, separately approved action. |
| S9 | TunSwitch (linagora configs / Zenodo upstream) | **research_only** | Upstream licence unstated in the Mission 4A audit; aggregate card cannot supply it (hard rule). |

**Layer S commercial-training set: S5 and S8 only** (both small, neither yet
acquired). Every social-media-derived corpus actually sampled in this
project (S2, S3) is research_only / unresolved. This is the honest state:
**no Layer S source is currently approved for commercial training at any
useful scale.**

## Layer A/B sources (same register format, from `training/mission4a/prep.py`)

| # | Source | Status | Basis |
|---|---|---|---|
| A1 | `linagora/Tunisian_Derja_Dataset#Derja_tunsi` | **approved** | Aggregator's own subcorpus under its CC-BY-SA-4.0 card; ShareAlike conditions apply to derivatives. |
| A2 | `linagora/fineweb2_Tunisian_Arabic` | **approved** | ODC-By-1.0 (FineWeb2 licence), first-party card. Web-content caveat noted in 4A report. |
| A3 | `hamzabouajila/tunisian-derja-unified-raw-corpus` | **research_only** | Aggregates licence-unknown ingredients; its CC-BY-SA card cannot cure them (hard rule). |
| A4 | `linagora/Tunisian_Derja_Dataset#TunSwitch*` | **research_only** | See S9. |
| A5 | MADAR (all mirrors, incl. linagora config) | **excluded** (training) | Publisher terms: research/evaluation only, no modification, no redistribution. Evaluation reference only. |
| B1 | `abdouuu/tunisian_chatbot_data` | **approved** | Apache-2.0, first-party card. |
| B2 | Syrinesmati question–response dataset | **approved** | CC-BY-4.0, first-party card. |
| B3 | `tunis-ai/tunisian-msa-parallel` | **approved** | CC-BY-4.0, first-party card. |
| B4 | `wghezaiel/SFT_derja_dataset` | **excluded** | No licence; MADAR-derived (inherits A5's prohibition). |
| B5 | `KKKarim711/tunisian-english-parallel` | **approved** | Apache-2.0, first-party card. Quality-flagged in 4A (garbled pairs) — a quality issue, not a rights issue. |

## Tunisian law note (summary — full analysis in LAYER_S_AUDIT_REMEDIATION.md §3)

Organic Act No. 2004-63 of 27 July 2004 on the protection of personal data
applies to this processing independently of dataset licences: social posts
are personal data of identifiable Tunisians, processing requires a lawful
basis (in principle the data subject's express consent, Art. 27) and a prior
declaration to the INPDP (Art. 7), with prior authorisation for sensitive
categories and transfers abroad. The project currently has **no such lawful
basis and no INPDP declaration** for Layer S. This independently reinforces
the block on bulk acquisition and training, even for sources whose copyright
licence would permit use. *Non-lawyer research summary, not legal advice.*
