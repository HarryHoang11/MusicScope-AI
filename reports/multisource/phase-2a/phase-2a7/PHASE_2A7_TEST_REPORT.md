# Phase 2A.7 - Test Report

## Test design

1. **MTG-free import:** import registry/adapters and core runtime modules without loading MTG files.
2. **MTG-free configuration:** choose GTZAN through adapter/registry/config without MTG source-code changes.
3. **Missing MTG:** block MTG audio while running GTZAN cached features and verify no crash.
4. **Provenance:** every real result includes dataset ID and source manifest/digest.
5. **Label compatibility:** verify no automatic cross-taxonomy label mapping.
6. **Regression:** run existing adapter, backup-dataset, page smoke and relevant unit suites.

## Existing relevant tests

- `tests/unit/test_dataset_adapters.py`
- `tests/integration/test_backup_datasets_e2e.py`
- `tests/unit/test_feature_extraction.py`
- `tests/unit/test_ml_benchmark_and_single_label.py`
- `tests/dashboard/test_streamlit_smoke.py`
- `tests/unit/test_music_similarity.py`

## Execution result

**NOT_EXECUTED**

- VS Code test discovery found no matching test items for the two requested files.
- Direct `.venv/Scripts/python.exe -m pytest -q tests/unit/test_dataset_adapters.py tests/integration/test_backup_datasets_e2e.py` exited `3221225781` (`-1073741515`).

This result is not a test failure in application code. It is an executable/environment failure. No test pass is claimed.

## Exit criteria pending execution

- No active MTG runtime/training/evaluation dependency.
- GTZAN pipeline pass.
- Missing-MTG import/config pass.
- Provenance assertion pass.
- Dashboard source display pass.
- Regression suite pass.
