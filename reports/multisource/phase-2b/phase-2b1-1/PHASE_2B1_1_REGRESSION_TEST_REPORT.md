# Phase 2B.1.1 — Regression Test Execution Report

**Phase:** `PHASE 2B.1.1` — Hardening Regression Tests  
**Interpreter:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe` (`Python 3.14.8`, `pytest 9.2.0`)

---

## 1. Summary of Test Changes (`tests/unit/test_canonical_schema_v2.py`)

- Updated `test_8_missing_artist_id_policy_enforcement` (`L255-L261`) to pass `allow_internal_poc=True` explicitly for GTZAN internal POC validation (`FIX HIGH-03`, proving `strict` no longer silently permits unclear copyright without explicit POC opt-in).
- Added **`8` dedicated regression test functions** (`test_21` through `test_28`, spanning **48** new parametrized and scenario checks, growing `test_canonical_schema_v2.py` from `42` items to **`68` items**):
  1. `test_21_numpy_bool_identity_hardening_high_01` (`L602`) — tests both `bool` & `np.bool_(True/False)` across `is_synthetic`, `is_eligible`, `attribution_required`, `commercial_use_allowed`, `derivatives_allowed`, `redistribution_allowed`.
  2. `test_22_unverified_and_ambiguous_licenses_fail_closed_high_02` (`L718`) — `12` parametrized unverified/missing/ND/non-CC license strings (`Unknown`, `Missing`, `Unspecified`, `All Rights Reserved`, `NoDerivs`, `Art Libre`, `Sampling+`, etc.) verified failing closed against both `ELIGIBLE_PERMISSIVE` and `ELIGIBLE_NC_SA`.
  3. `test_23_verified_licenses_distinguished_from_missing_and_unverified_high_02` (`L733`) — positive/negative validation of verified CC BY/SA, CC0/Public Domain (`attribution_required=False` allowed), and NC/NC-SA licenses (`ELIGIBLE_NC_SA` vs `ELIGIBLE_PERMISSIVE` rejection).
  4. `test_24_research_only_unclear_copyright_poc_restrictions_high_03` (`L779`) — FMA & MTG rejected even with `allow_internal_poc=True`; GTZAN rejected without POC flag in `strict` and `training`, accepted ONLY with explicit `allow_internal_poc=True` + all `commercial/deriv/redist == False`.
  5. `test_25_compatibility_duplicate_columns_no_crash_medium_01` (`L859`) — duplicate `track_id`, `is_synthetic`, `duration_seconds`, `is_eligible`, and `TRACK_ID` alongside `track_id` tested for zero `AttributeError` crash and structured `INVALID_DUPLICATE_COLUMNS` rejection.
  6. `test_26_compatibility_separates_structure_from_training_readiness_medium_02` (`L879`) — `is_eligible=1`, `duration_seconds=-5.0`, `audio_sha256="bad"`, synthetic `dataset_id="synthetic"`, `Unknown` license, incomplete artist provenance, and duplicate `track_id` all verify `compatible_with_v2=False` and `ready_for_v2_training=False`.
  7. `test_27_normalization_dataframe_integrity_and_nullable_int_medium_03` (`L905`) — `FMA_SMALL` + `FMA_SMALL::000002` normalization consistency, `TRACK_ID`/` track_id ` duplicate collisions, mixed `dataset_id` / mixed `taxonomy_version` rejection, `[44100.0, None]` float-in-nullable-int rejection, and valid Pandas `"Int64"` preservation.
  8. `test_28_artist_placeholder_tokens_rejected_low_01` (`L1004`) — `8` parametrized placeholder strings (`"0"`, `"-1"`, `"missing"`, `"undefined"`, `"not available"`, `"unknown"`, `"N/A"`, `""`) verified rejected.

---

## 2. Exact Executed Verification Evidence

### Bytecode Compilation (`compileall`)
- **Command:** `.venv\Scripts\python.exe -m compileall -q src/data/canonical_schema_v2.py tests/unit/test_canonical_schema_v2.py`
- **Exit Code:** `0` (`0` syntax/compile errors).

### Workspace License Classification Cross-Check (`FMA Small` & `MTG-Jamendo`)
- Verified `classify_license_id()` against ALL **63** distinct `track.license` values present in `data/backup/fma/metadata/fma_metadata/tracks.csv` (`small` subset) AND all **7** distinct MTG license names:
  - Every `ND` / `NoDerivs` / `No Derivative Works` / `Music Sharing` -> `EXPLICIT_ND_RESTRICTED`
  - `Art Libre`, `License Art Libre`, `Sampling Plus`, `Noncommercial Sampling Plus` -> `AMBIGUOUS_OR_OTHER`
  - `nan` -> `MISSING_OR_UNKNOWN`
  - Valid CC BY / SA, CC0 / Public Domain, and CC BY-NC / NC-SA strings classified accurately into `VERIFIED_CC_PERMISSIVE`, `VERIFIED_PUBLIC_DOMAIN_OR_CC0`, and `VERIFIED_CC_NC`.

### Focused & Related Pytest Execution
- **Command:**
  `.venv\Scripts\python.exe -m pytest tests/unit/test_canonical_schema_v2.py tests/unit/test_metadata_parser.py tests/unit/test_track_uniqueness.py tests/unit/test_license_parser.py tests/unit/test_dataset_adapters.py tests/leakage/test_split_leakage.py -q`
- **Result Breakdown:**
  - **Exit Code:** `0`
  - **Passed:** `90` (`68` in `test_canonical_schema_v2.py` + `22` across `test_metadata_parser.py` (`3`), `test_track_uniqueness.py` (`2`), `test_license_parser.py` (`2`), `test_dataset_adapters.py` (`5`), `tests/leakage/test_split_leakage.py` (`10`))
  - **Failed:** `0`
  - **Skipped:** `0`
  - **Warnings / Side Effects:** Re-verified post-edit via final Section 12 `-ra` run (`PHASE_2B1_1_FINAL_REPORT.md`). *(Note: an intermediate run prior to fixing 2 test-fixture keyword/column errors inside `test_24` and `test_25` reported `88 passed, 2 failed`; those test helper defects were corrected in `tests/unit/test_canonical_schema_v2.py` and re-run cleanly to `90 passed`.)*
