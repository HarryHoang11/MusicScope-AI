# PHASE 2A.3 — Final Report

## Executive summary

Phase 2A.3 produced the requested provenance reconciliation, local third-party package inventory, neutral software-license decision package, proposed release-guard design and a hash/size inventory of the current release archive. No packaging was run, no source or existing artifact was modified, and no release or dataset-rights decision was made.

The five MTG-Jamendo figures are now reproducible and semantically distinguished for the current local, hash-identified inputs. In particular, 36,367 is the 36,664 matched eligible catalog records after applying the adapter's additional non-empty-genre filter; the difference is 297. This resolves count lineage, not distribution rights.

The release is **not ready for release review**: all 19 held items remain held, all 77 internal-only entries remain excluded, project software licensing remains an owner decision, and package/asset license review remains incomplete.

## Baseline and integrity

- Initial branch: `phase-8-accuracy-reliability`.
- Initial HEAD: `73f7ac27ff444595f909bdb3351f3645da25230a`.
- Existing worktree was dirty before this phase; pre-existing modifications were preserved.
- Existing ZIP: `dist/MusicScope_AI_Complete.zip`; baseline SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`.
- Existing checksum file: `dist/MusicScope_AI_SHA256.txt`; its current recorded SHA-256 matches the ZIP. Git continues to mark the checksum file modified as part of the pre-existing dirty worktree; it was not written during this phase.
- Baseline archive inventory: 273 entries; the prior disposition audit reported CRC validation passed, no duplicate paths, and 2,801,128 uncompressed bytes.
- Final verification results are recorded below after the new manifest is generated. The protected ZIP and checksum were only read.

## Phase results

### A — Provenance reconciliation

See [PHASE_2A3_PROVENANCE_RECONCILIATION.md](./PHASE_2A3_PROVENANCE_RECONCILIATION.md). Reproduced 55,609 clean-tags metadata rows, 55,701 unique license records, 36,728 eligible license records, 36,664 eligible records intersecting the clean-tags catalog, and 36,367 records remaining after the non-empty-genre filter. License classification is an internal research/pilot policy and is not artifact-specific redistribution permission.

### B — Third-party inventory

See [PHASE_2A3_THIRD_PARTY_LICENSE_INVENTORY.md](./PHASE_2A3_THIRD_PARTY_LICENSE_INVENTORY.md). Inventoried 104 locked distributions against local installed metadata; 15 declared runtime packages, four optional development packages and 85 lock-only/transitive-or-tooling candidates. Statuses: 38 `VERIFIED` under the narrow local-evidence definition, 66 `NEEDS_REVIEW`, zero `UNKNOWN`. The 38 are not legally cleared. No standalone app UI asset files or external font/script imports were found in the inspected directories; bundled dependency assets/notices still require review.

### C — Software license

See [PHASE_2A3_SOFTWARE_LICENSE_DECISION.md](./PHASE_2A3_SOFTWARE_LICENSE_DECISION.md). No root project `LICENSE` or owner-confirmed license selection was found. The comparison is neutral; selection, scope and notice approval remain `OWNER DECISION REQUIRED`.

### D — Release exclusion manifest

See [PHASE_2A3_RELEASE_EXCLUSION_MANIFEST.json](./PHASE_2A3_RELEASE_EXCLUSION_MANIFEST.json). It records every entry in the existing ZIP with relative path, uncompressed size, SHA-256, source/lineage, provisional classification, rationale, required evidence and approval status. No item is marked `APPROVED_FOR_RELEASE`. Counts and exact archive matching are in final verification below.

### E — Guard design

See [PHASE_2A3_RELEASE_GUARD_DESIGN.md](./PHASE_2A3_RELEASE_GUARD_DESIGN.md). The design specifies read-only `AUDIT_ONLY` and fail-closed `STRICT_RELEASE` modes and the nine requested checks. It is a design only; no packaging code or tests were changed.

## Outstanding blockers and owner decisions

| Blocker | Current status | What is still needed |
|---|---|---|
| 19 dataset-derived `HOLD` entries | OPEN | Artifact-specific source lineage, authoritative license/permission basis, required attribution/ShareAlike/non-commercial treatment, and owner/rights-holder disposition. Aggregation alone is not permission. |
| 77 `INTERNAL_ONLY` entries | EXCLUDE from public candidate | Owner review of internal status and any required sanitization; no internal entry was approved or changed. |
| Project software license | OWNER DECISION REQUIRED | Owner authority, license choice and scope, and approval of the eventual exact license text. |
| 66 dependency distributions needing review | NEEDS_REVIEW | Authoritative license texts and bundled notices reviewed for the exact release dependency tree and distribution form. |
| 38 locally evidenced package licenses | VERIFIED metadata only | Confirm the complete license/notice obligations and compatibility; local metadata is not legal clearance. |
| Dataset, UI asset, documentation and model rights | OPEN / not blanket-cleared | Separate rights evidence for each included content class and any future model/weight or bundled asset. |
| Release guard | DESIGN ONLY | Explicit authorization and a separately scoped implementation/test task before it is relied upon. |

## Final verification

- Branch and HEAD remain `phase-8-accuracy-reliability` / `73f7ac27ff444595f909bdb3351f3645da25230a`.
- ZIP remains 1,500,082 bytes with SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`; the checksum file currently records the same digest and filename.
- The manifest parses as JSON and contains 273 entries with 273 unique relative paths. Its entry paths, uncompressed sizes and SHA-256 hashes match all 273 ZIP entries; no duplicate, rooted or parent-traversal path was found. No entry is approved for release.
- `git diff --check` exited 0. Git emitted only existing LF-to-CRLF working-copy warnings for pre-existing modified files.
- The pre-existing dirty worktree remains, including modifications to source/tests, `scripts/package_release.py`, and `dist/MusicScope_AI_SHA256.txt`; those existing changes were not edited by this phase. The six requested Phase 2A.3 outputs are the only files created by this task.
- No source/test changes, dataset changes, packaging, commit, push, or Phase 2B work occurred. The prior disposition report's CRC validation remains the available CRC evidence; this phase independently recomputed and matched every archive member's SHA-256.

## Release and Phase 2B disposition

**Final Verdict: INCONCLUSIVE — EVIDENCE INSUFFICIENT**

The count discrepancy is resolved for the identified local snapshot, but rights evidence and owner decisions are not. Do not release, package, or treat the project as ready for Phase 2B on the basis of these reports. Phase 2B has not been started.
