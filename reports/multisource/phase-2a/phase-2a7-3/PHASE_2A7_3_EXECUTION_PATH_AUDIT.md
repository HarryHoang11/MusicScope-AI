# Phase 2A.7.3 - Execution Path Audit

## Streamlit startup

`app.py` executes homepage setup and calls `get_verified_overview_metrics()` plus `render_sidebar()`. Sidebar calls `get_status_snapshot()`, which uses `inspect_platform_status()` in `src/config.py:75-142`. This is MTG-dependent: it reads MTG metadata, license and pilot paths and sets an MTG/block status.

The app also renders `render_backup_datasets_overview()` only on Page 01. Backup UI imports `get_dataset_status_bundle()` and can enumerate GTZAN, FMA and Magna adapters without executing audio extraction.

## Dataset registry selection

`src/data/adapters/dataset_registry.py:17-26` defines all four adapters and names MTG first. `get_adapter()` executes only the selected adapter. This stage is already multi-dataset by code.

## Adapter execution

Static evidence shows:

- GTZAN discovers real WAV/AU files and verifies the archive, corruption and duplicates.
- FMA loads metadata and resolves local MP3 paths if present.
- Magna loads TSV metadata and resolves local MP3 paths if present.
- MTG loads catalog metadata and reports audio-blocked status.

An import probe for all adapters was attempted with the existing `.venv`, but execution exited `3221225781` before Python loaded the modules. Therefore implementation presence is proven, but runtime import success is not.

## Metadata ingestion

- GTZAN: directory discovery plus cached validation and native 10-label genre.
- FMA: MultiIndex `tracks.csv`, `small` subset and official split columns.
- Magna: tab-separated annotations and clip metadata, positive tags and artist ID derivation.
- MTG: TSV/catalog/license parsing and hardcoded eligible filtering.

## Audio feature loading

`src/feature_extraction/pipeline.py:253-323` is dataset-parameterized. It requires `audio_path`, validates files, computes SHA-256 and loads cached features by dataset ID. The generic code is independent.

The legacy `get_feature_dataset_for_page()` in `src/services/analytics_service.py:132-138` is not independent: it looks only for `data/processed/music_features.parquet`, labels it MTG, and otherwise offers synthetic preview.

## Feature cache

Cache lookup is dataset-specific at `data/processed/cache/<dataset_id>/`:

- GTZAN cache files exist locally.
- FMA/Magna caches are absent or not verified in this audit.
- Synthetic fixture is stored separately under `data/synthetic/`.

## Label normalization

`STANDARD_METADATA_COLUMNS` preserves native `target_labels`, `primary_label` and `taxonomy_name`. The benchmark refuses cross-dataset comparison. This stage is dataset-independent, but the legacy multilabel suite still expects MTG-style `genre_tags` and hardcodes MTG origin.

## Training data construction

The generic `run_dataset_benchmark()` accepts `dataset_id`, `task_type`, `taxonomy_name`, feature data and split labels. It is not inherently MTG-dependent.

The legacy `train_and_evaluate_multilabel_suite()` calls `inspect_platform_status()` and blocks real execution unless the MTG audio gate passes. It also requires `genre_tags`, limiting its alternative-dataset compatibility.

No training was run.

## Train/validation/test split

`assign_artist_grouped_splits()` supports artist-disjoint splitting when artist IDs exist and falls back to track-level/stratified splitting.

- GTZAN lacks artist IDs and has duplicate/repeat caveats.
- FMA has artist IDs and official splits.
- Magna has artist IDs and a known-folder-split leak, with artist-grouped logic available.
- MTG uses official split TSV/audit logic.

## Evaluation

The generic benchmark is multi-dataset and includes native taxonomy, split, deduplication and cross-taxonomy caveats. The legacy evaluation page is MTG-coupled by status and origin labels.

No evaluation was run.

## Dashboard rendering

Backup dashboard components already:

- Enumerate all registered adapters.
- Show audio/metadata status.
- Select real cached feature data by dataset ID.
- Exclude MTG from backup model selection.
- Display cross-taxonomy caveats.

The sidebar, overview, statistical, classification and evaluation pages still contain MTG defaults or warning copy.

## Report generation

`src/services/research_report_generator.py` retains MTG default provenance and commit context. Synthetic reports are separately labeled. Generic report code can accept synthetic preview, but real dataset provenance needs migration.

## Execution summary

| Stage | MTG required? | Alternative possible? | Current result |
|---|---|---|---|
| Streamlit startup | Not strictly, but MTG status labels run | Yes | Mixed; sidebar hardcodes MTG |
| Registry | No | Yes | Four adapters registered |
| Adapter | No | Yes | Implemented; runtime import unverified |
| Metadata | Dataset-specific | Yes | GTZAN local, FMA metadata, Magna metadata |
| Feature audio/cache | Legacy page: yes; generic pipeline: no | Yes | GTZAN cache exists |
| Label normalization | No | Yes | Native taxonomy preserved |
| Training | Legacy: yes; generic: no | Yes, by benchmark | Not executed |
| Split | Dataset-specific | Yes | GTZAN lacks artist IDs |
| Evaluation | Generic: no; legacy: yes | Yes | Not executed |
| Dashboard | Some pages | Yes | Backup UI partially complete |
| Reports | Legacy defaults | Yes | MTG provenance defaults remain |
