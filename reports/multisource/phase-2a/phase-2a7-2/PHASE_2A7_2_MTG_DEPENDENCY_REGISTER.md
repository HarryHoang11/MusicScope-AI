# Phase 2A.7.2 - MTG Dependency Register

## Scope

This register reconciles the 121 text entries that contain MTG/Jamendo identifiers in the existing archive. A keyword match is not dependency evidence. Every row identifies archive/source state and a conservative class.

## Counts

| Class | Entries |
|---|---:|
| `ACTIVE_RUNTIME_DEPENDENCY` | 15 |
| `ACTIVE_TRAINING_DEPENDENCY` | 3 |
| `ACTIVE_EVALUATION_DEPENDENCY` | 0 |
| `ACTIVE_DASHBOARD_DEPENDENCY` | 9 |
| `DERIVED_FROM_MTG` | 6 |
| `HISTORICAL_REFERENCE` | 84 |
| `DOCUMENTATION_ONLY` | 0 in this conservative run; incorporated into historical/documentation text |
| `STALE_GENERATED_ARTIFACT` | 0 |
| `UNKNOWN` | 4 |
| **Total text entries** | **121** |

The 27 verified active entries are runtime 15, training 3 and dashboard 9. No active evaluation dependency is verified.

## Verified active runtime dependencies

| Archive/source path | Evidence | Downstream effect |
|---|---|---|
| `app.py` | MTG primary status and blocked-audio text in homepage | Runtime/dashboard scope |
| `src/config.py` | MTG pilot paths, official commit and platform status; lines 15-142 | Platform status and data gates |
| `src/data/adapters/dataset_registry.py` | MTG registered as priority 0; lines 17-26 | Dataset selection |
| `src/data/adapters/mtg_adapter.py` | Executable adapter for MTG metadata and blocked audio; lines 25-145 | Adapter and status |
| `src/i18n/vi.py` | MTG origin/status labels | Dashboard labels |
| `src/ingestion/channels.py` | Official MTG distribution verification | MTG acquisition/status only |
| `src/ingestion/licenses.py` | MTG track-license filtering | MTG training eligibility |
| `src/ingestion/metadata.py` | MTG TSV parsing | MTG metadata ingestion |
| `src/listener_analytics/__init__.py` | MTG-related listener reference path | Package presentation |
| `src/listener_analytics/analytics.py` | MTG listener-distribution references | Dashboard analytics |
| `src/reporting/generator.py` | MTG platform status/report context | Report generation |
| `src/services/analytics_service.py` | Single real feature source labeled MTG pilot; lines 132-138 | Real feature loading |
| `src/services/research_faq_content.py` | MTG-specific runtime FAQ content | Dashboard/docs |
| `src/services/research_report_generator.py` | MTG defaults/provenance; lines 248-267, 421-462 | Reports |
| `src/visualization/plotly_charts.py` / `src/visualization/static_charts.py` | MTG-specific chart titles/source strings | Dashboard/export output |

## Verified active training dependencies

| Archive/source path | Evidence | Downstream effect |
|---|---|---|
| `src/classification/multilabel.py` | Lines 200-215 use platform audio status to block real training; line 293 hardcodes MTG origin | Production-real training and origin label |
| `src/preprocessing/dataset_builder.py` | Lines 374-440 build MTG metadata and identify `MTG_JAMENDO_OFFICIAL_METADATA` | Training feature metadata |
| `src/validation/splits.py` | Official split audit implementation | MTG split validation path |

No active evaluation dependency can be verified solely from MTG keyword evidence. The generic benchmark accepts `dataset_id` and native taxonomies, but the legacy multilabel/evaluation pages remain MTG-coupled.

## Active dashboard dependencies

| Archive/source path | Runtime behavior |
|---|---|
| `pages/01_Overview.py` | MTG totals and split/pilot overview |
| `pages/02_Dataset_Explorer.py` | MTG metadata explorer |
| `pages/03_Audio_Features.py` | MTG real-audio warning text |
| `pages/08_Genre_Classification.py` | MTG real-training warning |
| `pages/09_Model_Evaluation.py` | MTG blocked/evaluation labels |
| `pages/11_Research_FAQ.py` | MTG source/rights FAQ |
| `pages/12_Listener_Trends.py` | MTG metadata as listener-distribution reference |
| `pages/13_Music_Similarity.py` | MTG-only real-audio similarity fallback text |
| `pages/14_Research_Reports.py` | MTG default report context |

