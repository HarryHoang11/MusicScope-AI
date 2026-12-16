# Phase 2B.1.1 — Independent Test & Adversarial Verification Evidence

**Project:** MusicScope AI  
**Repository:** `D:\CSA\MusicScope AI` (`phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`)  
**Interpreter:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe` (`Python 3.14.8`, `pytest 9.2.0`)

---

## 1. Executed Compile & Focused Pytest Verification (**Test Evidence**)

### 1.1 Bytecode Compilation (`compileall`)
- **Command:** `.venv\Scripts\python.exe -B -m compileall -q src/data/canonical_schema_v2.py tests/unit/test_canonical_schema_v2.py`
- **Exit Code:** `0`
- **Result:** Clean compilation, zero syntax errors.

### 1.2 Focused Test Suites (Section 10)
- **Command:** `.venv\Scripts\python.exe -m pytest tests/unit/test_canonical_schema_v2.py tests/unit/test_metadata_parser.py tests/unit/test_track_uniqueness.py tests/unit/test_license_parser.py tests/unit/test_dataset_adapters.py tests/leakage/test_split_leakage.py -ra`
- **Exit Code:** `0`
- **Duration:** `14.41s`
- **Totals:** **`90 passed, 0 failed, 0 skipped, 0 warnings`**

| Test File | Collected Items (`--collect-only -q`) | Executed Result |
|---|---:|---|
| [`tests/unit/test_canonical_schema_v2.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_canonical_schema_v2.py) | `68` | `68 passed` |
| [`tests/leakage/test_split_leakage.py`](file:///d:/CSA/MusicScope%20AI/tests/leakage/test_split_leakage.py) | `10` | `10 passed` |
| [`tests/unit/test_dataset_adapters.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_dataset_adapters.py) | `5` | `5 passed` |
| [`tests/unit/test_metadata_parser.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_metadata_parser.py) | `3` | `3 passed` |
| [`tests/unit/test_license_parser.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_license_parser.py) | `2` | `2 passed` |
| [`tests/unit/test_track_uniqueness.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_track_uniqueness.py) | `2` | `2 passed` |
| **Total Focused Scope** | **`90`** | **`90 passed`** |

- **Limitation:** These `90` tests do NOT represent full-project regression coverage (e.g., Streamlit pages, clustering, similarity, or classification suites were not executed).

---

## 2. In-Memory Mutation Verification of Existing Regression Tests (**Test Evidence**)

Executed in memory (zero files modified) by monkeypatching reverted buggy logic into `src.data.canonical_schema_v2` and executing the target regression functions from `tests/unit/test_canonical_schema_v2.py`:

| Original Defect | Simulated Bug Reintroduced (In Memory) | Regression Test Run | Observed Outcome | Genuine Bug Detection? |
|---|---|---|---|---|
| `HIGH-01` | `_strict_bool_value` returns `np.bool_` without converting to native `bool` | `test_21_numpy_bool_identity_hardening_high_01` | **`AssertionError` (FAIL)** | **Yes** (catches `np.bool_` identity bypasses) |
| `HIGH-02` | `classify_license_id` falls back to `VERIFIED_CC_PERMISSIVE` on missing/unknown/ambiguous IDs | `test_22_unverified_and_ambiguous_licenses_fail_closed_high_02` (`"Unknown"`, `"Art Libre"`, `"Sampling+"`) | **`AssertionError` (FAIL)** | **Yes** for standalone blacklist tokens; **NO** for CC-prefixed suffix bypasses (`NEW-HIGH-01` gap!) |
| `HIGH-03` | `INTERNAL_POC_ELIGIBLE_DATASETS` expanded universally to all 4 datasets | `test_24_research_only_unclear_copyright_poc_restrictions_high_03` | **`AssertionError` (FAIL)** | **Yes** |
| `MEDIUM-01` | Old direct `df["is_synthetic"].any()` indexing on duplicate column | `test_25_compatibility_duplicate_columns_no_crash_medium_01` setup | **Crashes `ValueError`** in unfixed mimic vs clean pass in fixed code | **Yes** for exact/case-colliding columns; **NO** for uncolliding case/space extra columns (`NEW-HIGH-02`!) |
| `MEDIUM-02` | `inspect_schema_compatibility` returns `ready_for_v2_training=True` purely from column names | `test_26_compatibility_separates_structure_from_training_readiness_medium_02` | **`AssertionError` (FAIL)** | **Yes** for tested bad cases; **NO** for `NEW-HIGH-01`/`NEW-HIGH-02` bypasses |
| `MEDIUM-03` | `_is_strict_int` treats whole-value `float` (`44100.0`) as integer | `test_27_normalization_dataframe_integrity_and_nullable_int_medium_03` | **`AssertionError` (FAIL)** | **Yes** |
| `LOW-01` | `{"0", "-1", "missing", "undefined", "not available"}` removed from `FAKE_IDENTITY_TOKENS` | `test_28_artist_placeholder_tokens_rejected_low_01` (all 5 tokens) | **`AssertionError` (FAIL)** on all 5 | **Yes** |

---

## 3. Adversarial Probe Results Across Sections 3–9 (**Test Evidence**)

### 3.1 Section 3 — Strict Boolean Matrix (`HIGH-01`)
- Tested all 6 boolean fields (`is_synthetic`, `is_eligible`, `attribution_required`, `commercial_use_allowed`, `derivatives_allowed`, `redistribution_allowed`) × 10 values (`True`, `False`, `np.bool_(True)`, `np.bool_(False)`, `0`, `1`, `"true"`, `"false"`, `None`, `float("nan")`) × `normalize in (False, True)`, plus `pd.Series([True, pd.NA], dtype="boolean")`:
  - `np.bool_(True)` and `np.bool_(False)` match Python `True`/`False` on every invariant: `is_synthetic=np.bool_(True)` rejected (`SYNTHETIC_RECORD_REJECTED_AS_REAL`, also caught in `inspect_schema_compatibility` -> `SYNTHETIC_DEMO_FIXTURE`), `is_eligible=np.bool_(True)` + `exclusion_reason="CORRUPT_AUDIO"` or `EXCLUDED_ND` rejected, `is_eligible=np.bool_(False)` + `exclusion_reason=None` / `"NONE"` rejected (including under `normalize=True`), `is_eligible=np.bool_(False)` + `"CORRUPT_AUDIO"` accepted in `strict` (`eligible_record_count=0`) and rejected in `training` (`NOT_ELIGIBLE_FOR_TRAINING`), `commercial_use_allowed=np.bool_(True)` rejected on `ELIGIBLE_NC_SA` (`LICENSE_RIGHTS_CONFLICT`), `derivatives_allowed=np.bool_(True)` rejected on `EXCLUDED_ND`, `redistribution_allowed=np.bool_(True)` rejected on `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, `attribution_required=np.bool_(False)` rejected on `CC BY 4.0`.
  - Ints `0`, `1`, strings `"true"`, `"false"`, `pd.NA`, and `None`/`nan` (on required schema booleans) are ALL rejected (`INVALID_DATA_TYPE`) in both `normalize=False` and `normalize=True`.
  - **Only Boolean-Adjacent Defect (`NEW-HIGH-02`):** Passing extra boolean column named `'IS_SYNTHETIC'` or `' Is_Synthetic '` with `True` returns **`valid=True, eligible_record_count=1`** and **`ready_for_v2_training=True`**.

### 3.2 Section 4 — License Adversarial Matrix (`HIGH-02` & `NEW-HIGH-01`)
- Standalone baseline strings (`"Unknown"`, `"  unknown  "`, `"MISSING"`, `"Unspecified"`, `"All Rights Reserved"`, `"NoDerivs"`, `"Attribution-NoDerivs 3.0 France"`, `"Art Libre"`, `"Sampling+"`, `"Sampling Plus"`, `"Noncommercial Sampling Plus"`, `"Music Sharing"`, `""`, `"   "`, `None`, `"https://example.com/custom-license"`, `"MIT"`, `"GPL-3.0"`, `"WTFPL"`, `"CUSTOM_UNVERIFIED_ID"`, `'Attribution 4.0 No Derivatives'`, `'Attribution 4.0 (SA-ND)'`, `'CC BY 4.0 No-Deriv'`, `'CC BY-NC-SA 4.0 (Draft / Unverified)'`) all fail closed (`perm_ok=False, nc_ok=False`).
- Real local FMA (`113` total distinct `track.license` values; `62` non-null + `1` NaN in `small` subset) & MTG (`7` `license_name` values) matched expected CC vs non-CC split cleanly (`65` verified CC/PD vs `48` non-CC across full `tracks.csv`). MTG `92` raw `license_url` values return `UNRECOGNIZED_OR_UNVERIFIED` or `EXPLICIT_ND_RESTRICTED`.
- **Verified Bypass Hits (`NEW-HIGH-01`):**
  - `'CC BY 4.0 (ND)'` -> `classify_license_id() == 'VERIFIED_CC_PERMISSIVE'` -> `training` `valid=True`, `inspect_schema_compatibility()` `compat=True, ready=True`
  - `'CC BY 4.0 Commercial Forbidden'` -> `'VERIFIED_CC_PERMISSIVE'` -> `training` `valid=True`, `compat=True, ready=True`
  - `'CC BY 4.0 - Unknown Terms'` -> `'VERIFIED_CC_PERMISSIVE'` -> `training` `valid=True`, `compat=True, ready=True`
  - `'CC BY 4.0 Unverified Draft'` -> `'VERIFIED_CC_PERMISSIVE'` -> `training` `valid=True`
  - `'Attribution 3.0 Custom Research Only'` -> `'VERIFIED_CC_PERMISSIVE'` -> `training` `valid=True`
  - `'Attribution 99.9 Fake Version (Restrictions Apply)'` -> `'VERIFIED_CC_PERMISSIVE'` -> `training` `valid=True`
  - `'Attribution 4.0 - No Redistribution'` -> `'VERIFIED_CC_PERMISSIVE'` -> `training` `valid=True`
  - `'CC BY-NC-SA 4.0 (Draft - Unverified)'` -> `'VERIFIED_CC_NC'` -> `training` `valid=True`, `compat=True, ready=True`

### 3.3 Section 5 — `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` Matrix (`HIGH-03`)
- Executed all `90` matrix cases (`5 datasets × 3 modes × 2 POC flags × 3 eligibility states`):
  - `gtzan` `is_eligible=True`: passes ONLY when `allow_internal_poc=True` (`strict`, `training`, `catalog_audit`); fails with `LICENSE_POC_ONLY_NOT_PRODUCTION_ELIGIBLE` when `allow_internal_poc=False` (including inside `inspect_schema_compatibility()`).
  - `fma_small`, `mtg_jamendo`, `magnatagatune`, `unknown_ds` with `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` & `is_eligible=True`: ALWAYS rejected (`UNCLEAR_COPYRIGHT_DATASET_NOT_POC_APPROVED`), even when `allow_internal_poc=True`.
  - All 5 datasets with `is_eligible=False, exclusion_reason="LICENSE_HOLD_OR_UNCLEAR"`: allowed in `strict`/`catalog_audit` (if known dataset), rejected in `training` (`NOT_ELIGIBLE_FOR_TRAINING`).
  - Phase 2A `HOLD` conflict probe: `magnatagatune` with `license_id="CC BY-NC-SA 3.0"`, `license_status="ELIGIBLE_NC_SA"` returns `valid=True` in `training` mode.

### 3.4 Sections 6, 7, 8 — Duplicate Columns, Training Readiness & DataFrame Integrity (`MEDIUM-01..03`)
- Duplicate columns (`track_id` dup, `is_synthetic` dup, `license_status` conflicting dup, `TRACK_ID`, `' track_id'`, `'track_id '`, dup unknown `'extra_col'`, `'foo'`/`'FOO'`): `inspect_schema_compatibility()` never crashes (`INVALID_DUPLICATE_COLUMNS`, `compat=False, ready=False`); `validate_canonical_v2_dataframe()` returns `valid=False, valid_record_count=0`, **but leaves `eligible_record_count=1` on exact/ambiguous duplicates where the last duplicate value is valid (`NEW-MEDIUM-01`)**.
- Structural vs Training Readiness (`13` probes): all `10` semantic errors (`is_eligible=1`, negative duration, bad SHA, synthetic dataset_id, unknown license, bad taxonomy, bool string, SR `500`, missing provenance claiming `COMPLETE`, eligible+exclusion conflict) and disguised synthetic indicators (`dataset_id='fma_small'` + `source_dataset='Synthetic Generator Output'` or `synth_track_00001`) return `compatible_with_v2=False, ready_for_v2_training=False`. Audit-excluded `CORRUPT_AUDIO` row returns `compatible_with_v2=True, ready_for_v2_training=False`. Unnormalized `'IS_SYNTHETIC'=True`, `' Is_Synthetic '=True`, `'DATA_ORIGIN'='SYNTHETIC DEMO'` bypass detection and return **`compatible_with_v2=True, ready_for_v2_training=True`** (`NEW-HIGH-02`).
- Normalization & Nullable Integers: `FMA_SMALL` + `FMA_SMALL::000002` normalizes cleanly (`valid=True`); duplicate prefix rows fail `DUPLICATE_TRACK_ID` & `DUPLICATE_DATASET_TRACK_ID` cleanly; mixed FMA+GTZAN (`require_single_dataset=True`) returns `valid=False, valid_record_count=0, eligible_record_count=2` (`NEW-MEDIUM-01`); `pd.Series(..., dtype="Int64")` passes; `[44100.0, None]` fails (`INVALID_DATA_TYPE`); plain Python `pd.DataFrame([44100, None])` upcasts to `float64` (`INVALID_DATA_TYPE`); `np.int64`/`np.uint32` pass; `bool`/`str`/missing on `PASS` fail.

### 3.5 Section 9 — Artist & Identity Placeholders (`LOW-01`)
- Tested `17` tokens across `artist_id`, `album_id`, `dataset_track_id`: `"0"`, `"-1"`, `"missing"`, `"undefined"`, `"not available"`, `"unavailable"`, `"tbd"`, `" Unknown "`, `"N/A"`, `"anon"` rejected on `artist_id` (`FABRICATED_ARTIST_ID`); `""`, `"   "` rejected on all three; legitimate `"0000"`, `"artist_0"`, `"1"`, `"12345"`, `"mtt_art_abcdef012345"` accepted. Confirmed `0` placeholder hits in local FMA (`16,341` artists, min `1`), MTG (`3,565` artists), and MagnaTagATune (`270` raw artists).
