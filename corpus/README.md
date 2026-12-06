# MAGO Corpus

Proprietary Tunisian Arabic (Derja) language resources for MAGO GPT.

## Categories
Everyday conversation · idioms & expressions · Béja & north-western vocabulary · Tunis dialect · Sfax dialect · Sousse dialect · Arabic/French code-switching · Arabizi · cultural references · geography · institutions · technical terminology.

## Rules (non-negotiable)
- Every record carries `source`, `license`, provenance and `anonymized` per `data/schema.json`.
- **No scraping** of personal conversations or copyrighted material without authorisation/licence.
- Seed data (`data/seed_examples.jsonl`, 40 records) is **original, authored for this project** — `source: "original-authored"`.
- Personal data is anonymised before inclusion; contributors consent in writing.

## Existing-dataset audit (next step, M3)
Before ingesting any external Derja/Arabic dataset, record: name, URL, licence, personal-data risk, dialect coverage. No dataset is ingested in this MVP.

## Pipeline
`pipeline/clean.py` — normalisation, deduplication, Arabizi digit handling. See `pipeline/README.md`.
