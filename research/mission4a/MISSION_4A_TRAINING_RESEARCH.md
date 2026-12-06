# MAGO GPT — Mission 4A: Dataset Acquisition & Fine-Tuning Research

**Date:** 2026-12-06 · **Branch:** mission4a · **Type:** research & preparation only.
No production code was modified, no model was downloaded, no training was run,
and no dataset was bulk-downloaded. All sizes/counts below come from APIs or
pages actually fetched on 2026-12-06 (method per claim in
`dataset_inventory.json`). Companion deliverable:
`social/MAGO_SOCIAL_DERJA_TRAINING.md` (Layer S social workstream).

**Headline verdict:** a legitimate, zero-cost Tunisian training path exists —
~278k commercially-usable Layer A documents, ~33k commercially-usable Layer B
instruction pairs, and a QLoRA experiment that fits a free T4 — *provided*
three licence traps documented below are respected. The traps, not the compute,
are the real risk in this ecosystem.

---

## 1. Dataset inventory

Discovery: the jjlalli inventory (151 entries, CC BY 4.0, read 2026-12-06) +
systematic HF Hub API enumeration (queries: `tunisian`, `derja`, `tunisian
arabic`, `aeb`, `tunisian dialect`, `arabizi`, `tunis` → **199 unique
datasets**). 22 datasets were audited in depth (full table:
`dataset_inventory.json`). The load-bearing ones:

| Dataset | Records (verified) | Size (verified) | Script |
|---|---:|---:|---|
| linagora/Tunisian_Derja_Dataset (14 configs) | 2,226,151 | 331.6 MB | Arabic, some Arabizi |
| hamzabouajila/tunisian-derja-unified-raw-corpus | 860,184 | 372.9 MB | Arabic + CS |
| linagora/fineweb2_Tunisian_Arabic | 265,217 | 330.1 MB | Arabic (web) |
| Syrinesmati/tunisian-dialect-corpus | 1,180,174 | 207.8 MB | Arabic |
| AzizBelaweid/Tunisian_Language_Dataset | 269,773 | 618.4 MB | ar/fr/en mixed |
| Syrinesmati/tunisian-question-response-dataset | 31,669 | 8.0 MB | Derja conversational |
| abdouuu/tunisian_chatbot_data | 1,426 | 0.34 MB | Derja Q / MSA-leaning A |
| KKKarim711/tunisian-english-parallel-pairs | 237,138 | 49.5 MB | Derja↔EN |
| tunis-ai/tunisian-msa-parallel-corpus | 1,000 | 0.53 MB | Derja↔MSA |
| TArC (GitHub) | 4,797 sentences / 43,327 tokens | ~6.7 MB | Arabizi + CODA |
| MADAR Tunis subset (inside linagora) | 12,000 | (subset) | Arabic |
| linagora/TunisianMMLU | 21,735 | 4.8 MB | Arabic — **evaluation only** |
| HabibaAbderrahim/Tunisian-Proverbs | 999 | 7.8 GB (images; text small) | Arabic + EN |
| israa-elhouch/tunisian-official-curriculum | 3,334 | 1.8 MB | ar/fr/en/es |
| samfatnassi/Tunisian-Railway-Dialogues | 1,720 | 1.2 MB | dialogue |
| Speech: TuniSpeech-21h (32,457 rows, NC), tunis-ai/arabic_speech_corpus (1,913 rows / 1.35 GB, CC-BY-4.0), tunis-ai/TunSwitch (no licence) | — | — | ASR future work |

Record counts: datasets-server `/size`. Sizes: sum of sibling file sizes from
the datasets API (`?blobs=true`). Samples: ≤3 rows per dataset via `/rows`.

## 2. Verified licences — and the three traps

