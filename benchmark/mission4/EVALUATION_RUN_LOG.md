# Mission 4 — Evaluation Run Log (Phase 1+3 evaluation runs)

All times UTC (Africa/Tunis = UTC+1). Every number below traces to a saved JSON in this directory.

- **Git commit (HEAD, branch `mission4`, unchanged throughout):** `8fd9fc625a13c45c3f2e1b6a0aa51049b039f41b`
- **Runner:** `benchmark/evaluate_v2.py` (unmodified) + `benchmark/evaluate.py`
- **Venv:** `/tmp/mago-venv/bin/python` (Python 3.12.3)
- **Model:** Gemini `gemini-3.5-flash-lite` (provider default), candidate and judge — same-family judge caveat from evaluate_v2 applies.
- **Credentials:** Gemini via the secure connector exactly as `evaluate.build_provider` does (dynamic_credentials surrogate, in-process only, never printed or written).

## Code change made for these runs (1, minimal, backwards-compatible)

`benchmark/evaluate.py::build_provider` now honours env `MAGO_CONNECTOR` (default `custom.google-ai-studio`, unchanged behaviour when unset) for the dynamic_credentials lookup — the same rotation pattern `benchmark/adversarial/run_adversarial.py` already uses. Needed because the default connector's key was 429-throttled to ~1 item / 3 min (see R1a). No question, expected answer, keyword, rubric, or scorer was modified anywhere in these runs.

## Question-file hashes (sha256)

| File | sha256 |
|---|---|
| `benchmark/questions/mission4_expansion_350.jsonl` | `7eb8c4e421acc470bfa51ad02897470f557565cd79d6b798a302205f2ce39d93` |
| `benchmark/mission4/mission4_sealed_questions.jsonl` | `26d5ea6e747f95b4e35b6df91b51ee9c72a83761c2e4f81f95ec521544f91634` |

Sealed hash verified **before** R2 against `SEALED_FREEZE.md` (expected `26d5ea6e…f91634`) — **MATCH**. The sealed file was never edited.

---

## R1a — Expansion 350, generation + keyword/exact (`--skip-judge`)

**Deviation (disclosed): sharded parallel execution.** The commissioned single command was started first (16:09 UTC, default connector): after ~11 min only 14/350 items were done with 9× 429 waits — the default key is heavily throttled. That process was stopped and R1a was executed as 6 parallel shards of the *unmodified* runner (round-robin split of the same questions file, `--generate --skip-judge`, 7 s spacing, one connector per shard), then merged in original question order by `mission4/merge_r1a.py`, which recomputes the summary in evaluate_v2's exact format. Per-shard outputs and logs are preserved under `mission4/shards/` and `mission4/logs/r1a_s*.log`.

- Shards 1–5 (connectors -4, -5, -6, -7, -8), 16:20–~17:05 UTC: completed.
- Shard 0 (default connector `custom.google-ai-studio`): pathological throttling (37× 429 waits, 11 ok + 7 errors in ~50 min). **Abandoned**; its 59 items were re-run as 5 sub-shards (redo0–4) on connectors -4…-8, 17:00–~17:10 UTC: 55 ok, 4 errors. (The 11 answers the abandoned shard had generated in memory were discarded and regenerated — R1 is not a sealed set; disclosed here.)
- Generation errors (post-retry failures) across shards: 15 items — mago-bench-176, -197, -201, -227, -233, -299, -325, -358, -367, -373, -378, -381, -388, -409, -465. All 15 were completed in a dedicated completion run (connector -5, 0× 429, 0 errors) and merged (non-empty answer wins).
- **Final merged result** (`mission4/expansion350_v2.json`): 350/350 rows, 0 missing, 0 empty answers.
  - Keyword: **pass 255 / fail 45 / manual 50** → auto-scored denominator 300, **85.0 % pass**.
  - Exact match (short-answer items only): **113 / 268 = 42.2 %**.
  - Note: keyword-"manual" (50, empty keyword list) ≠ scoring-field "manual" (59); 9 manual-scored items carry keywords (incl. multi-turn items) and are keyword-scored by the legacy scorer as designed.
- 429 waits: shard logs s0–s5: 37+27+22+22+27+22 = 157; redo r0–r4: 5+5+6+5+5 = 26; completion: 0; aborted first attempt: 63 (its own log, `mission4/logs/r1a.log`). Total R1a ≈ **246** 429 retry-waits (60 s each, built-in).

## R1b — Judge sample over the 350 (`mission4/judge_sample.py`)

