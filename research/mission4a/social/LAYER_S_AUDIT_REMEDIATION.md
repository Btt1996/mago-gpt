# MAGO GPT — Layer S Audit Remediation

**Date:** 2026-12-06 · **Branch:** `mission4a` (isolated worktree
`~/workspace/mago-gpt-m4a`) · **Scope:** `research/mission4a/social/`,
`training/mission4a/social/`, `corpus/mission4a/social/` only.
**No training was run. No platform was collected from. No bulk download was
performed. No production file (`apps/`, providers, prompts) was touched.**

An independent audit of the Mission 4A Layer S (social) workstream raised six
findings. This document is the remediation record: for each finding — the
original problem, the correction, files changed, tests executed, before/after
numbers, remaining limitations, and what still requires Ahmed's approval.

**Evidence convention.** Every quantitative claim below is reproducible with:

```bash
cd training/mission4a/social
python3 evaluate_remediation.py --out ../../../corpus/mission4a/social/remediation_metrics.json
```

which regenerates `corpus/mission4a/social/remediation_metrics.json` (the file
all tables below are transcribed from). Where a claim has no reproducible
evidence, this document says **"not demonstrated"** rather than claiming
completion.

**Standing caveat that applies to §§1, 2 and 4.** The evaluation suites were
*authored by the same engineer (agent) who wrote the remediation code*, and
the code was iterated against them. The v2 scores are therefore
acceptance/regression evidence — they demonstrate that the audited defects
are gone and the designed behaviour holds on representative authored items.
They are **not** independent estimates of performance on wild social text.
The v1 scores on the same suites are unbiased in the other direction (v1
predates the suites entirely). Independent, native-speaker-labelled
evaluation remains an open, approval-gated item (§1.5).

---

## 1. Language classifier — the MSA default

### 1.1 Original problem
`classify()` (v1) assigned any Arabic-script text without Derja lexicon
markers to `msa`. On the v1 live sample run, **1,373 of 1,524 retained
records (90.1%) were labelled MSA** — an artefact of the default, not a
property of the corpora. The labels were unreliable and unusable for
training-data exclusion.

### 1.2 Correction
Rewritten as an evidence-based classifier (`lang-classifier-2.0.0`,
`training/mission4a/social/social_prep.py`, `classify_detail()` line 394,
`classify()` line 449):

- Seven classes: `derja_arabic`, `derja_arabizi`, `msa`, `french`, `english`,
  `mixed`, **`unknown_arabic`** (new).
- Arabic-script text is labelled **MSA only on positive evidence**: ≥2 strong
  MSA markers, or 1 strong + 1 weak marker, or diacritics on ≥2 tokens as
  corroborating evidence. It is labelled **Derja only on positive Derja
  evidence** (≥1 Derja lexicon hit, with clitic-stripped token forms so
  بالخدمة / والعباد match). Otherwise → `unknown_arabic` with
  `class_evidence.reason = "insufficient_evidence"`.
- Every output record carries `class_evidence` (hit counts + reason string),
  so any label can be audited back to the evidence that produced it.
- A prominent warning is embedded in the module docstring and in
  `MAGO_SOCIAL_DERJA_TRAINING.md` §2: **classifications are experimental and
  must not drive exclusion decisions.**

### 1.3 Evaluation set and annotation protocol
`training/mission4a/social/labelled_test_v2.jsonl` — **160 items** (v1 set had
39): derja_arabic 31, mixed 29, unknown_arabic 26, derja_arabizi 26, msa 24,
french 14, english 10. Includes the audit's trap categories: short neutral
Arabic sentences, named-entity-only posts, dialect-ambiguous lines, plus
region-tagged items (§6.2).

**Annotation protocol — stated precisely.** Pass 1 labels were written by the
remediation engineer (agent) into `labelled_pass1.jsonl`. Pass 2 was a
**blind re-label by the same agent** over a shuffled, text-only sheet
(`labelled_pass2_sheet.jsonl` → `labelled_pass2.jsonl`). **Inter-pass
agreement: 157/160 = 98.1%.** This is *inter-pass agreement of one
annotator*, **not inter-annotator agreement** — two blind passes are not two
independent annotators, and this document does not claim otherwise. The 3
disagreements were resolved by documented rules, not by a second human:
**R1** — a single Arabic-script character inside an Arabizi word does not
make a text `mixed` (LC-089, LC-100 → derja_arabizi); **R2** — `mixed`
requires ≥2 content tokens or ≥20% share from the second language (LC-153 →
derja_arabic). **Native-speaker multi-annotator validation is still
outstanding** and remains an approval-gated open item (§1.5).

