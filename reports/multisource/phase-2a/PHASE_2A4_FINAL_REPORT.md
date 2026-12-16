# Phase 2A.4 — Final Report

## Executive summary

This read-only audit reviewed checklist evidence, all 19 `HOLD_LICENSE` / `HOLD_PROVENANCE` and 77 `EXCLUDE_INTERNAL` archive entries, MTG-Jamendo count lineage, local dependency-license evidence, bundled UI assets, and release-guard capabilities.

The MTG-Jamendo counts are reconciled for the current hash-identified clean-tags TSV and license CSV. The broader 55,701 raw-metadata population remains documented but not independently recounted. Count reconciliation does not create redistribution permission. The archive still contains all 19 held and 77 internal-only files; project software licensing, third-party notices/assets, and several dataset-derived artifact rights remain unresolved. The current packaging script does not fail closed on those blockers.

## Evidence references

- [Checklist correctness audit](./PHASE_2A4_CHECKLIST_CORRECTNESS_AUDIT.md)
- [Owner decision matrix and 96 held/internal paths](./PHASE_2A4_OWNER_DECISION_MATRIX.md)
- [Dataset count reconciliation](./PHASE_2A4_DATASET_COUNT_RECONCILIATION.md)
- [Third-party license and asset inventory](./PHASE_2A4_THIRD_PARTY_LICENSE_INVENTORY.md)
- [Release guard assessment](./PHASE_2A4_RELEASE_GUARD_ASSESSMENT.md)

## Material findings

1. **Held/internal content:** the existing 273-entry archive includes the 19 held and 77 internal-only entries. They are not approved for distribution.
2. **Counts:** 55,609 clean-tags rows, 55,701 license rows, 36,728 eligible license classifications, 36,664 eligible clean-catalog matches, and 36,367 eligible rows with genre tags are reproducible for current hash-identified inputs. The 297 difference is the non-empty-genre-tag filter. The separate full raw-metadata 55,701 count is not independently verified.
3. **Dataset rights:** MTG metadata is locally documented CC BY-NC-SA 4.0; audio terms are per-item. FMA metadata is documented CC BY 4.0 with separately licensed audio. MagnaTagATune evidence conflicts. No aggregate or internal `ELIGIBLE` label grants permission to redistribute outputs.
4. **Software/dependencies:** no root `LICENSE` and no README software-license statement exist. The owner must decide whether to license project code. The 104-package inventory remains 38 locally evidenced, 66 needing review; the labels are not legal clearance.
5. **UI assets:** source directories contain no standalone external asset files, but installed Streamlit bundles frontend JS, fonts and other static assets whose asset-level notices remain unreviewed.
6. **Disclosure scan:** path-match counts vary across scans and their original patterns were not preserved. Seven provisional candidate files require redacted/manual path review; no matched values are included in these reports.
7. **Packaging guard:** current controls provide some post-build ZIP/CRC/hash checks but lack preflight allowlisting, internal/HOLD blocking, lineage and license/attribution checks, path/content scanning, and fail-closed owner-decision gating.

## Owner decisions required

- Decide the authority and intended scope for licensing project-authored code; approve exact terms/notices or decide not to issue a public code license.
- Obtain artifact-level rights/redistribution decisions for the held dataset-derived artifacts, including required attribution, non-commercial, and ShareAlike treatment.
- Resolve the conflicting MagnaTagATune terms and 230-versus-270 artist count.
- Decide whether any internal-only material is to remain excluded or be separately sanitized and reviewed.
- Resolve the potential local-path matches in candidate files without exposing path values.
- Approve a complete third-party dependency and bundled-asset notice review for the actual distribution form.

## Final integrity

Pre- and post-write checks confirmed the same branch `phase-8-accuracy-reliability` and HEAD `73f7ac27ff444595f909bdb3351f3645da25230a`. The existing worktree had 45 status entries before this phase; post-write status has those entries plus exactly these six new reports (51 entries total). ZIP size remains 1,500,082 bytes and SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`; the checksum-file SHA-256 remains `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243`, and its recorded digest matches the ZIP. No source, tests, datasets, exports, pre-existing reports, ZIP, or checksum file was intentionally changed.

The archive contains 273 entries, zero exact duplicate member names, and zero members with common audio extensions. The current archive SHA-256 matches the checksum text and the archive previously validated with `ZipFile.testzip()`; CRC was not rerun in this phase. The owner matrix was cross-checked against the Phase 2A.3 manifest: all 19 held paths and all 77 unique internal-only paths match. `git diff --check` exited 0; Git emitted only line-ending conversion warnings for pre-existing dirty files. No packaging command was run.

## Verdict

**INCONCLUSIVE — EVIDENCE INSUFFICIENT**

The current archive is not ready for release review. Do not begin Phase 2B on the strength of these reports: the held entries, internal-only entries, owner decisions, artifact rights, software license decision, and bundled asset review remain open. Phase 2A.4 is an audit deliverable only, not a release authorization.
