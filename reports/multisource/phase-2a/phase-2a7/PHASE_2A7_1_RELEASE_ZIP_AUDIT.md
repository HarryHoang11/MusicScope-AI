# Phase 2A.7.1 - Release ZIP MTG Dependency Audit

## 1. Baseline integrity

| Check | Result |
|---|---|
| Branch | `phase-8-accuracy-reliability` |
| HEAD | `73f7ac27ff444595f909bdb3351f3645da25230a` |
| ZIP size | 1,500,082 bytes |
| ZIP SHA-256 | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` |
| Checksum size | 94 bytes |
| Checksum SHA-256 | `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243` |
| Checksum content | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d  MusicScope_AI_Complete.zip` |
| Staged changes | 0 |

The checksum line matches the ZIP SHA-256. No archive or checksum modification was performed.

## 2. Archive inventory

The existing ZIP was opened with `System.IO.Compression.ZipFile` and read in place.

| Metric | Result |
|---|---|
| Entry count | 273 |
| Compressed-byte sum | 1,460,582 |
| Uncompressed-byte sum | 2,801,128 |
| Directory entries | 0 |
| CRC/read failures | 0 |
| Duplicate archive paths | 0 |
| Case-insensitive path collisions | 0 |
| Path-traversal or absolute entries | 0 |
| Symlink entries | 0 |
| Entries without a current source file | 0 |
| Raw-byte-equal entries versus current source | 272 |
| Raw-byte-different entries versus current source | 1 |

The only archive/current-source byte mismatch is `.github/modernize/canvas-musicscope-phase-2a1.json`:

- Archive: `e16a7c138e6965430684b3b3c3d0774766d82b0333ae0c5b5a0e49124b4f8806`
- Current worktree: `4d86ccd165b17d29bb972fc888bed22f2403891d089af618f61572ba37fb93a`

This is an internal stale-workflow mismatch, not a change made during this audit.

## 3. MTG dependency inventory

A redacted text scan found MTG/Jamendo identifiers in 121 archive text entries, with 705 lexical matches. This includes documentation and historical references; it does not establish that all matches are executable dependencies.

### ACTIVE_RUNTIME_DEPENDENCY

- `src/config.py`
- `src/data/adapters/mtg_adapter.py`
- `src/services/analytics_service.py`
- `src/classification/multilabel.py`
- `src/reporting/generator.py`
- `src/services/research_report_generator.py`
- `src/services/research_faq_content.py`
- `src/i18n/vi.py`
- `src/ingestion/archive_pilot.py`
- `src/ingestion/channels.py`
- `src/ingestion/licenses.py`
- `src/ingestion/metadata.py`
- `src/preprocessing/dataset_builder.py`
- `app.py`
- `pages/01_Overview.py`
- `pages/02_Dataset_Explorer.py`
- `pages/03_Audio_Features.py`
- `pages/08_Genre_Classification.py`
- `pages/09_Model_Evaluation.py`
- `pages/11_Research_FAQ.py`
- `pages/13_Music_Similarity.py`
- `pages/14_Research_Reports.py`

### ACTIVE_DATA_DEPENDENCY

- `data/manifests/mtg_jamendo_manifest.json`
- `configs/datasets/datasets_registry.yaml`
- `data/splits/split_audit.json`
- `src/validation/splits.py`
- `outputs/exports/research_provenance.json`
- MTG license/metadata references in `reports/license_audit.md`
- MTG-specific cached or sample tables under `outputs/tables/`

The ZIP also contains a generic backup adapter layer for GTZAN, FMA and MagnaTagATune. That decouples some source architecture, but it does not remove MTG assumptions from the files listed above.

### DERIVED_ARTIFACT

- `notebooks/01_dataset_exploration.ipynb`
- `outputs/charts/01_dataset_overview.png`
- `outputs/charts/02_genre_distribution.png`
- `outputs/charts/03_artist_distribution.png`
- `outputs/charts/04_license_distribution.png`
- `outputs/charts/05_tag_frequency.png`
- `outputs/charts/06_multilabel_distribution.png`
- `outputs/reports/dataset_overview.md`
- `outputs/reports/final_research_report.md`
- `outputs/reports/final_research_report.html`
- `outputs/tables/verified_license_distribution.csv`
- `outputs/tables/verified_top_genres.csv`
- `outputs/tables/verified_top_instruments.csv`
- `outputs/tables/verified_top_moodthemes.csv`

### HISTORICAL_REFERENCE AND DOCUMENTATION_ONLY

- Phase 2 reports and scientific/release audits.
- MTG methodology, FAQ and provenance material.
- Archive-readiness, license, access-request and research-plan documents.
- Test and script references that preserve historical metadata/split behavior.

These entries are not evidence of active MTG audio use, but they remain repository and release-history dependencies.

## 4. Licensing and provenance disposition

The latest available full per-entry disposition table reconciles every one of the 273 ZIP entries:

| Disposition | Count |
|---|---:|
| `PUBLIC_RELEASE` | 165 |
| `PUBLIC_RELEASE_WITH_ATTRIBUTION` | 12 |
| `INTERNAL_ONLY` | 77 |
| `HOLD ? INSUFFICIENT EVIDENCE` | 19 |

