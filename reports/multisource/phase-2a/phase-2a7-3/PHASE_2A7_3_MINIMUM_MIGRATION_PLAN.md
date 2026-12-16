# Phase 2A.7.3 - Minimum Migration Plan

No implementation is authorized by this audit. This is a sequence for a later implementation turn.

## 1. Dataset configuration

- Files: `configs/datasets/datasets_registry.yaml`, `src/config.py`
- Change: make selected dataset explicit and keep MTG in the registry as historical/optional.
- Dependency: dataset selector and provenance manifest.
- Risk: startup or status fields remain MTG-only.
- Tests: registry unknown-ID and selected-dataset tests.
- Rollback: preserve the existing registry and restore selected-dataset default.

## 2. Registry and adapter selection

- Files: `src/data/adapters/dataset_registry.py`, adapter modules
- Change: make registry selection return GTZAN for a technical demo without changing taxonomies.
- Dependency: descriptor, manifest and canonical schema.
- Risk: accidentally equating taxonomy or splitting GTZAN as artist-disjoint.
- Tests: adapter, missing dataset and independent taxonomy tests.
- Rollback: return MTG/GTZAN selection to explicit configuration only.

## 3. Audio and feature resolution

- Files: `src/services/analytics_service.py`, `src/feature_extraction/pipeline.py`, `dashboard/components/page_helpers.py`
- Change: replace hardcoded `music_features.parquet`/MTG origin with `dataset_id -> cache_dir`.
- Dependency: GTZAN cache and validation manifest.
- Risk: stale cache or corrupt track used accidentally.
- Tests: cache hit/miss, corrupt-file, missing-MTG and provenance tests.
- Rollback: disable real backup selection and restore synthetic preview.

## 4. Provenance and origin labels

- Files: `src/i18n/vi.py`, export/report functions, dashboard captions
- Change: label results with dataset ID, archive/source digest and rights status.
- Dependency: exact GTZAN manifest and source hash.
- Risk: synthetic or real data mislabeled.
- Tests: provenance export and synthetic-origin assertions.
- Rollback: keep synthetic warning and dataset-neutral fallback.

## 5. Training pipeline

- Files: `src/classification/multilabel.py`, `src/classification/benchmark.py`
- Change: replace MTG platform gate with explicit selected-dataset verification; keep native labels.
- Dependency: GTZAN adapter catalog, feature cache and split.
- Risk: leaked duplicates/recordings, label/schema mismatch.
- Tests: GTZAN single-label benchmark and duplicate/leak audit.
- Rollback: block real training unless a verified dataset manifest and cache exist.

## 6. Evaluation

- Files: `pages/09_Model_Evaluation.py`, benchmark report exports
- Change: use dataset-specific report and native taxonomy; remove MTG origin string.
- Dependency: benchmark artifact with dataset ID and caveats.
- Risk: cross-dataset metric comparison.
- Tests: report, model artifact and cross-taxonomy tests.
- Rollback: keep evaluation hidden when no verified report exists.

## 7. Dashboard

- Files: sidebar, overview, pages 03, 04, 08, 09, 11-14
- Change: show selected dataset and retain synthetic/real warnings.
- Dependency: selected dataset state.
- Risk: stale MTG copy or wrong origin banner.
- Tests: Streamlit smoke and selected-dataset tests.
- Rollback: fallback to backup overview and synthetic mode.

## 8. Reports and exports

- Files: `src/services/research_report_generator.py`, provenance/export utilities
- Change: parameterize source/dataset and regenerate derived outputs.
- Dependency: replacement dataset evidence and rights.
- Risk: historical MTG claims retained in stale reports.
- Tests: synthetic warning, provenance and cross-format consistency.
- Rollback: preserve historical reports as historical-only.

## GTZAN migration guardrails

- Keep one official local audio snapshot and source hash.
- Exclude corrupt and AppleDouble sidecars.
- Report duplicate recordings and lack of artist IDs.
- Do not describe GTZAN as redistribution-cleared.
- Do not train until test execution proves the pipeline.