## Derived MTG artifacts

| Archive/source path | Class |
|---|---|
| `data/manifests/mtg_jamendo_manifest.json` | DERIVED_FROM_MTG |
| `notebooks/01_dataset_exploration.ipynb` | DERIVED_FROM_MTG |
| `outputs/exports/research_provenance.json` | DERIVED_FROM_MTG |
| `outputs/reports/dataset_overview.md` | DERIVED_FROM_MTG |
| `outputs/reports/final_research_report.md` | DERIVED_FROM_MTG |
| `outputs/reports/final_research_report.html` | DERIVED_FROM_MTG |

The six chart/table entries from the broader derived set are also derived, but counted conservatively in the 121 text-only register as binary/artifact entries outside this text count.

MTG-derived binary files:

- `outputs/charts/01_dataset_overview.png`
- `outputs/charts/02_genre_distribution.png`
- `outputs/charts/03_artist_distribution.png`
- `outputs/charts/04_license_distribution.png`
- `outputs/charts/05_tag_frequency.png`
- `outputs/charts/06_multilabel_distribution.png`

## Historical or unknown entries

84 text entries are classified as historical/reference-only. Examples include audit reports, methodology documents, release plans, old output reports, test files preserving MTG fixtures and split tests.

Four entries require more evidence to classify without overstatement:

| Entry | Reason |
|---|---|
| `dashboard/components/backup_datasets.py` | Contains backup-dataset UI; classify implementation code, but review did not establish MTG runtime branch |
| `dashboard/components/sidebar.py` | MTG/backup navigation content, but no direct data read established |
| `data/manifests/audio_channel_probe.json` | Environment/probe metadata |
| `pages/04_Statistical_Analysis.py` | MTG warning text, but missing direct real-audio binding |

All 121 archive paths match current source paths; no ZIP-only MTG entry exists. The `.github/modernize/canvas-musicscope-phase-2a1.json` workflow mismatch is not an MTG dependency, but it is a stale archive entry.

## Complete 121-entry archive coverage

The following list is the exact set of archive text paths containing MTG/Jamendo lexical matches. For every path, executable status is not inferred from the keyword; the classifications above and the evidence paths are authoritative.

### Active runtime

- `app.py`
- `src/config.py`
- `src/data/adapters/dataset_registry.py`
- `src/data/adapters/mtg_adapter.py`
- `src/i18n/vi.py`
- `src/ingestion/channels.py`
- `src/ingestion/licenses.py`
- `src/ingestion/metadata.py`
- `src/listener_analytics/__init__.py`
- `src/listener_analytics/analytics.py`
- `src/reporting/generator.py`
- `src/services/analytics_service.py`
- `src/services/research_faq_content.py`
- `src/services/research_report_generator.py`

### Active training

- `src/classification/multilabel.py`
- `src/preprocessing/dataset_builder.py`
- `src/validation/splits.py`

### Active dashboard

- `pages/01_Overview.py`
- `pages/02_Dataset_Explorer.py`
- `pages/03_Audio_Features.py`
- `pages/08_Genre_Classification.py`
- `pages/09_Model_Evaluation.py`
- `pages/11_Research_FAQ.py`
- `pages/12_Listener_Trends.py`
- `pages/13_Music_Similarity.py`
- `pages/14_Research_Reports.py`

### Derived from MTG

- `data/manifests/mtg_jamendo_manifest.json`
- `notebooks/01_dataset_exploration.ipynb`
- `outputs/exports/research_provenance.json`
- `outputs/reports/dataset_overview.md`
- `outputs/reports/final_research_report.md`
- `outputs/reports/final_research_report.html`

### Historical/reference

