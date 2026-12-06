# Mission 4A — Training Data Layers (samples)

Prepared by `training/mission4a/prep.py`. Full design + licence audit:
`research/mission4a/MISSION_4A_TRAINING_RESEARCH.md`.

- `data_layers_manifest.json` — sample-run counts (in/out per stage, per source)
  for the default (commercial-path) run, the research-only Layer A run, and the
  Layer S social run.
- `samples/layer_a_sample.jsonl` — 20 records, Layer A raw corpus schema
  `{text, source, dataset, config, script, license}`.
- `samples/layer_b_sample.jsonl` — 20 records, Layer B instruction schema
  `{instruction, response, source, dataset, script, license}`.
- `samples/layer_c_sample.jsonl` — Layer C knowledge records (MAGO KB, 24).
- `social/` — Layer S sample (20 records with full provenance schema) + manifest.
  Layer S is **never** merged into Layer C.

Bulk data is **not** committed (see `training/mission4a/.gitignore`); it is
produced by prep.py at bulk-run time, behind Ahmed's approval gate.