| Dataset | Stated licence (source) | Commercial reading |
|---|---|---|
| linagora/Tunisian_Derja_Dataset | CC-BY-SA-4.0 (cardData) | **Partial — see Trap 1** |
| hamza unified | CC-BY-SA-4.0 (card) | **No — see Trap 2** |
| fineweb2_Tunisian_Arabic | ODC-By-1.0 (cardData) | Yes, with FineWeb's standard caveat that underlying web content rights vary |
| Syrinesmati corpus | Apache-2.0 (cardData) | Claimed yes — **provenance risk, Trap 3** |
| AzizBelaweid | **Conflict:** tag CC-BY-4.0 vs card body CC BY-SA 4.0 | Assume BY-SA (most restrictive) |
| TArC | **None found** (GitHub API license = null) | Unverified — research only |
| MADAR (publisher site, read in full) | Custom: *internal research & evaluation only; no modification; no redistribution* | **NO** |
| tunisian-msa-parallel, syrinesmati QR, proverbs, curriculum, railway | CC-BY-4.0 | Yes |
| abdouuu chatbot, KKKarim711 pairs | Apache-2.0 | Yes (licence) |
| wghezaiel/SFT_derja_dataset | **None** | **No — see Trap 2b** |
| arbml corpora (Dialect_Corpus, Arabizi_Transliteration) | **None** | Unverified — research only |
| TunisianMMLU | CC-BY-NC-SA-4.0 | No (NC) — evaluation only regardless |
| TuniSpeech-21h | CC-BY-NC-SA-4.0 | No (NC) |
| Lime1/Tunisian_reddit | "MIT" (uploader tag) | **No in practice** — Reddit's terms bar training use; the uploader cannot license users' content (see social report §1) |

**Trap 1 — aggregate licences do not override upstream terms.** The linagora
collection is carded CC-BY-SA-4.0, but it *contains* MADAR (research-only,
no-modification) and QADI subsets. Training commercially on the whole
collection because "the card says CC-BY-SA" would violate MADAR's terms for
those 12,000 rows. MAGO's pipeline therefore whitelists configs individually.

**Trap 2 — aggregators of aggregators.** The hamza unified corpus declares its
sources in its own tags: it ingests linagora, AzizBelaweid, **arbml (no
licence)**, khaled123/tuniset, abdouuu, and more. Its CC-BY-SA card cannot
launder the licence-unknown ingredients. **Trap 2b:** `wghezaiel/SFT_derja_dataset`
(48,162 rows, no licence) is, by its own `dataset` field, built from MADAR —
an SFT set derived from a no-modification corpus. Excluded entirely.

**Trap 3 — repackaging presented as new volume.** The jjlalli inventory flags
`Syrinesmati/tunisian-dialect-corpus` (1.18M rows, Apache-2.0) as a repackaged
slice of the LINAGORA corpus per its own `source` column, with a wrong arXiv
citation. Counting it as independent data would double-count volume and import
licence confusion. (Its rows also could not be sampled: datasets-server scan
limit — recorded, not hidden.)

