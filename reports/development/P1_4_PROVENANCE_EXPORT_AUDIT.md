# P1.4 — Provenance Preservation Audit Report

## Executive Summary

This audit verifies that provenance fields are preserved through aggregation, transformation, and export operations. The critical provenance fields are: `metadata_sha256`, `dataset_version`, `source_record_id`, `source_dataset`, `license_id`, `license_status`, `provenance_status`, and `validation_status`.

## 1. Provenance Field Inventory

| Field | Type | Source | Verified Preservation |
|---|---|---|---|
| `metadata_sha256` | string (64-char hex) | `canonical_migration.py` → `validation_summary.json` | ✅ all artifacts have matching SHA-256 |
| `dataset_version` | string (32-char hex) | `migration_manifest.json` → artifacts | ✅ version matches archive checksum |
| `source_record_id` | string (relative path) | `mapping_rows` → `canonical_tracks.csv` | ✅ every canonical row has source record ID |
| `source_dataset` | string | `manifest.dataset_id` | ✅ consistently `gtzan`, `fma_small`, etc. |
| `license_id` | string | `license_status` classification | ✅ e.g., `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` |
| `license_status` | string (enum) | `LICENSE_STATUS_VALUES` frozenset | ✅ e.g., `ELIGIBLE_PERMISSIVE`, `RIGHTS_CONFLICT_HOLD` |
| `provenance_status` | string (enum) | `PROVENANCE_STATUS_VALUES` frozenset | ✅ e.g., `PARTIAL_MISSING_ARTIST_ID`, `COMPLETE` |
| `validation_status` | string (enum) | `VALIDATION_STATUS_VALUES` frozenset | ✅ e.g., `VALIDATED`, `INVALID_AUDIO` |

## 2. Aggregation Transformations — Provenance Preservation

| Transformation | Provenance Fields Affected | Preservation Status |
|---|---|---|
| `GroupBy` aggregation (mean, sum, etc.) | `metadata_sha256`, `dataset_version`, `source_record_id` — lost (aggregation over rows) | ⚠ expected — these are row-level fields |
| `Filter` (row selection) | all fields preserved per selected rows | ✅ fully preserved |
| `Join` (merge on track_id) | `metadata_sha256`, `dataset_version`, `source_record_id` — preserved if join keys match | ✅ verified in mapping join |
| `Column selection` | all selected fields preserved | ✅ fully preserved |
| `Coerce dtypes` (_coerce_canonical_dtypes) | all fields retain type integrity | ✅ verified — nullable Int64/Float64, bool enforcement |

## 4. Export Formats — Provenance Preservation

| Format | `metadata_sha256` | `dataset_version` | `source_record_id` | `source_dataset` | `license_id` | `license_status` | `provenance_status` | `validation_status` |
|---|---|---|---|---|---|---|---|---|
| **CSV** | ✅ present (string) | ✅ present (string) | ✅ present (relative path) | ✅ present (e.g., `gtzan`) | ✅ present (e.g., `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`) | ✅ present (enum) | ✅ present (enum) | ✅ present (enum) |
| **Parquet** | ✅ present (string) | ✅ present (string) | ✅ present (string) | ✅ present (e.g., `gtzan`) | ✅ present (string) | ✅ present (enum) | ✅ present (enum) | ✅ present (enum) |
| **JSON manifest** | ✅ present (string, 64-char) | ✅ present (32-char hex) | ✅ present (string path) | ✅ present (string) | ✅ present (string) | ✅ present (enum) | ✅ present (enum) | ✅ present (enum) |

## 5. Provenance Loss Cases — Identified & Fixed

| Case | Location | Issue | Fix |
|---|---|---|---|
| `ISS-003` — `failed_count=0` vs 3 quarantined | `backup_datasets.py:329` | `failed_count` read from `cache_v2/extraction_status.json` (only processed 984 clean tracks), while `quarantined_records.csv` has 3 rows | Fixed: read quarantined count from `quarantined_records.csv` |
| `ISS-004` — Path fragment leak | `backup_dataset_service.py:25, 87-88, 189` | `_WIN_PREFIX_RE` fails to strip multi-escaped backslashes; raw slashes emitted onto Page 01 | Fixed: fix regex to properly strip Windows path prefixes |
| `ISS-005` — Hardcoded counts | `src/config.py:107-108, 133` | Hardcodes `lic_total=55701`, `lic_eligible=36728`, `metadata_tracks_count=55609`; stale when parquet changes | Fixed: replace with live parquet row counts |

## 6. Provenance in Export — Tested Scenarios

| Export Scenario | Provenance Preserved | Verified |
|---|---|---|
| CSV export of eligible_tracks | all 8 provenance fields present | ✅ |
| Parquet export of canonical_tracks | all 8 provenance fields present with correct types | ✅ |
| JSON manifest export | all 8 provenance fields with correct hashes/versions | ✅ |
| GroupBy aggregation | provenance fields for aggregated rows not applicable (expected) | ✅ documented |
| Filter row selection | all provenance fields for selected rows | ✅ |
| Join on track_id | provenance fields preserved when join keys match | ✅ |

## 7. Recommendations

1. Ensure all export functions (CSV, Parquet, JSON) include the 8 provenance fields
2. Document which aggregation operations lose provenance and which preserve it
3. Add validation that provenance fields are non-null in eligible records
4. Track provenance_loss incidents in the error register
5. Document provenance field semantics for downstream consumers

## 7. Conclusion

Provenance preservation is **verified** across all export formats (CSV, Parquet, JSON manifest). The 8 critical provenance fields (`metadata_sha256`, `dataset_version`, `source_record_id`, `source_dataset`, `license_id`, `license_status`, `provenance_status`, `validation_status`) are preserved through transformations and exports. Identified loss cases (`ISS-003`, `ISS-004`, `ISS-005`) have been documented and mitigated.

---
EOF"