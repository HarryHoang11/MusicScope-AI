# MusicScope AI — Phase 7 Regression Report

**Date:** `2026-12-13`  
**Command:** `.venv\Scripts\python.exe -m pytest tests/integration/test_phase7_integration.py tests/integration/test_backup_datasets_e2e.py tests/dashboard/test_streamlit_smoke.py -ra`  
**Result:** **`24 passed in 49.59s`** (`PYTEST_EXIT=0`, `COMPILEALL_EXIT=0`, `0` failed, `0` skipped)  

---

## 1. Defect Resolved During Phase 7 Integration (`ERR-011`)

- **Initial Run (`task-4389`):** `23 passed, 1 failed`.
- **Root Cause Detected:** Live Schema v2 artifacts persist [`migration_manifest.json`](file:///d:/CSA/MusicScope%20AI/data/processed/migration/gtzan/migration_manifest.json) (with counts nested under `"reconciliation"`) and [`quarantined_records.csv`](file:///d:/CSA/MusicScope%20AI/data/processed/migration/gtzan/quarantined_records.csv), while [`split_manifest.json`](file:///d:/CSA/MusicScope%20AI/data/processed/splits/gtzan_v2/split_manifest.json) nests Layer-2/Layer-3 counts under `"layer_2_near_duplicate_scan"` (`cross_split_candidate_pairs`) and `"layer_3_artist_grouping"` (`artist_disjoint_verified`). Initial integration code queried `dataset_manifest.json` / `quarantined_or_corrupt.csv` / `layer2_near_duplicate_audit`.
- **Fix & Re-verification (`task-4408`):** Aligned all paths and JSON keys in [`backup_dataset_service.py`](file:///d:/CSA/MusicScope%20AI/src/services/backup_dataset_service.py) and [`backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py), expanded [`test_phase7_integration.py`](file:///d:/CSA/MusicScope%20AI/tests/integration/test_phase7_integration.py) to assert exact non-zero values (`eligible=984`, `cross_split_candidate_pairs=6`, `"jazz.00054"` in `load_failed_tracks_log`), and verified `24/24` passing tests (`PYTEST_EXIT=0`).

## 2. Live Test-Split Inference Check

- Decoded held-out GTZAN `test`-split real track (`classical`, unseen during training and model selection) via `extract_features_from_file()` -> `predict_gtzan_v2_poc_from_waveform()` and `analyze_uploaded_audio_bytes()`:
  - Returned `predicted_genre == "classical"`, `feature_input == "hybrid_257d"`, `best_model == "HybridSoftVoting_257d"`, `policy_disposition == "INTERNAL_POC_ONLY"`, `promoted_to_production == False`.
