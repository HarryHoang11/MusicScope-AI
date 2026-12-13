# Phase 2A.6 — Expanded Final Report

## Overall verdict

**NO-GO**

The project has no unresolved critical rights/owner decision that can be converted into approval by report completion. Known release blockers remain in dataset rights, software/dependency/assets, scientific integrity, 96-row disposition, and disclosure.

## Release dimension summary

| Dimension | Status | Summary |
|---|---|---|
| Research readiness | PARTIALLY READY | MTG count stages and several local evidence artifacts are reproducible, but rights/provenance and split/audit closure remain open |
| Scientific validity | NOT CLOSED | Stored split audit findings are not reproducible with local inputs; model/evaluation contamination is unestablished |
| Source-code redistribution rights | PENDING_OWNER_DECISION | No root license or clear README software-license grant |
| Dataset redistribution rights | UNRESOLVED | MTG/FMA/Magna rights and artifact-level permissions are not established |
| Derived-artifact redistribution rights | UNRESOLVED | 19 HOLD items remain release-ineligible |
| Dependency/UI asset rights | UNRESOLVED | 66 package reviews remain unresolved; Streamlit/bundled assets are not cleared |
| Release-package readiness | NO-GO | 19 HOLD plus 77 INTERNAL_ONLY entries block release; disclosure scope remains pending |

## Dataset findings

- MTG clean-tags 55,609; license CSV 55,701; project eligible 36,728; eligible catalog intersection 36,664; genre-tagged 36,367.
- The 297 difference is explained locally as eligible catalog intersections without genre tags.
- The 64 difference is eligible license IDs outside the clean-tags catalog.
- MTG, FMA and Magna rights evidence remains artifact-level UNRESOLVED.
- Magna local rights statements conflict and artist counts conflict at 230 versus 270.

See `PHASE_2A6_DATASET_RIGHTS_REVIEW_EXPANDED.md`.

## Dependency and asset findings

- 104 locked packages inventoried.
- Narrow prior `VERIFIED`: 38.
- `NEEDS_REVIEW`: 66.
- `UNKNOWN`: 0.
- 85 lock-only packages have unresolved parent relationships.
- 66 package review items remain unresolved for legal/distribution clearance.
- Streamlit 1.67.0 and other bundled assets remain unresolved; the current evidence is not compatibility or legal clearance.
- Project software license is pending owner decision.

See `PHASE_2A6_DEPENDENCY_ASSET_REVIEW_EXPANDED.md`.

## Scientific-integrity findings

- Stored audit reports 25 cross-split duplicate-hash groups affecting 62 IDs overall and 25 groups affecting 60 IDs in the genre subset.
- Original split TSV and checksum-map inputs needed for reproduction are missing from `data/splits/`.
- There is no evidence that affected IDs were used in model training/evaluation.
- The result is `UNRESOLVED — INPUT EVIDENCE MISSING`; no model leakage is claimed.
- The license chart collapses NC/SA/ND terms and remains held.

See `PHASE_2A6_SCIENTIFIC_INTEGRITY_REVIEW_EXPANDED.md`.

## Disclosure findings

- Historical 36/49/55 path-like counts are not reconciled because original regexes/file lists or scope records are missing.
- The seven-file v1.0 scan found no matches under its narrow path/credential rule.
- The full archive scan found 201 redacted path/category locations, including 129 Windows absolute paths, 39 Windows file URIs, 32 user-profile components, and one POSIX path.
- No credential/token pattern match was found under the documented lexical scan categories.
- The full archive is not disclosure-cleared by a seven-file scan.

See `PHASE_2A6_DISCLOSURE_REVIEW_EXPANDED.md`.

## Owner decisions

All nine decisions are `PENDING_OWNER_DECISION`:

1. MTG redistribution rights.
2. FMA redistribution rights.
3. MagnaTagATune rights/count.
4. MusicScope AI source-code license.
5. Dependency distribution clearance.
6. Bundled frontend asset clearance.
7. Derived research artifact redistribution.
8. Cross-split duplicate-hash disposition.
9. Release scope and disclosure approval.

See `PHASE_2A6_OWNER_DECISION_REGISTER_EXPANDED.md`.

## 96-row ledger reconciliation

- 19 HOLD entries: not promoted, all pending.
- 77 INTERNAL_ONLY entries: remain excluded, all pending.
- Original and expanded ledger paths are reconciled with no missing or duplicate paths found.
- 96/96 current archive identities are not release approvals.
- The archive manifest hash mismatch for the one workflow item is preserved and separate from approval.

See `PHASE_2A6_OWNER_DISPOSITION_LEDGER_EXPANDED.md`.

## Artifact integrity

- Branch: `phase-8-accuracy-reliability`
- HEAD: `73f7ac27ff444595f909bdb3351f3645da25230a`
- ZIP: 1,500,082 bytes
- ZIP SHA-256: `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`
- Checksum file: 94 bytes
- Checksum SHA-256: `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243`
- Checksum content matches ZIP digest.

The existing Phase 2A.6 baseline/conflict reports and existing owner register/final report remain protected inputs.

## Remaining blockers

1. Authoritative MTG, FMA and Magna redistribution evidence.
2. Complete derived-artifact lineage and 19 HOLD dispositions.
3. Source-code license decision.
4. Dependency and bundled UI asset clearance for 66 review items.
5. Split-audit input recovery and model/evaluation use evidence.
6. License-chart correction or disposition.
7. Disclosure-policy and 77 INTERNAL_ONLY dispositions.
8. Nine owner decisions.

## Phase 2B

**Phase 2B remains BLOCKED.**
