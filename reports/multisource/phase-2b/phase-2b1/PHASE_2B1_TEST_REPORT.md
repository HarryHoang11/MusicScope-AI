# Phase 2B.1 — Test Execution Report

**Phase:** `PHASE 2B.1` — Canonical Schema v2 Testing  
**Interpreter:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe` (`Python 3.14.8`, `pytest 9.2.0`)

---

## 1. Exact Test Commands Executed & Results

### Run 1 — Initial Schema v2 Focused Run (Caught Intermediate Bug — `Tested and failed` then fixed)
- **Command:** `.venv\Scripts\python.exe -m pytest tests/unit/test_canonical_schema_v2.py tests/unit/test_metadata_parser.py tests/unit/test_track_uniqueness.py tests/unit/test_license_parser.py tests/leakage/test_split_leakage.py -v`
- **Result:** `58 passed, 1 failed in 7.71s` (`PYTEST_EXIT: 1`).
- **Failure Identified:** `test_12_multiple_primary_labels_or_multi_labels_in_single_label_mode` showed `MULTIPLE_LABELS_IN_SINGLE_LABEL` was skipped when `primary_label="rock|pop"` triggered early `elif`. Fixed `_check_labels_group` in `src/data/canonical_schema_v2.py` (`L1166-1200`) to evaluate `labels` cardinality independently.

### Run 2 — Final Post-Fix Focused & Regression Test Run (`Tested and passed`)
- **Command:**
  `.venv\Scripts\python.exe -m pytest tests/unit/test_canonical_schema_v2.py tests/unit/test_metadata_parser.py tests/unit/test_track_uniqueness.py tests/unit/test_license_parser.py tests/unit/test_dataset_adapters.py tests/leakage/test_split_leakage.py -v`
- **Exit Code:** `0` (`64 passed, 0 failed, 0 skipped in 13.33s`)
- **Workspace Cache Side-Effect Guard:** Verified `data/backup/fma/checksum_cache.json` and `data/backup/gtzan/archive_checksum_cache.json` SHA-256 digests unchanged (`CACHE_HASHES_MATCH: True`).
- **Git Whitespace / Diff Check (`git diff --check`):** Exit Code `0`.

### Run 3 — Non-Destructive Workspace Compatibility Inspection (`Tested and passed`)
- **Command:** `.venv\Scripts\python.exe -c "..."` calling `inspect_schema_compatibility()` on `data/metadata/metadata_catalog.parquet`, `data/processed/cache/gtzan/features.parquet`, `data/synthetic/synthetic_audio_features.parquet`, plus `get_schema_v2_spec_summary()`.
- **Exit Code:** `0` (`non_destructive=True`, `fabricated_defaults_used=False`).

---

## 2. Per-Suite Test Inventory

| Test File | Case Count | Status | Scope Covered |
|---|---:|---|---|
| `tests/unit/test_canonical_schema_v2.py` | `42` | **Tested and passed** | All 20 Phase `2B.1` scenarios + 31-field / `FEATURE_NAMES` disjoint check |
| `tests/unit/test_metadata_parser.py` | `3` | **Tested and passed** | Official MTG autotagging TSV header/tag parsing (`32,572` real split-0 records) |
| `tests/unit/test_track_uniqueness.py` | `2` | **Tested and passed** | MTG duplicate `TRACK_ID` & `55,609` catalog uniqueness verification |
| `tests/unit/test_license_parser.py` | `2` | **Tested and passed** | CC license parsing, ND exclusions, `55,701`/`18,973` real manifest reconciliation |
| `tests/unit/test_dataset_adapters.py` | `5` | **Tested and passed** | Legacy adapter contract compatibility (`tmp_path` fixtures + registry check) |
| `tests/leakage/test_split_leakage.py` | `10` | **Tested and passed** | Existing `select_model_features()`, bool/case/alias guards, KMeans/PCA/Benchmark/Multilabel leakage checks |

---

## 3. Section 8 20-Item Scenario Traceability

| # | Required Scenario | Test Function in `tests/unit/test_canonical_schema_v2.py` | Result |
|---:|---|---|---|
| 1 | Valid single-label record | `test_1_valid_single_label_record_and_dataframe` (`L120`) | Passed |
| 2 | Valid multi-label record | `test_2_valid_multi_label_record_with_and_without_primary_label` (`L133`) | Passed |
| 3 | Missing required identity field | `test_3_missing_required_identity_fields_and_duplicates` (`L152`) | Passed |
| 4 | Invalid data type | `test_4_invalid_data_types_rejected_without_silent_coercion` (`L183`, 6 parametrized cases) | Passed |
| 5 | Invalid SHA-256 | `test_5_invalid_sha256_rejected` (`L194`, 5 parametrized cases) | Passed |
| 6 | Negative audio duration | `test_6_negative_zero_or_non_finite_audio_duration_rejected` (`L207`, 4 parametrized cases) | Passed |
| 7 | Invalid sample rate | `test_7_invalid_sample_rate_rejected` (`L218`, 5 parametrized cases) | Passed |
| 8 | Missing artist ID policy | `test_8_missing_artist_id_policy_enforcement` (`L228`) | Passed |
| 9 | Invalid license status | `test_9_invalid_license_status_and_rights_contradictions` (`L276`) | Passed |
| 10 | Inconsistent eligibility & exclusion reason | `test_10_inconsistent_eligibility_and_exclusion_reason` (`L304`) | Passed |
| 11 | Missing primary label in single-label mode | `test_11_missing_primary_label_in_single_label_mode` (`L327`) | Passed |
| 12 | Multiple primary labels in single-label mode | `test_12_multiple_primary_labels_or_multi_labels_in_single_label_mode` (`L343`) | Passed |
| 13 | Empty multi-label collection | `test_13_empty_multi_label_collection_policy` (`L360`) | Passed |
| 14 | Duplicate multi-label values | `test_14_duplicate_multi_label_values_rejected_before_and_after_normalization` (`L382`) | Passed |
| 15 | Unknown taxonomy label | `test_15_unknown_taxonomy_label_and_custom_registry` (`L401`) | Passed |
| 16 | Malformed label collection | `test_16_malformed_label_collection_rejected` (`L427`, 6 parametrized cases) | Passed |
| 17 | Historical record with unavailable provenance | `test_17_historical_record_with_unavailable_provenance_no_fabrication` (`L436`) | Passed |
| 18 | Synthetic record not mislabeled as verified real | `test_18_synthetic_record_cannot_masquerade_as_verified_real_data` (`L469`) | Passed |
| 19 | Deterministic validation & explicit exceptions | `test_19_deterministic_validation_and_explicit_mode_exceptions` (`L486`) | Passed |
| 20 | Compatibility inspection of older schemas | `test_20_backward_compatibility_inspection_non_destructive_and_honest` (`L518`) | Passed |

---

## 4. Untested & Deferred Scope

- **Not tested:** Streamlit UI 15-route smoke tests (`tests/dashboard/`), PDF/statistical Phase 8 suites (`tests/validation/`), ML benchmark training (`tests/unit/test_ml_benchmark_and_single_label.py`), audio cache extraction (`tests/unit/test_feature_cache_and_mel.py`) — excluded to avoid out-of-scope side effects outside Phase 2B.1.
- **Deferred to later phases:** Integration tests for v2 adapters (`Phase 2B.2`), `TrainingDatasetBuilder` (`Phase 2B.4`), and multi-source AppTest verification (`Phase 2B.6`).