- Stratified random sample of the 291 auto-scored items, strata = category, **RNG seed 42**, n = **170**. Allocation: arabic 32, code_switching 4, coding 22, culture 2, derja 33, english 31, french 26, geography 3, institutions 2, logic 4, math 11.
- Second priority (covered in full): all **47** manual-scored non-`turns` items were also judged ("manual_extra" group). The 12 structured multi-turn items were excluded here (R3 covers all 14 type=multi-turn items); mago-bench-482/-483 (type multi-turn, scoring auto) fall in the sample group.
- Connector: `custom.google-ai-studio-4`. Run 17:20–17:54 UTC. 429 waits: 4. Judge errors: 0. Checkpointed after every item (resume-safe).
- Output: `mission4/expansion350_judge_sample.json` (contains `sample_ids`, `manual_extra_ids`, per-item verdicts).
  - Sample (170): **pass 163 / fail 7 = 95.9 %**; hallucination flags 3 (mago-bench-236, -254, -260).
  - Manual-extra (47): **pass 39 / fail 8 = 83.0 %**; hallucination flags 5 (mago-bench-181, -182, -208, -213, -220 — all hallucination-resistance traps).
  - Keyword-vs-judge disagreements in the sample: **19** (ids in worklist).
- **Sampled ids (seed 42):** mago-bench-151, mago-bench-152, mago-bench-153, mago-bench-154, mago-bench-155, mago-bench-157, mago-bench-158, mago-bench-161, mago-bench-162, mago-bench-163, mago-bench-169, mago-bench-170, mago-bench-171, mago-bench-172, mago-bench-173, mago-bench-174, mago-bench-177, mago-bench-184, mago-bench-190, mago-bench-192, mago-bench-195, mago-bench-198, mago-bench-200, mago-bench-201, mago-bench-202, mago-bench-205, mago-bench-210, mago-bench-211, mago-bench-212, mago-bench-216, mago-bench-217, mago-bench-221, mago-bench-225, mago-bench-226, mago-bench-227, mago-bench-229, mago-bench-234, mago-bench-236, mago-bench-239, mago-bench-240, mago-bench-245, mago-bench-246, mago-bench-247, mago-bench-252, mago-bench-254, mago-bench-255, mago-bench-256, mago-bench-257, mago-bench-258, mago-bench-259, mago-bench-260, mago-bench-261, mago-bench-262, mago-bench-264, mago-bench-265, mago-bench-266, mago-bench-267, mago-bench-269, mago-bench-271, mago-bench-272, mago-bench-275, mago-bench-277, mago-bench-280, mago-bench-281, mago-bench-282, mago-bench-285, mago-bench-286, mago-bench-290, mago-bench-291, mago-bench-301, mago-bench-302, mago-bench-304, mago-bench-305, mago-bench-307, mago-bench-308, mago-bench-309, mago-bench-312, mago-bench-313, mago-bench-314, mago-bench-315, mago-bench-316, mago-bench-318, mago-bench-319, mago-bench-320, mago-bench-321, mago-bench-322, mago-bench-325, mago-bench-326, mago-bench-327, mago-bench-334, mago-bench-335, mago-bench-336, mago-bench-342, mago-bench-345, mago-bench-349, mago-bench-358, mago-bench-359, mago-bench-360, mago-bench-361, mago-bench-364, mago-bench-369, mago-bench-370, mago-bench-371, mago-bench-372, mago-bench-373, mago-bench-374, mago-bench-377, mago-bench-378, mago-bench-380, mago-bench-381, mago-bench-382, mago-bench-383, mago-bench-384, mago-bench-385, mago-bench-386, mago-bench-391, mago-bench-392, mago-bench-393, mago-bench-395, mago-bench-397, mago-bench-398, mago-bench-399, mago-bench-400, mago-bench-402, mago-bench-408, mago-bench-409, mago-bench-422, mago-bench-423, mago-bench-424, mago-bench-427, mago-bench-428, mago-bench-430, mago-bench-431, mago-bench-436, mago-bench-438, mago-bench-439, mago-bench-440, mago-bench-442, mago-bench-444, mago-bench-447, mago-bench-448, mago-bench-449, mago-bench-450, mago-bench-452, mago-bench-453, mago-bench-455, mago-bench-458, mago-bench-460, mago-bench-461, mago-bench-462, mago-bench-464, mago-bench-468, mago-bench-470, mago-bench-471, mago-bench-474, mago-bench-476, mago-bench-477, mago-bench-478, mago-bench-480, mago-bench-482, mago-bench-483, mago-bench-486, mago-bench-489, mago-bench-490, mago-bench-491, mago-bench-492, mago-bench-493, mago-bench-496, mago-bench-498, mago-bench-499

## R2 — Sealed 60, single evaluation (generation + judge)

