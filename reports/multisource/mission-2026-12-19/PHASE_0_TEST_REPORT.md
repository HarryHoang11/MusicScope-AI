# Phase 0 — Verification & Test Execution Report

**Interpreter:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe` (`Python 3.14.8`, `pytest 9.2.0`)  
**Gate Verdict:** **`VERIFIED`** — Zero unresolved CRITICAL/HIGH schema validation defects.

---

## 1. Real Dataset License Regression Check

- **FMA `tracks.csv` (`113` unique non-null strings across full CSV; `62` non-null in `small`):**
  - All `65` legitimate CC BY / BY-SA / BY-NC / BY-NC-SA / CC0 / Public Domain strings verified (`VERIFIED_CC_PERMISSIVE`, `VERIFIED_CC_NC`, `VERIFIED_PUBLIC_DOMAIN_OR_CC0`).
  - All `37` ND / Music Sharing strings classified `EXPLICIT_ND_RESTRICTED`; all remaining `11` (`Art Libre`, `Sampling Plus`, `Orphan Work`, `Free Music Philosophy`, `Public Domain / Sound Recording Common Law Protection`, etc.) rejected fail-closed.
- **MTG `audio_licenses.csv`:** All `7` `license_name` values classified accurately (`2` Permissive, `2` NC, `2` ND, `1` Art Libre -> `AMBIGUOUS_OR_OTHER`); all `92` unique `license_url` entries classified (`35` Permissive, `29` NC, `27` ND, `1` `http://artlibre.org/licence/lal/` -> `UNRECOGNIZED_OR_UNVERIFIED`).

## 2. Adversarial Security Probes Verified After Fixes

- **`ERR-001`:** All `12` spoofed/ND/unverified CC patterns (`'CC BY 4.0 (ND)'`, `'Attribution 4.0 (ND)'`, `'CC BY 4.0 Commercial Forbidden'`, `'CC BY 4.0 - Unknown Terms'`, `'CC BY 4.0 Unverified Draft'`, `'Attribution 3.0 Custom Research Only'`, `'Attribution 99.9 Fake Version (Restrictions Apply)'`, `'Attribution 4.0 - No Redistribution'`, `'CC BY-NC-SA 4.0 (Draft - Unverified)'`, `'CC BY 4.0 Some Arbitrary Suffix'`, `'https://example.com/licenses/by/4.0/'`, `'https://creativecommons.org/licenses/by-nd/4.0/'`) blocked (`valid=False, eligible_record_count=0, ready_for_v2_training=False`).
- **`ERR-002`:** `'IS_SYNTHETIC'=True`, `' Is_Synthetic '=np.bool_(True)`, `'DATA_ORIGIN'='SYNTHETIC DEMO'` blocked (`valid=False, eligible_record_count=0, is_synthetic=True, ready_for_v2_training=False`).
- **`ERR-003`:** Duplicate `track_id` column and mixed FMA+GTZAN DataFrames return `valid=False, valid_record_count=0, eligible_record_count=0`.
- **`ERR-004`:** `magnatagatune` with `CC BY-NC-SA 3.0` fails `training` (`DATASET_ON_HOLD_CANNOT_BE_ELIGIBLE`) and `inspect_schema_compatibility()` (`ready_for_v2_training=False`), while excluded rows pass `catalog_audit` (`eligible=0`). `ELIGIBLE_PERMISSIVE` with `derivatives_allowed=False` and `ELIGIBLE_NC_SA` with `redistribution_allowed=True` both fail.

## 3. Automated Checks Executed

| Check | Command | Exit Code | Result |
|---|---|---|---|
| Bytecode compilation | `.venv\Scripts\python.exe -B -m compileall -q src/data/canonical_schema_v2.py tests/unit/test_canonical_schema_v2.py` | `0` | Clean |
| Focused pytest suites (`test_canonical_schema_v2.py` incl. `test_29..test_32` + `test_metadata_parser.py` + `test_track_uniqueness.py` + `test_license_parser.py` + `test_dataset_adapters.py` + `test_split_leakage.py`) | `.venv\Scripts\python.exe -m pytest ... -ra` | `0` | **`105 passed in 15.13s`** (`0` failed, `0` skipped) |
| Protected ZIP & checksum check | Python SHA-256 verification | `0` | Unchanged (`f8606672...`, `9cfbbff1...`) |
