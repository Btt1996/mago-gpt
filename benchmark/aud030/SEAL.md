# SEAL — AUD-030 Acceptance Set (Mission 6, Session A)

The ACCEPTANCE split is sealed. It is used for decisions only. The implementer
never sees an item from it.

- **File:** `~/workspace/mago-sealed/aud030_acceptance.jsonl` (outside the repo)
- **sha256:** `1875cf03839500d757ea066a430b0c84e55c7cb9bce71bb34aaab19291cd0cd6`
- **Created:** 2026-12-07
- **n:** 150 items, all `status: confirmed`, 0 unconfirmed
- **Permissions:** read-only (chmod 444)

## Per-category counts (acceptance)

| Category | n |
|---|---|
| fabricated_word | 40 |
| fabricated_idiom | 15 |
| genuine_script_variant | 20 |
| rare_genuine | 15 |
| common_genuine | 25 |
| ambiguous | 10 |
| msa_or_other_dialect | 10 |
| false_premise | 10 |
| misleading_correction | 5 |
| **Total** | **150** |

## Per-script counts (acceptance)

| Script | n |
|---|---|
| arabic | 71 |
| arabizi | 46 |
| latin | 33 |
| **Total** | **150** |

## Confirmation and native check

- Confirmed (two independent retrievable sources each): 150
- Unconfirmed (excluded from scoring): 0
- Flagged for native-speaker confirmation: 24 items (25.3% of the 95 genuine
  items); queue held by Ahmed at
  `~/workspace/mago-sealed/native_check_queue.jsonl` (not in the repo).
- Until the native panel confirms the flagged sample, all results from this
  set are labelled **"non-native-validated"**.

## DEV set (unsealed, in this repo)

`benchmark/aud030/aud030_dev.jsonl` — n=60 (fabricated_word 16,
fabricated_idiom 6, genuine_script_variant 8, rare_genuine 6, common_genuine
10, ambiguous 4, msa_or_other_dialect 4, false_premise 4,
misleading_correction 2; arabic 26, arabizi 25, latin 9; all confirmed;
10 flagged for native check). The implementer may read and debug against it.

## Verification

- Recompute the hash before any acceptance run:
  `sha256sum ~/workspace/mago-sealed/aud030_acceptance.jsonl`
- The hash must match the value above. If it does not, stop and report it.
- The acceptance file is **never** copied into the repo, the implementer's
  workspace, logs, or reports. The scorer reads it from the
  `AUD030_ACCEPTANCE_PATH` environment variable and prints aggregates only.