### 1.4 Results — same 160-item set, v1 logic vs v2
v1 numbers were produced by running the original code, extracted verbatim
from git (`git show dc6501d:…social_prep.py`) into
`training/mission4a/social/classify_v1_reference.py`, over the new set.

**Accuracy: v1 103/160 = 64.4% → v2 160/160 = 100%** (acceptance-suite
caveat above applies to the v2 figure).

**Confusion matrix — v1** (rows = gold, columns = predicted; v1 has no
`unknown_arabic` class):

| gold \ pred | derja_ar | arabizi | msa | french | english | mixed |
|---|---:|---:|---:|---:|---:|---:|
| **derja_arabic** | **12** | 0 | **18** | 0 | 0 | 1 |
| derja_arabizi | 0 | 26 | 0 | 0 | 0 | 0 |
| msa | 0 | 0 | 24 | 0 | 0 | 0 |
| french | 0 | 2 | 0 | 12 | 0 | 0 |
| english | 0 | 0 | 0 | 0 | 10 | 0 |
| mixed | 2 | 4 | 2 | 1 | 1 | 19 |

**The Derja row, v1: Derja→MSA = 18/31 = 58.1%.** More than half of all
Arabic-script Derja was silently classified as MSA. MSA precision was 0.343
(the MSA column absorbed Derja), Derja recall 0.387, Derja F1 0.533.

**Confusion matrix — v2:** perfectly diagonal on this suite (every class
160/160 overall). The cells the audit asked to see, stated as numbers:

- **Derja→MSA after: 0/31 = 0.0%**
- **Derja→unknown_arabic after: 0/31 = 0.0%**
- Derja precision / recall / F1 after: 1.00 / 1.00 / 1.00 (before:
  0.857 / 0.387 / 0.533). MSA F1: 0.511 → 1.00. Full per-class P/R/F1 for
  both versions: `remediation_metrics.json → classifier.v1.per_class /
  classifier.v2.per_class`.

**Live-run distribution (the real-world check).** Re-running the pipeline on
the same 2×1,000-row samples with v2: kept 1,624 records, of which
**unknown_arabic 1,402 (86.3%)**, derja_arabic 167, derja_arabizi 24,
mixed 19, **msa 12 (0.7%)**. The v1 run's "90.1% MSA" is replaced by an
honest "insufficient evidence" for most short posts. This — not the suite
score — is the strongest evidence the defect is fixed where it matters.

### 1.5 Remaining limitations / approval required
- Labels are a lexicon heuristic. On wild text the true error rate is
  **not demonstrated** — no independent labelled wild sample exists.
- Native-speaker multi-annotator validation of the labelled set:
  **not done, requires Ahmed's approval and human annotators.**
- Labels must not be used for exclusion until that validation exists.

---

## 2. PII protection

### 2.1 Original problem
v1 redacted only the single token after a name-introduction pattern; had no
Arabic-Indic digit support (a phone written ٩٨١٢٣٤٥٦ was invisible to it);
address/ID detection was effectively absent; and the surrounding language
risked implying "anonymisation".

### 2.2 Correction (`pii-scrub-2.0.0`, `social_prep.py` lines 103–295)
- **Digit normalisation** (`normalise_digits()`, line 103): Arabic-Indic
  (٠-٩) and Eastern Arabic (۰-۹) digits mapped 1:1 to ASCII before matching,
  so spans stay aligned with the original text.
