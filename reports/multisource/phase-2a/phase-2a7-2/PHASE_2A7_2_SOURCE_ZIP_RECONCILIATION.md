# Phase 2A.7.2 - Source-ZIP Reconciliation

## Baseline

| Check | Result |
|---|---|
| Branch | `phase-8-accuracy-reliability` |
| HEAD | `73f7ac27ff444595f909bdb3351f3645da25230a` |
| ZIP | 1,500,082 bytes |
| ZIP SHA-256 | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` |
| Checksum SHA-256 | `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243` |
| Staged changes | 0 |
| Initial status count | 83 |

## 273-entry reconciliation

All 273 ZIP entries were checked against the corresponding current repository path using raw SHA-256-equivalent byte comparison.

| Reconciliation class | Count | Interpretation |
|---|---:|---|
| `SOURCE_IDENTICAL` | 272 | Raw bytes match the current source |
| `SOURCE_DIFFERENT` | 1 | Current source bytes differ from archive bytes |
| `ZIP_ONLY` | 0 | No archive entry lacks a current source path |
| `SOURCE_ONLY` | 0 | Not a ZIP-entry reconciliation category for this inventory |
| `GENERATED_STALE` | 0 | No generated output currently differs except workflow metadata |
| `HISTORICAL_ARCHIVE` | 273 | Every entry belongs to the historical ZIP snapshot context |
| `UNKNOWN` | 0 | The existence, source match, and path state are known for every entry |

The sole difference is:

| Archive path | Archive SHA-256 | Current SHA-256 | Class |
|---|---|---|---|
| `.github/modernize/canvas-musicscope-phase-2a1.json` | `e16a7c138e6965430684b3b3c3d0774766d82b0333ae0c5b5a0e49124b4f8806` | `4d86ccd165b17d29bb972fc888bed22f2403891d089af618f61572ba37fb93a` | `SOURCE_DIFFERENT` |

No file was extracted or recreated. The archive contains 273 entries; no entry is a path-traversal or symlink case.

## Reconciliation by release content

| Area | Reconciliation result | Disposition implication |
|---|---|---|
| Application/source/tests/configuration | 272 entries match current source except one workflow JSON | Source and archive share identity for nearly the complete package |
| MTG manifests/metadata | Source identical | Rights and provenance remain unresolved |
| MTG-derived charts/tables/notebooks | Source identical | 19 HOLD_PROVENANCE / HOLD_LICENSE candidates remain excluded pending evidence |
| Synthetic exports | Source identical | Preserve synthetic labels; never treat as real-data evidence |
| Internal reports/workflow metadata | Source identical except workflow JSON | Remain `INTERNAL_ONLY` |
| Archive package itself | Protected ZIP unchanged | Rebuilding is not evidence closure |

## Latest disposition reconciliation

The latest Phase 2A.5 owner ledger contains exactly 96 rows:

- 19 HOLD.
- 77 INTERNAL_ONLY.
- 0 eligible release entries in those classifications.

All 96 ledger paths are present in the 273-entry ZIP. No missing or duplicate ledger path was found. The expanded Phase 2A.6 ledger preserves this classification.

## Archive/stale findings

- No ZIP-only entries.
- No missing source paths.
- One stale source/workflow mismatch.
- One historical archive context for the complete 273-entry package.
- Phase 2A.7 reports and Phase 2A.7.1 audit are absent from the ZIP because they are created after its snapshot.

## Provenance

- Release ZIP: `dist/MusicScope_AI_Complete.zip`
- ZIP identity: SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`
- Owner ledger: `reports/multisource/phase-2a/phase-2a5/PHASE_2A5_OWNER_DISPOSITION.md`
- Expanded ledger: `reports/multisource/phase-2a/phase-2a6/PHASE_2A6_OWNER_DISPOSITION_LEDGER_EXPANDED.md`
- ZIP audit: `reports/multisource/phase-2a/phase-2a7/PHASE_2A7_1_RELEASE_ZIP_AUDIT.md`
