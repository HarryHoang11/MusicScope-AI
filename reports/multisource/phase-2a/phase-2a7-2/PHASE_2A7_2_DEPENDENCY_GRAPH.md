# Phase 2A.7.2 - Dependency Graph

## Evidence-based graph

```mermaid
flowchart LR
    DS[Dataset registry] --> IN[Ingestion and adapters]
    MTG[MTG adapter] --> IN
    GT[GTZAN adapter] --> IN
    FMA[FMA adapter] --> IN
    MAG[MagnaTagATune adapter] --> IN
    IN --> CS[Canonical metadata schema]
    CS --> FE[Feature extraction]
    FE --> LN[Dataset-native label handling]
    LN --> SP[Dataset-specific split]
    SP --> TR[Training]
    TR --> EV[Evaluation]
    EV --> DB[Dashboard]
    DB --> EX[Export with provenance]

    LEGACY[Legacy inspect_platform_status MTG gate] --> TR
    MTG --> MTGSP[MTG official split/license logic]
    MTGSP --> SP
    MTG --> MTGPR[MTG origin/provenance label]
    MTGPR --> DB
    MTGPR --> EX
```

## Active entry points

| Entry point | Direct dependency | Downstream consumers | Replacement | Complexity | Regression risk |
|---|---|---|---|---|---|
| `src/config.py:75-142` | `inspect_platform_status()` reads MTG metadata/audio/pilot state | MTG adapter, legacy training, pages 08/09 | Return dataset verification object selected by dataset ID | Medium | High |
| `src/data/adapters/mtg_adapter.py:25-145` | MTG metadata and license catalog | Adapter registry/status/report | Keep; do not make primary | Low | Low |
| `src/classification/multilabel.py:200-215` | Platform status MTG audio gate | Legacy real training | Accept explicit verified dataset manifest | Medium | High |
| `src/classification/multilabel.py:288-293` | Hardcoded real-origin string | Evaluation/export/dashboard | Use provenance with dataset ID/source digest | Low | Medium |
| `src/services/analytics_service.py:132-138` | `music_features.parquet` labeled MTG | Real feature pages | Resolve cache by selected adapter/dataset ID | Medium | Medium |
| `pages/08_Genre_Classification.py:20-68` | MTG warning plus legacy `genre_tags` suite | Classification UI | Pass selected canonical dataset frame | Medium | Medium |
| `pages/09_Model_Evaluation.py:26-60` | MTG status/error/real-origin label | Evaluation UI/export | Dataset-neutral status and provenance | Medium | Medium |
| `src/services/research_report_generator.py:248-267,421-462` | MTG default provenance and commit | Reports/charts/HTML/PDF | Dataset parameter and explicit source lineage | Medium | Medium |
| `src/services/research_faq_content.py` | MTG reference data | FAQ | Keep historical MTG section; make it dataset-neutral/selected | Low-Medium | Low |
| `pages/11_Research_FAQ.py` | MTG FAQ and counters | Dashboard | Add selected-dataset section | Low | Low |

## Components already independent

- `src/data/adapters/base_adapter.py` canonical metadata contract.
- `src/data/adapters/dataset_registry.py` contains independent adapters.
- `src/data/adapters/gtzan_adapter.py` has local real audio and cache support.
- `src/data/adapters/fma_adapter.py` metadata and no-local-audio behavior.
- `src/data/adapters/magnatagatune_adapter.py` metadata and artist-disjoint logic.
- `src/classification/benchmark.py` accepts `dataset_id`, task type and taxonomy.
- `src/feature_extraction/pipeline.py` and cache lookup support dataset IDs.
- `src/services/backup_dataset_service.py` loads caches and reports by dataset ID.
- Synthetic-fixture paths are explicitly labeled and blocked from verified model persistence.

## Required replacement

The smallest safe dependency cut is:

1. Replace the MTG-only legacy real-audio gate with explicit dataset manifest verification.
2. Replace `MTG_JAMENDO_VERIFIED_PILOT` with `dataset_id + source digest + snapshot status`.
3. Route real feature selection through `dataset_id -> adapter/cache`.
4. Display selected dataset on classification/evaluation/report/export surfaces.
5. Keep GTZAN as a technical demo candidate without claiming formal redistribution rights.

No adapter or label unification is needed. Keep native taxonomies separate.