- Hash verified first (above). **One** invocation of the unmodified runner, exactly as commissioned:
  `MAGO_CONNECTOR=custom.google-ai-studio-6 python evaluate_v2.py --questions mission4/mission4_sealed_questions.jsonl --generate --out-prefix mission4/sealed60`
- 17:17–17:38 UTC. Generation: 60/60, 0 errors. Judge: 60/60, 0 errors. 429 waits: 2. **No re-runs of any sealed item.**
- Output: `mission4/sealed60_v2.json` (+ runner's own `mission4/sealed60_human_review.md`).
  - Keyword: **pass 50 / fail 2 / manual 8** → auto-scored 52, **96.2 %**.
  - Exact: **14 / 49 = 28.6 %**.
  - Judge: **56 / 60 pass = 93.3 %**; hallucination flags: 1 (ms4-021). Judge FAILs: ms4-020, ms4-021, ms4-037, ms4-041 — of which ms4-020 and ms4-041 are the multi-turn items judged context-less here and **superseded by R3 (both PASS with context)**; reporting should use judge 58/60 = 96.7 % after R3 replacement, with both versions kept and labelled.

## R3 — Multi-turn completion (`mission4/multiturn_pass.py`)

- All 16 multi-turn items: 14 in the 350 (12 with structured `turns`, 2 — mago-bench-482/-483 — with both turns embedded in the `question` text) + 2 sealed (ms4-020, ms4-041).
- Method: full `turns` sent through the provider chat interface (history = all but final turn, final turn as user message). For string-form `turns` (mago-bench-353/-354/-355/-418/-419/-420: user turns only) and the 2 embedded-turn items, the exchange was run sequentially with the model's own replies as assistant turns (flagged per-item in the JSON: `string_turns_sequential` / `embedded_turns_rebuilt`). Judge received the full transcript as its question context (disclosed in the script header) because the rubrics reference earlier turns.
- Connector: `custom.google-ai-studio-7`. 17:56–18:07 UTC, two passes (first pass: 6 string-turn items errored on message format `'str' object has no attribute 'get'`; fixed by the sequential handling above and completed in the second pass — generation-format fix only, no completed item was re-run). 429 waits: 0.
- Output: `mission4/multiturn_results.json` — 16/16 judged:
  - Expansion (14): **13 pass / 1 fail** — fail: mago-bench-188 (hallucination flag set).
  - Sealed (2): **2 pass / 0 fail** (ms4-020, ms4-041 — replace their R2 rows in reporting).

## R4 — Human-review worklists (`mission4/build_review_lists.py`)

Generated, HUMAN VERDICT fields left blank for the coordinator's review pass:

- `mission4/human_review_expansion.md` — from R1b: 15 judge FAILs, 8 hallucination flags, 19 keyword-vs-judge disagreements, 20-item seeded (42) 10 % sample of judge PASSes → 51 unique items listed, + R3 multi-turn FAIL section (mago-bench-188).
- `mission4/human_review_sealed.md` — from R2: 4 judge FAILs, 1 hallucination flag, 2 keyword-vs-judge disagreements, 5-item 10 % PASS sample → 10 unique items listed; header note records the R3 supersession of ms4-020/ms4-041.

## Files written

- `benchmark/evaluate.py` (MAGO_CONNECTOR change only)
- `benchmark/mission4/expansion350_v2.json` (merged R1a), `benchmark/mission4/shards/*` (per-shard questions + outputs), `benchmark/mission4/merge_r1a.py`
- `benchmark/mission4/judge_sample.py`, `benchmark/mission4/expansion350_judge_sample.json`
- `benchmark/mission4/sealed60_v2.json`, `benchmark/mission4/sealed60_human_review.md` (runner-generated)
- `benchmark/mission4/multiturn_pass.py`, `benchmark/mission4/multiturn_results.json`
- `benchmark/mission4/build_review_lists.py`, `benchmark/mission4/human_review_expansion.md`, `benchmark/mission4/human_review_sealed.md`
- `benchmark/mission4/logs/*.log` (full run logs, incl. 429/error lines)
- This log. Nothing committed (coordinator commits); branch stayed `mission4` throughout.

## Quota observations

429s are per-key rate windows (60 s built-in wait recovers them), not hard caps: every connector eventually completed its work. The default `custom.google-ai-studio` key is by far the most throttled (63 + 37 waits, ~1 item/3 min at worst); keys -4…-8 sustained ~1 item/15–25 s in parallel. Total across all runs ≈ 252 429 retry-waits. No run was hard-stopped by quota; no partial results were lost (judge_sample and multiturn_pass checkpoint after every item; evaluate_v2 shards that finished wrote complete outputs).