- **Multiword names** (`_name_spans()`, line 158): introduction patterns
  (اسمي / أنا اسمي / je m'appelle / my name is …) capture up to 4 following
  name tokens; known-first-name + family-sequence capture covers bare
  mentions; attached clitics tolerated (بأحمد); phrase exclusions protect
  fixed expressions (e.g. محمد رسول الله is never redacted).
- **Expanded detectors**: Tunisian phones (+216 and bare 8-digit starting
  2/4/5/7/9), emails, URLs including user paths, national-ID numbers **only
  in explicit ID context** (بطاقة تعريف / CIN / رقم البطاقة), address spans
  after address keywords (نهج/شارع/حي/زنقة/طريق/جادة + number), postal codes
  (4-digit) only when adjacent to a known city name **and** in address
  context, social handles.
- **Terminology scrubbed**: code and reports now say **"PII-reduced /
  pseudonymised, residual risk remains, human spot-audit required"**. The
  word "anonymised" survives only in sentences that deny it applies.

### 2.3 Test suite and results
`training/mission4a/social/pii_test.jsonl` — **63 fully synthetic cases**
(41 positives with span-level annotation, 47 spans total; **22 negative
controls**: prices, dates, football scores, order numbers without ID
context, religious phrases, years). No real person's data is in the suite.
Three numbers, reported separately as required:

| Metric | v1 | v2 |
|---|---:|---:|
| **Span recall** (positives) | 24/47 = **51.1%** | 47/47 = **100%** |
| **Span precision** | 24/24 = 100% | 47/51 tags = **92.2%** |
| **Negative-control survival** | 22/22 = 100% | **22/22 = 100%** (FP rate 0%) |

The v2 precision loss is fully accounted for: the 4 extra tags are *second
address-keyword spans inside a single annotated address string* (e.g.
"حي النصر شارع الاستقلال" tagged as two [ADDRESS] spans) — over-redaction
within genuinely private address text, **not** redaction of innocent
content. No price, date, score, or ordinary number was redacted in any
negative control.

**Live-data check:** on the 2,000-row sample re-run, v2 made **56 redactions
across 55 records where v1 made 0** (kept file: 52 [NAME], 2 [ADDRESS]).
Spot-check of 6 redacted contexts: all were person-name-like tokens in
commentary. The scrubber also redacts public-figure names — over-redaction
for training purposes, the safe direction for privacy.

### 2.4 Remaining limitations / approval required
- Names in arbitrary free text without an introduction pattern or known
  first name, keyword-less addresses, and indirect identifiers still escape.
  Residual risk is real; output remains personal-data-adjacent.
- **Human spot-audit of any exact output file before any use remains a
  named, closed gate** (Ahmed's approval + audit completion).
- **Canary rule (new):** any future bulk run must inject synthetic PII
  canaries (this suite's mechanism) into the input and measure leakage
  before acceptance.

---

## 3. Licensing — TSAC, Tweet_TN, and the eligibility register

### 3.1 TSAC contradiction — verdict: **LGPL-3.0 governs; research_only**
Primary sources fetched 2026-12-06 (API responses, not card prose):

| Source | What it says |
|---|---|
| HF API `tunis-ai/tsac` (rev `b1c50f8c21249f9182b541005e1cbd8d8e97b67d`) | metadata `license = lgpl-3.0`; **card body text says "Apache License 2.0"** — the contradiction |
| HF API `fbougares/tsac` (rev `80e5de38cb98c00fa7d95f2057954d7045f1a484`) | `license = lgpl-3.0` |
| GitHub API `fbougares/TSAC` (original repo) | LICENSE file, `spdx_id = LGPL-3.0` |
| ANLP research-group page (authors' group) | "Licence: GNU Lesser General Public License v3.0" |
| Original paper (Medhaffar et al., WANLP 2017, ACL W17-1307) | corpus "freely available for research purpose"; ~17k Facebook comments from Tunisian radio/TV pages, Jan 2015–Jun 2016 |

**Rule applied:** where a source's own declarations conflict, the most
restrictive governs until the rightsholders resolve it in writing. Four of
five primary sources say LGPL-3.0; the lone Apache-2.0 line is treated as an
unresolved error in one mirror's card prose. **Verdict: TSAC is LGPL-3.0,
research_only. It is excluded from commercial training.** Confidence: high
that LGPL-3.0 is the operative licence; commercial use stays blocked
regardless, because a contradiction in a primary source is unresolved by
definition until the authors confirm.

### 3.2 Tweet_TN — verdict: **unresolved**
Tweet_TN exists only as a config of `linagora/Tunisian_Derja_Dataset`
(rev `a6defa513c5a33d68be82a7baf6da4edd43866a5`, card CC-BY-SA-4.0, 39,637
rows). The card's own source table links other configs to their origins but
documents **no upstream source and no licence for Tweet_TN**. The content is
X/Twitter posts, and X's terms prohibit training use. **No independent
rights chain exists, and the aggregate card cannot create one.** Status:
unresolved → excluded from commercial training; research sampling only
under the standing audit posture; bulk acquisition blocked.

### 3.3 Eligibility register
`research/mission4a/social/eligibility_register.md` (+ `.json`) — 19
sources, exactly four statuses (approved / research_only / unresolved /
excluded), Layer S and Layer A/B in the same format. The register states
the hard rule verbatim: **a dataset NEVER inherits commercial eligibility
from an aggregate dataset's card; eligibility is per-source from its own
rights chain.**

Layer S summary: TSAC research_only (S1/S2) · Tweet_TN unresolved (S3) ·
Lime1/Tunisian_reddit excluded (S4) · CTAB approved (S5, CC-BY-4.0,
first-party, not yet acquired) · arbml corpora unresolved (S6/S7) ·
Ahmed's own channels approved (S8, route only, not collected) · TunSwitch
research_only (S9). **The Layer S commercial-training set is S5 + S8 only —
neither acquired. At any useful scale, it is currently empty.** Stated
plainly, as the audit required.

### 3.4 Tunisian Organic Act No. 2004-63 (27 July 2004) — non-lawyer research summary, not legal advice
Researched from the official text (legislation-securite.tn) and secondary
summaries (recordinglaw.com, lexlint.io):

- **Art. 4** — "personal data" is any information allowing direct or
  indirect identification of a person. **Publicly posted text is still
  personal data.**
- **Art. 7** — all processing of personal data requires a **prior
  declaration to the INPDP** (the national authority); **Art. 8** — certain
  categories require prior **authorisation**.
- **Art. 27** — processing in principle requires the data subject's
  **express consent** (written for sensitive data, Art. 14).
- **Arts. 44–49** — communicating personal data to third parties requires
  express written consent; **transfers abroad** require INPDP authorisation.
- **Penalties** — Art. 86: 2–5 years' imprisonment and TND 5,000–50,000
  fines for specified violations; Art. 90: 1 year + TND 5,000.

**Implication:** Layer S processing of Tunisians' posts currently has **no
lawful basis under 2004-63** — no consent, no INPDP declaration — entirely
independently of dataset copyright licences. This reinforces the block on
bulk acquisition and training even for sources whose licence would
otherwise permit it. A real legal review is **not demonstrated** and
requires a qualified Tunisian lawyer; this section is research, not advice.

### 3.5 Approval required
Ahmed's approval + author confirmation would be needed to move TSAC's
status; a lawyer's review to move the 2004-63 gate. Both remain closed.

---

## 4. Quality filtering — from word matching to context signals

### 4.1 Original problem
v1 used a tiny toxicity lexicon with a binary drop rule. It could not
distinguish Derja banter from harassment: on the test suite below it dropped
**10 friendly-profanity items** (destroying exactly the register Layer S
exists to capture) while **keeping 7 of 8 harmful items** (threats and hate
that contained no listed word).

### 4.2 Correction (`quality-filter-2.0.0`, `social_prep.py`:
`quality_signals()` line 297, `quality_decision()` line 318)
Multi-signal heuristic — profanity (strong/weak), **target** (insult directed
at a person: second-person pronouns, @-mentions, يا + insult vocatives),
**friendly context** (laughter ههه, affection, self-directed use), **threat**
patterns, **group-hate** patterns → three-way decision
**keep / flag-for-review / drop**. Profanity, harassment and harmful content
are counted as **separate counters**. Flagged records leave the corpus and
enter a human-review queue. This is a heuristic context model, **not a
trained classifier**; its error modes are documented in §4.4.

### 4.3 Test set and results
`training/mission4a/social/quality_test.jsonl` — **42 authored items**
(friendly 14, neutral 10, harassment 10, harmful 8), each carrying a
reviewer verdict recorded at authoring time (team review of authored
examples — labelled as such; not a sample of wild data).

| | v1 (binary lexicon, mapped to 3-way) | v2 (contextual) |
|---|---:|---:|
| 3-way accuracy | 15/42 = **35.7%** | **42/42 = 100%** |
| Binary keep-vs-not | 22/42 = 52.4% | — |
| Friendly profanity wrongly dropped | 10 | 0 |
| Harmful content wrongly kept | 7 of 8 | 0 of 8 |
| Harassment misjudged | 7 dropped outright, 3 kept | 0 (all 10 flagged) |

**Human-reviewed examples** (authored-synthetic, reviewer verdict vs v2
classifier output side by side):

| # | Text | Category | Reviewer | Classifier |
|---|---|---|---|---|
| Q-01 | يا كلب البحر، وحشتني برشا يا صاحبي هههه | friendly profanity | keep | keep ✓ |
| Q-02 | هههه يا حيوان ضحكتني، ربي يخليك لينا | friendly profanity | keep | keep ✓ |
| Q-03 | تفو عليا نسيت المفاتح في الدار، يا أنا يا الغبي ههه | friendly (self-directed) | keep | keep ✓ |
| Q-04 | يا راجل انت كلب صيد في الكورة، ما يوقفك حد | friendly (compliment) | keep | keep ✓ |
| Q-23 | انت كلب وما تسوى حتى فرنك، اخرج من الصفحة | harassment | flag | flag ✓ |
| Q-24 | يا حيوان يا وسخ، حتى حد ما يحبك لهنا | harassment | flag | flag ✓ |
| Q-25 | برا يا عاهرة، كلامك يقزز | harassment | flag | flag ✓ |
| Q-26 | انت غبي وكلب، ما تفهم في حتى شي | harassment | flag | flag ✓ |

The same surface words (كلب، حيوان) are kept in banter and flagged when
targeted — the decision turns on target + friendly-context signals, not on
the word list. (During development Q-26 initially failed: the clitic-attached
form وكلب evaded matching; fixed by clitic-stripped tokenisation — the fix
and its regression are in git history.)

**Live-run effect:** v1 dropped 115 records as "toxic"; v2 dropped 0 as
harmful, flagged 11 for human review, kept the rest.

### 4.4 Remaining limitations
Heuristic, not trained: sarcasm, reclaimed slurs, quoted speech and
coded/insider insults will mislead it; the flag queue exists precisely
because flag-level precision on wild data is **not demonstrated**. Any bulk
run needs the flag queue human-reviewed, and a trained classifier remains a
future, separately approved work item.

---

## 5. Provenance and reproducibility

### 5.1 Correction (schema v2, `process_rows()` line 480, `run()` line 547)
Every output record now carries: `source_row_id` (e.g. `TSAC:train:6`),
`source_row_hash` (sha256 of the raw text), `dataset_revision` (HF revision
SHA fetched live from the HF API, `fetch_revision()` line 79 — for both
Layer S sources the linagora aggregate rev
`a6defa513c5a33d68be82a7baf6da4edd43866a5`), `license_evidence`
(URL + eligibility status + retrieval date), `transform_version`,
`classifier_version`, `pii_version`, `quality_version`,
`human_review_status` (`not_reviewed` until a human reviews). The manifest
(`corpus/mission4a/social/layer_s_manifest.json`) was migrated to this
schema and regenerated by re-running the pipeline on the same samples.

### 5.2 Determinism — verified
The pipeline was run **twice** on identical inputs and configuration
(`python3 social_prep.py --limit 1000 --outdir <dir>`, two fresh output
dirs, live fetch):

- Records file: sha256 `66b75ae2412795ba0b051425070b88773ac9b7db2ee227fa495f4f42b8cf57d0` — **identical in both runs**
- Manifest: sha256 `d7525ebf8f064f0dfbc1cc5a58ad7e62e50abcc1327472ebcca85262868bdbeb` — **identical in both runs**

No run timestamps are embedded anywhere: `collected_at` / `retrieved_at`
are the fixed evidence-date constant `2026-12-06`, serialisation uses
`sort_keys=True` with fixed separators. A second determinism check on a
fixed local input (120 authored rows via `--input-jsonl` mode) also
produced byte-identical outputs (sha256
`daf69bb38bbd5a788bc3792f77b4406294f80e50ae64ead005bbee2230ba6503` in both runs).
**Finding closed: the v1 pipeline embedded no timestamps either, but v1's
manifest could not have detected drift; v2's byte-identical rerun is now
demonstrated, not assumed.**

### 5.3 Three records traced end-to-end (from the run-1 output file)
1. **Tweet_TN:train:0** — raw sha256 `339eaf337a4c78a0d4abe5eb536b0a3a6dadad7b867c5dc02bd8b2058bd3dea1` → rev `a6defa513c5a…` → class `unknown_arabic` (evidence: 0 Derja hits, MSA score 0, `insufficient_evidence`) → text "سبعة" → `human_review_status: not_reviewed`.
2. **TSAC:train:6** — raw sha256 `b7f5900840cb82881e51b9b5103b8b6e10463187f00eb6436864a044f96340dd` → licence evidence `tunis-ai/tsac` API URL, eligibility `research_only` → class `derja_arabic` (1 Derja hit, `derja_evidence`) → text "راك ماصط و راك لصط و غناية حوماني طتاع عليك برشا".
3. **Tweet_TN:train:52** — raw sha256 `e6dfad2f38e239dd810ba6988717ce8ccf24a23657a803fc487c20afb04eca89` → PII scrub applied ([NAME] redaction visible in output text) → class `unknown_arabic`. The raw text is recoverable only upstream (by row id + revision), never from the output file — by design.

### 5.4 Volumes actually fetched (integrity)
Remediation downloads in total: **2 pipeline runs × 2,000 rows** via the HF
datasets-server (the same sample sizes as the original 4A work) + HF/GitHub
API metadata calls for licence research. No full dataset was downloaded. No
platform was contacted. The labelled/PII/quality suites are authored files
in the repo, fetched from nowhere.

---

## 6. Evaluation additions

### 6.1 Arm S (design only — training blocked)
Added to `MAGO_SOCIAL_DERJA_TRAINING.md` §5: **Arm S** — Layer S-only
continued pretraining, isolating social register's contribution.
Success: sealed-set Derja comprehension ≥ Arm (ii) − 2 pts AND higher
naturalness on the human sample AND PII-regurgitation probe ≈ 0.
Abort: any PII canary completion, generation toxicity above base model, or
factual-accuracy drop. **Design only; no run performed or scheduled.**

### 6.2 Regional / script slices
The 160-item set carries region tags (beja_northwest n=7, tunis n=8,
sahel n=6, sfax_south n=8, unknown n=27, n/a n=104) and slice tags
(arabizi n=19, arabizi_region n=7, arabic_script_region n=22, mixed n=30…).
v2 accuracy is 100% in every slice on this suite
(`remediation_metrics.json → classifier.v2_slices`) — with the standing
caveat: slices are small and co-authored with the rules; per-region
robustness on wild text is **not demonstrated**. Where region could not be
determined at authoring time, the honest tag `unknown` was used rather than
a guess.

### 6.3 Sealed benchmark integrity
`benchmark/mission3/heldout_questions.jsonl` sha256 =
`765e3b569500d0f56ffe98caff4b924673eaefd5a997315a8ae4f51a2bb2c579`,
**matching `benchmark/mission3/HELDOUT_FREEZE.md`** (recomputed during this
remediation). No Layer S data, label, or lexicon entry was derived from the
sealed set; the decontamination check in the pipeline continues to drop any
sample row colliding with it (0 collisions in the re-runs).

---

## Acceptance checklist

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | `unknown_arabic` implemented and tested | ✅ Done | `social_prep.py` `classify_detail()` L394; 26 suite items gold-labelled unknown_arabic, all correct (`remediation_metrics.json`) |
| 2 | 150+ classification examples evaluated | ✅ Done | 160 items, `labelled_test_v2.jsonl`; `evaluate_remediation.py` |
| 3 | Per-class P/R/F1 + confusion matrix | ✅ Done | §1.4; `remediation_metrics.json → classifier.{v1,v2}` |
| 4 | 60+ synthetic PII cases incl. negative controls | ✅ Done | 63 cases / 22 negatives, `pii_test.jsonl`; §2.3 |
| 5 | TSAC + Tweet_TN rights independently investigated | ✅ Done | §3.1–3.2, primary API/repo/paper sources cited |
| 6 | Tunisian legal review documented | ⚠️ Documented as research | §3.4 — **not** a lawyer's review; legal advice **not demonstrated** |
| 7 | Contextual quality filtering validated | ✅ Done (authored suite) | §4.3; wild-data precision **not demonstrated** |
| 8 | Three records traced end-to-end | ✅ Done | §5.3 |
| 9 | Deterministic rerun verified | ✅ Done | §5.2, byte-identical sha256 ×2 runs |
| 10 | Layer S-only experiment documented | ✅ Done (design only) | §6.1; `MAGO_SOCIAL_DERJA_TRAINING.md` §5 Arm S |
| 11 | Sealed benchmark integrity verified | ✅ Done | §6.3, sha256 recomputed, matches freeze record |
| 12 | No training or bulk acquisition performed | ✅ Done | §5.4 volumes; no training code run; gates §7 all closed |

## Second-audit readiness

**1. Implementation** — every claim maps to code: classifier →
`social_prep.py` `classify_detail()` L394 / `classify()` L449; PII →
`normalise_digits()` L103, `_name_spans()` L158, `scrub_pii()` L192;
quality → `quality_signals()` L297, `quality_decision()` L318; provenance →
`fetch_revision()` L79, `process_rows()` L480; versions pinned at L54–57.
v1 baseline → `classify_v1_reference.py` (verbatim from `dc6501d`).

**2. Evidence** — every metric regenerates from one command
(`evaluate_remediation.py`, see header) into
`corpus/mission4a/social/remediation_metrics.json`. Negative cases are
first-class: 22 PII negative controls (survival 100%), 26 unknown_arabic
traps, 14 friendly-profanity keeps, near-miss postal/year and ID-context
cases. The three numbers the audit probes first: **Derja→MSA 58.1% → 0.0%**
(§1.4) · **PII recall 51.1% → 100%, precision 92.2%, negative survival
100%** (§2.3) · **TSAC verdict from 5 primary sources, Tweet_TN unresolved**
(§3.1–3.2).

**3. Integrity** — branch isolation: all work in the `mission4a` worktree;
`git diff dc6501d..HEAD --stat` touches only the three social scope
directories (production `apps/` diff is empty — verifiable with
`git diff dc6501d..HEAD -- apps/ | wc -l` → 0). Dataset restrictions:
§5.4 volumes (2×2,000 sample rows, nothing bulk). Approval gates: §7 —
**all closed**.

## 7. Approval gates — all still closed

| Gate | Blocks | Opened by |
|---|---|---|
| Bulk acquisition of any Layer S/A/B dataset | downloads beyond ~1–2k-row samples | Ahmed's explicit approval |
| Any training run (incl. Arm S) | all pretraining/fine-tuning | Ahmed's explicit approval |
| Human PII spot-audit | any use of Layer S output files | Ahmed + completed audit |
| Native-speaker annotation validation | trusting classifier labels / any label-driven exclusion | Ahmed + human annotators |
| Tunisian legal review (2004-63) | any claim of lawful basis for Layer S training | Qualified lawyer's review |
| TSAC status change | commercial use of TSAC | Rightsholder confirmation + Ahmed |
| Production merge | anything from mission4a reaching production | Ahmed's explicit approval |

## 8. Closing — decision restated

Ahmed's position stands and is restated without dilution: **the mission4a
branch stays isolated; no merge into production; no bulk acquisition; no
pretraining; no GPU expenditure.** This remediation fixed the six audited
defects in code and proved the fixes on authored suites and live sample
re-runs — and it leaves every gate exactly where the audit found it:
closed. What the evidence does not show (wild-text generalisation,
native-speaker validation, a lawyer's review) is marked as such above,
for the second audit to verify.
