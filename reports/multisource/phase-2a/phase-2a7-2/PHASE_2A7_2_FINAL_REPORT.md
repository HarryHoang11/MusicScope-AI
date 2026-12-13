# Phase 2A.7.2 - Final Report

## Final verdict

**MTG-DEPENDENCY-MAPPED**

This report maps dependencies; it does not establish MTG independence or release readiness.

## Final answers

### 1. Verified active MTG dependencies

27 entries are verified active across the 121 text-entry register:

- 15 active runtime.
- 3 active training.
- 9 active dashboard.
- 0 active evaluation entries verified solely by this mapping.

Additional data dependencies exist in manifests and stored split logic, but they are represented as active data/derived evidence rather than counted as executable runtime entries.

### 2. Historical references

84 of the 121 text entries are conservatively historical/reference-only.

### 3. MTG-derived artifacts

Six text entries are explicitly derived in the text register. Binary/chart and other derived artifacts include the six MTG charts plus tables, notebook and reports classified by the source ledger.

### 4. Stale ZIP entries

- 272 of 273 source paths match raw bytes.
- 1 differs: `.github/modernize/canvas-musicscope-phase-2a1.json`.
- 0 ZIP-only entries.
- 0 source-only entries.
- 0 missing source paths.

No stale result changes the ZIP SHA-256.

### 5. Runtime components requiring migration

- Platform status and MTG-only paths.
- Legacy real-feature source.
- Legacy real training gate.
- Real-origin labels.
- Dashboard overview/classification/evaluation/report pages.
- MTG report and FAQ defaults.
- MTG license/split ingestion for MTG-specific branches.

### 6. Dataset-independent components

- Canonical `STANDARD_METADATA_COLUMNS`.
- Dataset adapter interface and registry.
- GTZAN, FMA and Magna adapters.
- Generic feature extraction and cache.
- Generic benchmark accepting dataset/taxonomy IDs.
- Backup-dataset service.
- Synthetic isolation and model persistence guard.

### 7. Files requiring regeneration

After a replacement dataset is selected and approved:

- Dashboard/app MTG defaults.
- Real-feature service.
- Legacy classification/evaluation code.
- Report generator and provenance.
- MTG-derived charts, tables, notebook and reports.
- The license distribution chart/table requiring NC/SA/ND correction.

### 8. Remaining licensing/provenance blockers

- MTG, FMA and Magna rights evidence.
- GTZAN academic-only/no-formal-license status.
- Source/artifact lineage for 19 HOLD items.
- 77 INTERNAL_ONLY release exclusions.
- Software license and dependency/asset clearance.
- Split-audit reproduction and model-use evidence.

### 9. Smallest safe migration plan

1. Keep existing adapters and canonical schema.
2. Replace the MTG-only platform gate with explicit selected-dataset verification.
3. Replace real-feature source lookup with dataset/cache resolution.
4. Replace hardcoded real-origin labels with dataset ID + source digest.
5. Migrate the nine dashboard entry surfaces without merging taxonomies.
6. Add missing-MTG, provenance and synthetic-origin tests.
7. Use GTZAN only as an internal technical candidate until rights are decided.
8. Regenerate derived outputs only after owner/license/provenance decisions.

No code or tests were changed.

## Protected validation

- Branch: `phase-8-accuracy-reliability`
- HEAD: `73f7ac27ff444595f909bdb3351f3645da25230a`
- ZIP: 1,500,082 bytes
- ZIP SHA-256: `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`
- Checksum: SHA-256 `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243`, matching ZIP
- Staged changes: 0
- Existing reports: not overwritten
- Only the five requested Phase 2A.7.2 reports were created
- `git diff --check`: passes