*Audit note for the parent:* Traps 1–2 are audit-relevant licence risks for
AUDIT_REPORT.md (Mission 4's file this round).

## 3. Downloadable data volumes

Verified totals (API sums, §1): the five big text corpora hold **~1.86 GB /
~4.8M rows on paper — but after overlap correction (§5) the honest unique
volume is roughly 40–55% of that.** Per-layer usable volume:

| Layer | Commercial path | Research-only additions |
|---|---|---|
| A — raw corpus | Derja_tunsi 13,037 + fineweb2 265,217 ≈ **278k docs** | TunSwitch configs 774,706; unified 860,184 (overlapping); TArC 4,797 (Arabizi gold) |
| B — instruction | chatbot 1,426 + QR 31,669 ≈ **33.1k pairs** (+237k EN-parallel pairs, quality-flagged) | SFT_derja **excluded** (Trap 2b); derja-eng-instruct 12,651 (no licence) |
| C — knowledge | MAGO KB 24 + parallel 1,000 + proverbs 999 + curriculum 3,334 + railway 1,720 ≈ **7.1k records** | TunisianMMLU is evaluation, never knowledge-training input |

## 4. Data quality assessment (from samples actually read)

- **linagora Derja_tunsi:** clean, short, synthetic-feeling single sentences
  ("شد إطفل من يدو وشق بيه إلكياس"). Good spelling model; low conversational realism.
- **hamza unified:** real register, but sample shows a *news/blog* item with
  French date strings — heterogeneous, needs source-level filtering.
- **fineweb2:** genuine web text; first sample's `language_score` is **0.47**
  and the text is religious-forum Arabic — aeb classification is noisy; bulk
  use requires `language_score ≥ 0.5` filtering (the field exists for this).
- **AzizBelaweid:** lives up to its warning — sampled rows include plain
  English prose. Language filtering is mandatory; the name overpromises.
- **abdouuu chatbot:** Derja questions, **MSA-leaning answers** — teaches QA
  shape, partially teaches the wrong register for replies.
- **Syrinesmati QR:** the best conversational sample read — natural Derja with
  French code-switching and a `cultural_knowledge` category. Small (31.7k) but
  high value per row.
- **KKKarim711 EN pairs:** licence-clean but sampled translations are literal
  to garbled ("What happened to it, is happening to your brides?") — usable
  only behind a quality filter (e.g. round-trip or length-ratio + spot review).
- **arbml tweets:** authentic Arabizi, includes offensive content (expected
  for raw social data; see Layer S report).
- **Social samples (Layer S run):** 24.5% exact duplicates in Tweet_TN;
  4.5–7% tripped a minimal toxicity lexicon.

## 5. Deduplication strategy

Order matters — dedup *across* sources before within, because the aggregators
ingest each other:

1. **Source precedence:** primary sources beat aggregators. linagora configs
   and original sets are kept; hamza-unified rows are admitted only if they
   survive cross-dedup against everything else (expected survival: low — it is
   a research-only fallback, not a volume strategy). Syrinesmati-corpus is
   excluded until its provenance is resolved (Trap 3).
2. **Exact dedup:** sha256 over normalised text (NFC, tatweel stripped,
   alef variants unified, whitespace collapsed) — implemented in `prep.py`.
3. **Near-dedup:** word-5-shingle Jaccard ≥ 0.85 within-run (implemented for
   samples); at bulk scale switch to MinHash-LSH (128 permutations, same
   threshold) — specified, not yet implemented, because sample scale doesn't
   need it.
4. **Decontamination (mandatory, implemented):** any training row sharing a
   word-8-gram with any MAGO benchmark or sealed held-out question is dropped
   and counted. This applies to *every* layer, including Layer C.

## 6. Proposed training datasets (the three layers)

Built by `training/mission4a/prep.py` (streamed sampling, `--limit`; schemas
in code; sample manifest `corpus/mission4a/data_layers_manifest.json`):

- **Layer A (raw corpus)** — `{text, source, dataset, config, script, license}`.
  Commercial path: Derja_tunsi + fineweb2 (score-filtered). Research path adds
  TunSwitch + unified leftovers. Purpose: continued pretraining for Derja
  comprehension/vocabulary/spelling, Arabizi, code-switching.
- **Layer B (instruction)** — `{instruction, response, source, dataset, script, license}`.
  Commercial path: Syrinesmati QR + abdouuu chatbot (33.1k) + MAGO-authored
  expansions. KKKarim711 pairs only behind quality filtering.
- **Layer C (knowledge)** — MAGO KB + CC-BY knowledge sets (proverbs,
  curriculum, parallel corpus), transformed to knowledge documents for RAG.
  **Layer S (social) is separate** (social report) and never merges into C.

**Sample-run proof (2026-12-06, `--limit 300`/source):** Layer A kept 419
(Derja_tunsi 119/300 — 181 dropped by the 15-char minimum: a *finding*, short
single sentences need a lower floor or document packing at bulk scale;
fineweb2 300/300), Layer B kept 600/600, Layer C kept 24/24. Research-only
Layer A run (`--limit 200`, +TunSwitch +unified) kept 676. Zero contamination
drops in samples (expected: benchmark questions are MAGO-authored, not scraped).

## 7. Recommended base model

**Primary: Qwen/Qwen3-4B-Instruct-2507 — Apache-2.0** (verified via HF API
cardData, 2026-12-06). Justification, none of it popularity:
- **Licence:** Apache-2.0, ungated — the only candidate class that is clean for
  both research *and* a future commercial MAGO. (Contrast: Qwen2.5-**3B** is
  "other" = Qwen Research Licence — a trap for the smaller size; Llama is
  gated under the Llama Community Licence with its acceptable-use policy;
  Gemma is gated under Google's custom terms; Aya Expanse is CC-BY-**NC**.)
- **Arabic evidence:** Qwen3's model line officially supports 119 languages
  including Arabic and names dialect coverage; Mission 3's research already
  found Qwen the strongest open Arabic line, and Qwen2.5-7B remains the
  fallback (Apache-2.0, verified).
- **Free-GPU fit:** 4B is the largest class that trains *comfortably* on one
  free T4 with headroom for seq 1024 (§9) — 7B/8B fit but squeeze activations.
- Mistral-7B-Instruct-v0.3 (Apache-2.0, verified) is the credible alternative
  if Qwen3 disappoints in the A/B experiment; its Arabic evidence is weaker.

## 8. QLoRA training architecture

`training/mission4a/train_qlora.py` + `qlora_config.yaml` (dry-run executed:
config valid, manifest read, **no model loaded**). Stack: HF Datasets →
Transformers Trainer via TRL `SFTTrainer` → PEFT LoRA over a bitsandbytes
NF4 4-bit base with double quantisation. First experiment: Layer B SFT only.
Hyperparameters (config): r=16, α=32 (scaling 2 — standard for SFT),
dropout 0.05, all-linear targets, lr 1e-4 cosine, 2 epochs, effective batch 32
(4×8), seq 1024 (Derja instructions are short; p99 fits), seed 42. Rationale:
conservative lr + 2 epochs is the anti-forgetting setting for a first run on
33k pairs; r=16 is enough capacity for register+instruction adaptation without
inviting memorisation of a small set.

## 9. Hardware requirements (VRAM arithmetic, shown)

4-bit NF4 weights ≈ params × 0.5 B + ~15% quantisation overhead ≈ **×0.58 B/param**.
LoRA r=16 all-linear ≈ 0.8% of params trainable → adapter fp32 copy + Adam
(2×fp32 states) + grads ≈ trainable × 14 B. Activations at seq 1024, batch 4,
gradient checkpointing ≈ 2–4 GB (class-dependent).

| Model | Weights (4-bit) | LoRA+optimiser | Activations | **Total est.** | Free T4 16 GB |
|---|---:|---:|---:|---:|---|
| 3B class | ~1.7 GB | ~0.35 GB | ~2 GB | **~4–5 GB** | ✅ ample |
| **4B (recommended)** | ~2.3 GB | ~0.45 GB | ~2.5 GB | **~5–7 GB** | ✅ comfortable |
| 7B class | ~4.1 GB | ~0.8 GB | ~3 GB | **~8–10 GB** | ✅ |
| 8B class | ~4.6 GB | ~0.9 GB | ~3.5 GB | **~9–12 GB** | ✅ tight-ok |
| 13B class | ~7.5 GB | ~1.5 GB | ~4 GB | **~13–16 GB** | ⚠️ marginal — not for experiment 1 |

Estimates, ±20%: real usage depends on kernel/padding; the dry-run + a
100-step smoke run (inside the future approved training gate) must confirm
before a full run.

## 10. Zero-cost training feasibility

- **Kaggle free (preferred):** Ahmed's account is verified; T4×2 or P100,
  ~30 GPU-h/week, long sessions. A Layer B SFT run (33k pairs ≈ 4M
  tokens/epoch at ~120 tok/example) at an assumed 2–4k tok/s QLoRA throughput
  on T4 ≈ **20–35 min/epoch** → experiment 1 (2 epochs) fits easily in one
  session.
- **Colab free:** T4 16 GB, but Ahmed's free GPU quota has been exhausted
  mid-task before (TelcoRetrieve, Dec 2026) — treat Colab as opportunistic,
  Kaggle as the plan.
- **Continued pretraining (Layer A)** is the expensive stage: a 50M-token
  subset at the same throughput ≈ **4–7 h** — feasible on Kaggle only with
  checkpoint-resume across sessions; a full 278k-doc pass is a multi-session
  programme, not one run. Start with a 10–20M-token pilot.
- **Fallback ladder:** Kaggle T4×2 → Kaggle P100 → Colab T4 → reduce to 3B/4B
  + shorter seq → HF Spaces ZeroGPU (5 min/day free — smoke tests only).
- Cost of everything above: **$0**, at the price of queueing and session limits.

## 11. Benchmark methodology (experiment design)

Four arms, **same sealed evaluation** (Mission 4's sealed-set methodology:
hash-frozen before training, never trained on, decontamination enforced):

| Arm | System |
|---|---|
| A | Base model (Qwen3-4B-Instruct) as-is |
| B | Base + MAGO RAG (Layer C) |
| C | Base + Derja fine-tune (Layer B; then A if exp. 2) |
| D | Base + fine-tune + RAG |

Metrics per capability: Derja comprehension, naturalness (human-rated sample,
team review labelled as such), translation (Derja↔MSA/FR/EN), grammar,
code-switching, factual accuracy, and **general-capability retention** (a small
general MSA/FR/EN subset — the forgetting tripwire). Success criteria fixed in
advance: C must beat A on Derja comprehension by ≥5 points to justify the
programme; D ≥ C on factual accuracy or RAG is re-scoped; any arm losing >3
points on retention is rejected regardless of Derja gains. Honest risks:
33k pairs is small — expect register gains, not knowledge gains; catastrophic
forgetting is the main failure mode (mitigated by lr/epochs above); small-data
overfit shows up as benchmark-parroted phrasing, which the sealed set (never
seen in training) is designed to expose.

## 12. Recommended implementation plan (phased, with gates)

1. **Phase 1 (no gate):** bulk-run `prep.py` design at full scale *locally on
   the VM* for the commercial-path sources (Derja_tunsi, fineweb2 filtered,
   QR, chatbot, KB sets) with MinHash near-dedup added. Storage ~1–2 GB.
   → **GATE 1: Ahmed approves the bulk download list** (it is the first
   multi-hundred-MB acquisition; licences per §2 attached).
2. **Phase 2:** build Layer B eval split + run experiment A/B baselines
   (inference only, free GPU) on the sealed methodology.
   → **GATE 2: Ahmed approves the first QLoRA training run** (Kaggle, config
   in §8, ~1 h).
3. **Phase 3:** train arm C, evaluate C/D vs A/B, publish results honestly
   (including if the fine-tune loses).
4. **Phase 4 (later):** Layer A continued-pretraining pilot (10–20M tokens),
   Layer S experiment (social report §5), speech/ASR scoping.
   Nothing in Phases 2–4 touches the production Gemini architecture; a
   fine-tuned model replaces nothing until it beats the baseline on the
   sealed set *and* Ahmed approves deployment separately.

---

*Method note:* every size/count/licence above traces to `dataset_inventory.json`
(HF datasets API `?blobs=true`, datasets-server `/size` + `/rows`, GitHub API,
MADAR publisher page — all fetched 2026-12-06). Claims that could not be
verified are marked unverified in-line (TArC licence, per-forum terms,
Syrinesmati-corpus provenance beyond the inventory's flag, TunSwitch upstream
licence). Pipeline sample runs: `corpus/mission4a/data_layers_manifest.json`.
Dry-run output for `train_qlora.py --dry-run`: config valid, no model loaded.