- `.gitignore`
- `ACCEPTANCE_CRITERIA.md`
- `BACKUP_DATASET_AUDIT.md`
- `BACKUP_DATASET_IMPLEMENTATION_REPORT.md`
- `configs/datasets/datasets_registry.yaml`
- `configs/project_config.yaml`
- `DATASET_CARD.md`
- `docs/ARCHITECTURE.md`
- `docs/DATA_DICTIONARY.md`
- `docs/DEVELOPER_GUIDE.md`
- `docs/LISTENER_DATA_DICTIONARY.md`
- `docs/LISTENER_TRENDS_METHODOLOGY.md`
- `docs/MODEL_CARD.md`
- `docs/MTG_DATASET_ACCESS_REQUEST.md`
- `docs/MUSIC_SIMILARITY_METHODOLOGY.md`
- `docs/PHASE2_PLAN.md`
- `docs/RESEARCH_FAQ.md`
- `docs/RESEARCH_METHODOLOGY.md`
- `docs/RESEARCH_REPORT_GENERATOR.md`
- `docs/USER_GUIDE.md`
- `docs/VIETNAMESE_GLOSSARY.md`
- `ML_DESIGN.md`
- `notebooks/02_audio_feature_analysis.ipynb`
- `notebooks/03_statistical_analysis.ipynb`
- `notebooks/04_clustering_and_pca.ipynb`
- `notebooks/05_genre_classification.ipynb`
- `outputs/reports/clustering_report.md`
- `outputs/reports/exploratory_analysis.md`
- `outputs/reports/pca_report.md`
- `outputs/reports/statistical_analysis.md`
- `PROJECT_SPEC.md`
- `README.md`
- `reports/audio_validation.md`
- `reports/MASTER_IMPLEMENTATION_BASELINE.md`
- `reports/MASTER_IMPLEMENTATION_FINAL_REPORT.md`
- `reports/metadata_audit.md`
- `reports/multisource/ARCHITECTURE_PROPOSAL.md`
- `reports/multisource/IMPLEMENTATION_ROADMAP.md`
- `reports/multisource/LICENSE_MATRIX.md`
- `reports/multisource/phase-2a/PHASE_2A1_REMEDIATION_REPORT.md`
- `reports/multisource/phase-2a/PHASE_2A_INDEPENDENT_REVIEW.md`
- `reports/multisource/PHASE_0_AUDIT.md`
- `reports/multisource/PHASE_2A_BASELINE.md`
- `reports/multisource/RISK_REGISTER.md`
- `reports/multisource/SOURCE_AVAILABILITY_MATRIX.md`
- `reports/multisource/STORAGE_ESTIMATES.md`
- `reports/PHASE2_1_FINAL_REPORT.md`
- `reports/PHASE2_2_FINAL_REPORT.md`
- `reports/PHASE2_FINAL_REPORT.md`
- `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.json`
- `reports/PHASE3_RELEASE_INTEGRATION_AUDIT.md`
- `reports/PHASE5_VISUAL_QA_AUDIT.json`
- `reports/PHASE5_VISUAL_QA_AUDIT.md`
- `reports/PHASE6_LISTENER_TRENDS_AUDIT.json`
- `reports/PHASE6_LISTENER_TRENDS_AUDIT.md`
- `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.md`
- `reports/PHASE8_1_ENVIRONMENT_ACCESSIBILITY_AUDIT.json`
- `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.json`
- `reports/PHASE8_3_PLATFORM_COMPATIBILITY_SECURITY_AUDIT.md`
- `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.json`
- `reports/PHASE8_4_EXPLICIT_STAGING_AUDIT.md`
- `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.json`
- `reports/PHASE8_5_FINAL_RELEASE_GATE_AUDIT.md`
- `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.json`
- `reports/PHASE8_6_CROSS_PLATFORM_VALIDATION.md`
- `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json`
- `reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md`
- `reports/pilot_integrity_audit.md`
- `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json`
- `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md`
- `reports/VIETNAMIZATION_AUDIT.json`
- `reports/VIETNAMIZATION_AUDIT.md`
- `RESEARCH_PLAN.md`
- `scripts/build_notebooks.py`
- `tests/leakage/test_split_leakage.py`
- `tests/unit/test_archive_pilot.py`
- `tests/unit/test_audio_manifest.py`
- `tests/unit/test_dataset_adapters.py`
- `tests/unit/test_license_parser.py`
- `tests/unit/test_metadata_parser.py`
- `tests/unit/test_release_packaging.py`
- `tests/unit/test_reporting_and_exports.py`
- `tests/unit/test_research_faq.py`
- `tests/unit/test_track_uniqueness.py`

### Unknown

- `dashboard/components/backup_datasets.py`
- `dashboard/components/sidebar.py`
- `data/manifests/audio_channel_probe.json`
- `pages/04_Statistical_Analysis.py`
