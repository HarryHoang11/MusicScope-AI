# Phase 2A.5 — Dependency and Bundled-Asset Review

## Scope

This read-only review reconciles the 104-package Phase 2A.3 inventory with the current lock, declarations and locally available environment evidence. No packages were installed, removed or updated; no network metadata was queried. Package declarations and local license files are evidence of package-level statements, not legal clearance, compatibility conclusions or permission for the application’s datasets and outputs.

## Inventory status

| Item | Observed evidence | Assessment |
|---|---|---|
| `requirements-lock.txt` | 104 pinned package records; SHA-256 `e0663882c051eb9a31f937b505ef4f2f51ed3560799b0b3a9894601383ffaba2` | Local lock inventory count verified |
| Direct runtime declarations | 15 in `requirements.txt`; SHA-256 `f1f12dafd2bd75c5038c184d4741b666d6f0c0533a7b8d8cb5c95a94b9dde1e4` | Direct package set; does not encode complete transitive relationships |
| Optional development declarations | Four (`pytest`, `nbformat`, `nbconvert`, `ipykernel`) in `pyproject.toml`; SHA-256 `5ddd2282f7b6ea342d74493522ada5d42a4bb6f68c532163091557a02211273f` | Development/test tooling, distinct from runtime declarations |
| Previously categorized lock-only entries | 85 | Dependency parent/tooling relationship is not recorded by the freeze file; do not infer a parent |
| Prior local evidence classification | 38 `VERIFIED`, 66 `NEEDS_REVIEW`, 0 `UNKNOWN` under Phase 2A.3’s narrow rule | These are evidence-bundling labels only. The 66 remain open; the 38 are not license/compatibility clearance. |
| Existing virtual environment | 105 `.dist-info` directories: the 104 locked names/version matches plus `pip` | The environment’s metadata corroborates installed versions only; it is not the release bundle or a complete license inventory. |

The per-package 104-row source inventory, including version, declared license text, role, local evidence and prior status, is [Phase 2A.3 Third-Party License Inventory](../PHASE_2A3_THIRD_PARTY_LICENSE_INVENTORY.md). No row was promoted to legal clearance in this review.

## Priority package evidence

| Package | Locked version | Locally declared license evidence | Local notice evidence | Status / remaining action |
|---|---:|---|---|---|
| `soxr` | 1.1.0 | `LGPL-2.1-or-later` | Four license/notice files in installed dist-info | NEEDS_REVIEW: determine exact shipped/binary form, modifications, relinking and source/notice obligations; do not infer compatibility |
| `certifi` | 2026.11.20 | `MPL-2.0` | One license file in installed dist-info | NEEDS_REVIEW: inspect exact applicable notice/source obligations and confirm the release carries required material |
| `numpy` | 2.5.5 | `BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0` | 17 license/notice files | NEEDS_REVIEW: map compound expression and included materials to files and distribution |
| `llvmlite` | 0.50.0 | `BSD-2-Clause AND Apache-2.0 WITH LLVM-exception` | Two license/notice files | NEEDS_REVIEW: preserve and review each applicable notice and exception for the actual distribution |
| `packaging` | 26.4 | `Apache-2.0 OR BSD-2-Clause` | Three license/notice files | NEEDS_REVIEW: resolve applicable alternative and notices in context; do not treat `OR` as automatic clearance |
| Streamlit | 1.67.0 installed | Package metadata declares `Apache-2.0` | No standalone license file found in inspected dist-info location; local third-party guidance exists | NEEDS_REVIEW: obtain complete package and bundled-component notices for exact release artifact |

The package/NOTICE records above are local observations, not an exhaustive audit of the full dependency tree. An SPDX expression alone does not establish which files are covered or that notices have been met.

## Transitive dependency and frontend assets

- The lock/freeze records versions but not parent edges; 85 lock-only packages therefore remain `UNRESOLVED` as to exact direct/transitive/tooling parent. Do not assign parents by package-name intuition.
- Source-directory review found no standalone external logo, image, font, JavaScript or CSS assets in the inspected app directories, and no external font/script import in the reviewed pages. This does not clear dependency-bundled assets.
- The installed Streamlit static bundle contains 317 `.js`, 26 `.woff2`, 10 `.png`, and 3 `.css` files, plus other asset types. This is a count of local installed files, not a file-by-file upstream attribution/license review.
- No complete component-level provenance/notice mapping for Streamlit’s frontend bundle or fonts/icons/native materials bundled by other dependencies was established.
- The six packaged charts are dataset-derived artifacts and remain individually `HOLD_PROVENANCE`; application dependency licensing does not clear them.

## Required closure

1. Reconstruct the exact dependency graph from a trusted lock format or build evidence without guessing parentage.
2. Review every locally flagged `NEEDS_REVIEW` entry against exact package license and notice files for the intended distribution; retain required materials.
3. Resolve compound expressions and version-specific license/NOTICE materials, especially `soxr`, `certifi`, NumPy, `llvmlite` and `packaging`.
4. Produce an asset-level inventory for Streamlit and other bundled frontend/native assets, bound to the exact release build.
5. Have the project owner and qualified reviewer assess compatibility for the actual distribution form; no compatibility or legal clearance is claimed here.

**Conclusion:** 104 package records were accounted for, but 66 prior `NEEDS_REVIEW` statuses remain unresolved, transitive parentage is unknown for 85 lock-only records, and bundled asset clearance is incomplete. Dependency and UI-asset release clearance remains OPEN.
