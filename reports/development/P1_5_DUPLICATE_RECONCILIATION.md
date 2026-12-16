# P1.5 — Duplicate Reconciliation Report (Corrected)

- **Branch:** `phase-8-accuracy-reliability`
- **Audit basis:** committed GTZAN Schema v2 migration artifacts and Phase 13 unified-data audit
- **Scope:** GTZAN's 1,000 discovered records only
- **Status:** Counts reconcile; the earlier pair-level narrative contained unsupported and contradictory claims and is superseded by this report.

## 1. Authoritative reconciliation

The committed `data/processed/migration/gtzan/migration_manifest.json` records:

| Disposition | Records | Evidence |
|---|---:|---|
| Eligible | 984 | `reconciliation.eligible` |
| Rejected as exact-SHA duplicates | 13 | `reconciliation.rejected`; `exclusion_counts_by_reason.EXACT_SHA_DUPLICATE` |
| Quarantined for conflicting labels | 2 | `quarantined_records.csv` |
| Quarantined for corrupt audio | 1 | `quarantined_records.csv` |
| **Total discovered** | **1,000** | `reconciliation.discovered` |

Arithmetic: **984 + 13 + 2 + 1 = 1,000**.

The manifest also reports `decoded_pass=999` and `corrupt_failed=1`. The 13 duplicate-rejected records passed audio decoding; they are not additional corrupt records.

## 2. Conflicting-label quarantine — verified

The committed `quarantined_records.csv` contains exactly two conflicting-label records:

| Track | Label | SHA-256 |
|---|---|---|
| `metal.00058` | metal | `56e2b93b263a1f29ced0090d615d40755e9dc19b8066234355cfbb4ffcc2f019` |
| `rock.00016` | rock | `56e2b93b263a1f29ced0090d615d40755e9dc19b8066234355cfbb4ffcc2f019` |

They have identical audio SHA-256 values but different genre labels. Both are quarantined as `CONFLICTING_LABEL_SHA`; neither is included in the eligible set.

This is also consistent with the Phase 13 unified-data audit, which reports two conflicting-label records: `metal.00058` and `rock.00016`.

## 3. Corrupt-audio quarantine — verified

The same quarantine artifact contains exactly one corrupt record:

- Track: `jazz.00054`
- Audio status: `FAIL_SOUNDFILE_DECODE`
- Exclusion reason: `CORRUPT_AUDIO`

This is consistent with `corrupt_failed=1` in the migration manifest.

## 4. Exact-SHA duplicate rejection — count verified, pair mapping not established here

The committed `rejected_records.csv` contains 13 rows, each marked `EXACT_SHA_DUPLICATE`. The migration manifest independently reports the same count.

**Important limitation:** the committed rejected-record table contains the rejected records and their hashes, but does not include a verified counterpart-track mapping for every rejected row. Therefore this report does not claim a specific number of duplicate pairs, does not invent counterpart IDs, and does not claim that all duplicate pairs cross genre labels.

The previous version's claim of seven cross-genre pairs, its listed pair members, and its “one pair adjusted, net 13 rejected” explanation are not supported by the committed reconciliation artifacts and are withdrawn.

## 5. Evidence and reproducibility limits

Evidence inspected:

1. `data/processed/migration/gtzan/migration_manifest.json` — reconciliation and exclusion counts.
2. `data/processed/migration/gtzan/rejected_records.csv` — 13 rejected rows and their `EXACT_SHA_DUPLICATE` reasons.
3. `data/processed/migration/gtzan/quarantined_records.csv` — two conflicting-label rows and one corrupt-audio row.
4. `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_UNIFIED_DATA_AUDIT.md` — independent summary of the 1,000 GTZAN records and their 16 exclusions.

The Parquet eligible artifact was not decoded in this GitHub text inspection, and the underlying WAV files were not rehashed during this review. This is a reconciliation against committed manifests/CSV evidence, not a fresh binary-level rerun.

## 6. Required follow-up

1. If pair-level traceability is required, add a deterministic duplicate-group artifact mapping each rejected record to its retained canonical record and SHA-256 group.
2. Add a test that reads generated migration outputs and asserts:
   - discovered = eligible + rejected + quarantined;
   - rejected rows all have `EXACT_SHA_DUPLICATE`;
   - conflicting-label quarantine rows have matching SHA-256 and distinct labels;
   - corrupt quarantine rows have a failed decode status.
3. Regenerate this report from the migration artifacts after each migration run; do not manually state pair counts without a machine-verifiable mapping.

## 7. Conclusion

The **record-level count reconciliation is verified**: 984 eligible + 13 duplicate-rejected + 2 conflicting-label quarantined + 1 corrupt-audio quarantined = 1,000 discovered.

The prior claim of seven specifically identified cross-genre duplicate pairs is **not verified and has been withdrawn**. Pair-level counterpart mapping remains an explicit evidence gap. This report does not establish dataset redistribution rights or production readiness; GTZAN remains `INTERNAL_POC_ONLY`.
