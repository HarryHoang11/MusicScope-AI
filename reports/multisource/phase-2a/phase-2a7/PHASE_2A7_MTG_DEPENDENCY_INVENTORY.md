# Phase 2A.7 - MTG Dependency Inventory

## Scope

Read-only repository inventory across `src/`, `tests/`, `scripts/`, `notebooks/`, `data/`, `reports/`, `configs/`, `app.py`, and Streamlit pages.

## Summary

The repository has a real multi-dataset adapter layer, but several active runtime surfaces still default to or hardcode MTG-Jamendo. The textual scan found 261 MTG/Jamendo/MTG-ID matches across 49 files, but only a subset represents executable dependency behavior.

## Active runtime dependencies

| Component | Evidence | Classification |
|---|---|---|
| Dataset registry | `src/data/adapters/dataset_registry.py:17-26` registers MTG, Magna, GTZAN and FMA; MTG remains priority 0/primary | ACTIVE_RUNTIME_DEPENDENCY |
| Platform status | `src/config.py:75-142` defines MTG-specific metadata, license, pilot and audio gate fields | ACTIVE_RUNTIME_DEPENDENCY |
| MTG adapter | `src/data/adapters/mtg_adapter.py:25-145` is executable and reads MTG metadata/audio status | ACTIVE_RUNTIME_DEPENDENCY |
| Real feature source | `src/services/analytics_service.py:132-138` only exposes `music_features.parquet` as `MTG_JAMENDO_VERIFIED_PILOT` | ACTIVE_RUNTIME_DEPENDENCY |
| Legacy multilabel training | `src/classification/multilabel.py:200-215` rejects real training unless MTG platform audio status is verified | ACTIVE_TRAINING_DEPENDENCY |
| Real-origin label | `src/classification/multilabel.py:288-293` hardcodes `MTG_JAMENDO_VERIFIED_PILOT` | ACTIVE_TRAINING_DEPENDENCY |
| Page 09 | `pages/09_Model_Evaluation.py:26-60` blocks no-MTG state and labels non-synthetic real runs as MTG pilot | ACTIVE_EVALUATION_DEPENDENCY |
| Page 08 | `pages/08_Genre_Classification.py:20-31,68` describes and invokes MTG-specific real training path | ACTIVE_TRAINING_DEPENDENCY |
| Page 03 | `pages/03_Audio_Features.py:24-31,43` describes real feature extraction as requiring MTG audio | ACTIVE_RUNTIME_DEPENDENCY |
| Pages 01/02 and app | MTG counts and audio gate are the primary overview | ACTIVE_RUNTIME_DEPENDENCY |
| Research reports | `src/services/research_report_generator.py:248-267,421-462` defaults MTG provenance and official commit context | ACTIVE_RUNTIME_DEPENDENCY / RELEASE_DEPENDENCY |
| Reporting status | `src/reporting/generator.py:71` derives platform MTG status | ACTIVE_RUNTIME_DEPENDENCY |

## Training/evaluation distinction

- The generic benchmark `src/classification/benchmark.py:180-220` accepts `dataset_id`, task type and taxonomy and already has dataset-native deduplication.
- The legacy multilabel suite is MTG-coupled because it calls `inspect_platform_status()` and hardcodes the real-origin label.
- GTZAN has a separate `run_dataset_benchmark` integration test and cache path, so it can be exercised as a backup dataset without MTG in a dedicated pipeline.

## Notebook and historical dependencies

| Category | Examples | Classification |
|---|---|---|
| Notebook | `notebooks/01_dataset_exploration.ipynb` | NOTEBOOK_DEPENDENCY |
| Scripts | `scripts/build_notebooks.py` | NOTEBOOK_DEPENDENCY / HISTORICAL_REFERENCE |
| Historical reports | `reports/multisource/**` | HISTORICAL_REFERENCE / DOCUMENTATION_ONLY |
| MTG charts/tables | `outputs/charts/**`, `outputs/tables/**` | RELEASE_DEPENDENCY / HISTORICAL_REFERENCE |
| Split logic | `src/validation/splits.py`, `data/splits/split_audit.json` | ACTIVE_EVALUATION_DEPENDENCY only for MTG-specific official split; not generic pipeline evidence |
| License parser | `src/ingestion/licenses.py` | ACTIVE_TRAINING_DEPENDENCY for MTG catalog filtering |
| MTG channel verification | `src/ingestion/channels.py` | ACTIVE_RUNTIME_DEPENDENCY for MTG status, not required for GTZAN |

## Active dependency conclusion

Counted as distinct active runtime/training/evaluation components: **12** above.

The repository is **PARTIALLY DECOUPLED**: independent adapters, canonical metadata columns and cross-dataset dashboard sections already exist, but default status, real-feature selection, legacy multilabel training and several pages still assume MTG.