No archive entry is promoted to public by this audit.

### HOLD_LICENSE

- `data/manifests/mtg_jamendo_manifest.json`
- `data/manifests/magnatagatune_manifest.json`
- `data/manifests/fma_small_manifest.json`

### HOLD_PROVENANCE

- `data/splits/split_audit.json`
- `notebooks/01_dataset_exploration.ipynb`
- Six MTG-derived charts.
- `outputs/exports/research_provenance.json`
- Three generated research reports.
- Four derived CSV tables.

The table has no `HOLD_SECURITY` or validated `HOLD_OWNER_DECISION` entries. The current owner-disposition ledger preserves them as pending HOLD/INTERNAL dispositions rather than making that classification.

### Software license

No root `LICENSE` entry exists in the ZIP. README and `pyproject.toml` contain no clear software-license grant in the archive. The project software license remains unresolved.

The dependency lock and requirements files are present, but the ZIP does not establish package notice/source obligations or compatibility.

## 5. Internal-only and security findings

The archive contains 77 `INTERNAL_ONLY` entries. By category:

- 1 local environment disclosure.
- 1 development-workflow metadata file.
- 9 backup/planning/project-guidance documents.
- 5 unverified generated reports.
- 61 internal audit/release-workflow reports.

The ZIP path disclosure scan already used by Phase 2A.6 found 201 redacted path/category locations, including 32 user-profile components in four internal reports. It found no credential/token pattern under the documented lexical scan.

Direct structural verification found:

- No duplicate paths.
- No case collisions.
- No path traversal or absolute-entry names.
- No symlinks.
- No CRC/read failure.
- No credential values or actual secrets reproduced in this report.

These findings do not mean every internal file is safe for publication. The internal entries remain excluded.

## 6. Migration readiness

### Independent of MTG

- Adapter interfaces and canonical metadata columns.
- GTZAN, FMA and Magna adapter implementations.
- Generic feature extraction and benchmark code.
- Synthetic data and provenance sidecars.
- Many application, test, configuration and generic documentation files.

### Obsolete or must be updated after migration

- `app.py` MTG-specific overview and audio-gate text.
- `pages/01_Overview.py`, `pages/02_Dataset_Explorer.py`, `pages/03_Audio_Features.py`, `pages/08_Genre_Classification.py`, `pages/09_Model_Evaluation.py`, `pages/11_Research_FAQ.py`, `pages/13_Music_Similarity.py`, `pages/14_Research_Reports.py`.
- `src/config.py`, `src/services/analytics_service.py`, `src/classification/multilabel.py`, `src/i18n/vi.py`, and `src/services/research_report_generator.py`.
- MTG-specific real-origin strings and data-status labels.
- Current release claims that say real MTG audio is the only real-data path.

### Historical and should remain outside public release

- 77 INTERNAL_ONLY entries.
- 19 HOLD entries.
- MTG split-audit and derived research artifacts until rights/provenance close.
- Existing release/audit reports that record internal operational or environment details.

### Files requiring regeneration

- MTG-derived charts and tables.
- Notebook 01.
- `outputs/exports/research_provenance.json`.
- Dataset overview, final research markdown/HTML and other MTG-derived reports.
- Dashboard summaries and feature/evaluation exports after a replacement dataset is selected.
- License charts that aggregate NC/SA/ND terms.

## 7. Release blockers

1. 19 HOLD entries remain unresolved and are not approved for public release.
2. 77 INTERNAL_ONLY entries remain in the archive and must be removed or separately approved.
3. MTG rights and provenance are unresolved for artifact-level redistribution.
4. No project software license or software-license decision is present.
5. Dependency/license clearance is incomplete.
6. Cross-split duplicate-hash provenance remains unresolved.
7. The archive includes stale MTG-only runtime labels and audio-gate claims.
8. The archive/workflow mismatch is independent of package integrity and remains held internally.
9. A fail-closed sanitized release package has not been verified.

## 8. Phase 2A.7 reconciliation

The Phase 2A.7 reports are source-only; no `reports/multisource/phase-2a/phase-2a7/` entries exist in the ZIP. The existing ZIP therefore does not contain the later Phase 2A.7 migration findings or final verdict.

Dependencies present in source but absent from ZIP:

- No executable MTG runtime dependency was found absent from ZIP; current source and archive generally match.
- The new Phase 2A.7 reports are the only substantial source-only migration evidence absent from the archive.

Dependencies present in ZIP but absent from current source:

- None for archive entries; all 273 entries have a current source path.
- The `.github/modernize/canvas-musicscope-phase-2a1.json` archive copy differs from the current source file and is stale relative to the current worktree.

The ZIP is a mixed multi-dataset snapshot: it includes backup-dataset adapters and GTZAN/FMA/Magna manifests, but also substantial MTG runtime defaults, active MTG license/split logic, derived charts/tables, and unresolved internal reports.

## 9. Final verdict

**MTG-DEPENDENT**

The ZIP is not release-ready and is not MTG-independent. Source architecture has partial backup-dataset support, but the archive still contains active MTG runtime/data dependencies and 19 unresolved held/provenance artifacts. Any migration must produce a new sanitized archive after licensing, provenance, disclosure, software-license and stale-output closure.
