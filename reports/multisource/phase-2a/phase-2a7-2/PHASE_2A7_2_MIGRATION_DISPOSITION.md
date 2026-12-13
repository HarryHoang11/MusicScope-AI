# Phase 2A.7.2 - Migration Disposition

## Disposition policy

No migration action was executed. Each item is a recommended read-only disposition.

## MTG-related archive disposition

| Archive area | Recommended action | Evidence |
|---|---|---|
| `src/data/adapters/mtg_adapter.py` | `KEEP_HISTORICAL` initially; `REPLACE_RUNTIME_DEPENDENCY` in selected real-data entry points | Executable adapter but no local verified audio |
| `src/config.py` platform status | `REPLACE_RUNTIME_DEPENDENCY` | Lines 75-142 hardcode MTG paths/status |
| `src/classification/multilabel.py` | `REPLACE_RUNTIME_DEPENDENCY` | Lines 200-215 block on MTG status |
| `src/services/analytics_service.py` | `REPLACE_RUNTIME_DEPENDENCY` | Hardcoded real feature source label |
| Pages 01-03, 08-09, 11-14 | `REPLACE_RUNTIME_DEPENDENCY` | MTG defaults/warnings dominate real-data state |
| `src/services/research_report_generator.py` | `REPLACE_RUNTIME_DEPENDENCY` | MTG default provenance and commit |
| `src/validation/splits.py` | `KEEP_HISTORICAL`; use replacement split adapter when moving dataset | Generic implementation plus official MTG audit usage |
| `data/manifests/mtg_jamendo_manifest.json` | `REQUIRE_PROVENANCE_REVIEW` | Rights/lineage unresolved |
| `data/splits/split_audit.json` | `REQUIRE_PROVENANCE_REVIEW` | Duplicate-hash and source-map evidence unresolved |
| Notebook 01 | `REGENERATE_FROM_REPLACEMENT_DATASET` or `KEEP_HISTORICAL` | Cached MTG outputs |
| Six MTG charts | `REGENERATE_FROM_REPLACEMENT_DATASET` or `REMOVE_FROM_FUTURE_RELEASE` | MTG-derived held artifacts |
| MTG-derived tables/reports/provenance | `REQUIRE_LICENSE_REVIEW` + `REQUIRE_PROVENANCE_REVIEW` | No complete artifact lineage |
| Synthetic exports and provenance | `NO_CHANGE` while synthetic labels remain explicit | Synthetic, not real evidence |
| Generic backup adapters/tests | `NO_CHANGE`; strengthen tests | Dataset-independent architecture |
| GTZAN adapter/manifest/cache | `NO_CHANGE` for internal technical use; `REQUIRE_LICENSE_REVIEW` for distribution | Local real audio and archive verification |
| FMA and Magna manifests/adapters | `REQUIRE_LICENSE_REVIEW`; keep metadata-only until audio/rights close | FMA/Magna audio and rights status unresolved |
| 77 internal-only entries | `REMOVE_FROM_FUTURE_RELEASE` unless separately authorized | Existing owner classification |
| 19 HOLD entries | `REMOVE_FROM_FUTURE_RELEASE` until evidence/owner decision closes | Existing owner classification |
| Current `.github/modernize/canvas-musicscope-phase-2a1.json` mismatch | `KEEP_HISTORICAL`/`UNKNOWN_PENDING_EVIDENCE` | Archive/current bytes differ |

## Synthetic versus real

Synthetic/demo outputs must remain:

- Isolated by `is_synthetic=true`.
- Explicit in exports and dashboard labels.
- Blocked from production model persistence.
- Never presented as real dataset evaluation.

Real non-MTG data:

- GTZAN is the only verified local real-audio candidate.
- FMA/Magna audio is not verified locally.
- A selected GTZAN run must still record archive/source and known artist-disjoint limitations.

## Files likely requiring regeneration

1. `app.py`
2. `pages/01_Overview.py`
3. `pages/02_Dataset_Explorer.py`
4. `pages/03_Audio_Features.py`
5. `pages/08_Genre_Classification.py`
6. `pages/09_Model_Evaluation.py`
7. `pages/11_Research_FAQ.py`
8. `pages/13_Music_Similarity.py`
9. `pages/14_Research_Reports.py`
10. `src/config.py`
11. `src/services/analytics_service.py`
12. `src/classification/multilabel.py`
13. `src/services/research_report_generator.py`
14. MTG-derived charts/tables and notebook/report outputs.

## Licensing/provenance blockers

- MTG distribution rights and track/audio scope.
- FMA and Magna rights.
- GTZAN academic/no-formal-license status.
- Software license for MusicScope AI.
- Dependency and bundled UI assets.
- 19 HOLD and 77 INTERNAL_ONLY owner dispositions.
- Split-audit input provenance and model-use evidence.
