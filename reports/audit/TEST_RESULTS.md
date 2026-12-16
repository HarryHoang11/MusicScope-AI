# MusicScope AI — Baseline Test, Environment & Browser Verification Results

**Verification Timestamp:** 2026-12-14  
**Workspace:** `D:\CSA\MusicScope AI`  
**Branch / HEAD:** `phase-8-accuracy-reliability` @ `6a732394f97462fa0f5883a9ccd84f2729ade3de`  
**Interpreter:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe` (`Python 3.14.8`)  
**Git Status Pre- & Post-Test:** Clean working tree (`0` modified, `0` unintended generated artifacts)

---

## 1. Automated Verification Summary

| Check Command | Result | Details / Notes |
|---|---|---|
| `python -m compileall -q app.py pages dashboard src tests` | **PASS (`exit 0`)** | Zero syntax or bytecode compilation errors |
| `python -m pip check` | **PASS (`exit 0`)** | `No broken requirements found.` |
| `python -m pytest -ra` | **PASS (`exit 0`)** | **`307 passed, 0 failed, 0 skipped, 2 warnings`** in **`229.45s` (`0:03:49`)** |
| Pre-audit Git Recovery Bundle (`git bundle verify`) | **PASS** | `pre-phase1-audit-all-refs.bundle` verified (`17` refs intact) |
| Protected SHA-256 Baseline Checksums | **PASS (6/6)** | All 6 protected archive/checksum/model/parquet hashes verified exact |
| Live Browser Production Audit (`https://musicscope-ai.streamlit.app/Overview`) | **PARTIAL / GAPS** | `16/16` routes load (`0` uncaught `stException`, `jsonCount: 0`); **fails `375x812` mobile reflow (`ISS-002`)** |

---

## 2. Pytest Warnings Breakdown (`2` Warnings Total)

Both warnings originate from `tests/unit/test_gtzan_v2_trainer_phase5.py::test_gtzan_v2_end_to_end_pipeline_and_provenance`:
```text
D:\CSA\MusicScope AI\.venv\Lib\site-packages\sklearn\svm\_base.py:236:
FutureWarning: The `probability` parameter was deprecated in 1.9 and will be removed in version 1.11.
Use `CalibratedClassifierCV(SVC(), ensemble=False)` instead of `SVC(probability=True)`
```
Mapped cleanly to `src/classification/gtzan_v2_trainer.py:224, 247` (`ISS-013`).

---

## 3. Collected Test Suite Inventory (`44` Files / `307` Tests)

| Test File | Collected Count | Category |
|---|---|---|
| `tests/dashboard/test_streamlit_smoke.py` | 20 | Dashboard / AppTest |
| `tests/integration/test_backup_datasets_e2e.py` | 2 | Integration |
| `tests/integration/test_end_to_end_pipeline.py` | 3 | Integration |
| `tests/integration/test_phase7_integration.py` | 3 | Integration |
| `tests/integration/test_phase9_acceptance.py` | 3 | Integration |
| `tests/leakage/test_split_leakage.py` | 10 | Leakage Guard |
| `tests/unit/test_advanced_statistics.py` | 4 | Statistics |
| `tests/unit/test_archive_pilot.py` | 6 | Archive / Pilot |
| `tests/unit/test_audio_manifest.py` | 2 | Manifests |
| `tests/unit/test_audio_validation.py` | 2 | Audio |
| `tests/unit/test_canonical_migration_phase2.py` | 1 | Migration |
| `tests/unit/test_canonical_schema_v2.py` | 83 | Schema v2 |
| `tests/unit/test_cloud_deployment_readiness.py` | 4 | Cloud / Packaging |
| `tests/unit/test_cloud_hardening_phase_b_e.py` | 10 | Cloud Hardening |
| `tests/unit/test_dataset_adapters.py` | 5 | Adapters |
| `tests/unit/test_feature_cache_and_mel.py` | 1 | Feature Cache |
| `tests/unit/test_feature_cache_v2_phase4.py` | 1 | Cache v2 |
| `tests/unit/test_feature_extraction.py` | 5 | Features |
| `tests/unit/test_gtzan_v2_trainer_phase5.py` | 1 | GTZAN ML |
| `tests/unit/test_license_parser.py` | 2 | Licenses |
| `tests/unit/test_linear_regression_phase15.py` | 8 | Linear Regression |
| `tests/unit/test_listener_trends.py` | 6 | Listener Privacy |
| `tests/unit/test_localization_vi.py` | 3 | i18n |
| `tests/unit/test_metadata_parser.py` | 3 | Metadata |
| `tests/unit/test_migration_and_global_ui_cleanup.py` | 24 | UI Cleanup |
| `tests/unit/test_ml_benchmark_and_single_label.py` | 7 | ML Benchmark |
| `tests/unit/test_model_accuracy.py` | 6 | ML Accuracy |
| `tests/unit/test_multisource_splits_phase3.py` | 4 | Splits |
| `tests/unit/test_music_similarity.py` | 4 | Similarity |
| `tests/unit/test_notebooks.py` | 9 | Notebooks |
| `tests/unit/test_phase12_migration_and_unified.py` | 5 | Phase 12 Unified |
| `tests/unit/test_phase13_scientific_audit.py` | 6 | Phase 13 Audit |
| `tests/unit/test_release_packaging.py` | 1 | Packaging |
| `tests/unit/test_reporting_and_exports.py` | 3 | Exports |
| `tests/unit/test_research_faq.py` | 4 | Research FAQ |
| `tests/unit/test_research_report_generator.py` | 8 | Reports / PDF |
| `tests/unit/test_stats_clustering_pca.py` | 4 | Clustering / PCA |
| `tests/unit/test_synthetic_separation_phase6.py` | 11 | Synthetic Guard |
| `tests/unit/test_track_uniqueness.py` | 2 | Deduplication |
| `tests/validation/test_pdf_regression_phase8_1.py` | 5 | PDF Validation |
| `tests/validation/test_platform_security_phase8_3.py` | 5 | Security Validation |
| `tests/validation/test_similarity_and_analytics_validation.py` | 3 | Validation |
| `tests/validation/test_statistical_edge_cases_phase8_1.py` | 4 | Stats Edge Cases |
| `tests/validation/test_statistical_independent_validation.py` | 4 | Independent Stats |
| **Total (`44` files)** | **307** | **100% Passed** |

---

## 4. Key Scientific / Functional Checks Run Outside Pytest

1. **GTZAN v2 Regression Pearson Sign Verification (`src/statistical_analysis/linear_regression.py`):** Confirmed `ISS-001`: `mfcc_02_mean -> spectral_centroid_mean` produces `slope = -21.571747` with `pearson_r = +0.9473` in `train_test` mode vs `-0.9401` in `exploratory` mode.
2. **Production Streamlit Cloud Browser Sweep (`https://musicscope-ai.streamlit.app/Overview`):** Confirmed via host-verified telemetry (`BROWSER_HOST_FACTS`) across all 16 live routes (`visited_origins: https://musicscope-ai.streamlit.app`, `blocked_origins: none`, mobile inspection screenshot `final_step_51.png`): `0` uncaught Streamlit exceptions, `0` raw JSON dumps, `MODEL_NOT_PACKAGED` cleanly shown on Page 10 with 3 DSP charts on 440Hz tone, and severe `375x812` mobile overflow (`~862.4px` `iframe` width).
