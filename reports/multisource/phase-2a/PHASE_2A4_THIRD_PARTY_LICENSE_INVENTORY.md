# Phase 2A.4 — Third-Party License and Asset Inventory

## Scope

This audit reuses the 104-row local dependency inventory in [Phase 2A.3 Third-Party License Inventory](./PHASE_2A3_THIRD_PARTY_LICENSE_INVENTORY.md), and checks it against the current lock, installed distribution metadata, application asset directories, and the Streamlit package installed in the existing virtual environment. No network lookup, install, or dependency change was performed.

This is an evidence inventory, not legal clearance. Package license declarations do not automatically cover every bundled file, frontend component, dataset, report, or UI asset.

## Dependency inventory result

| Evidence item | Observed result | Interpretation |
|---|---|---|
| `requirements-lock.txt` | 104 pinned package records | Complete local lock list reviewed in the Phase 2A.3 inventory. |
| Direct runtime declarations | 15 packages in `requirements.txt` | Direct runtime dependencies. |
| Optional development declarations | 4 packages (`pytest`, `nbformat`, `nbconvert`, `ipykernel`) | Direct development/test tooling. |
| Lock-only candidates | 85 packages | The freeze file does not record dependency edges; their precise transitive/tooling parent is not proven. |
| Prior local evidence status | 38 `VERIFIED`, 66 `NEEDS_REVIEW`, 0 `UNKNOWN` | `VERIFIED` means only local SPDX `License-Expression` plus a license file under the Phase 2A.3 rule; it is not legal approval or a compatibility conclusion. |
| Current `.venv` distribution metadata | 105 `.dist-info` directories: the 104 locked names/version matches plus `pip`; no locked package missing or version mismatch observed. | `pip` is environment tooling not present in the lock list; it is not evidence that the packaged runtime includes it. |
| Streamlit metadata | Installed `streamlit 1.67.0`; metadata declares `Apache-2.0`. Its `.dist-info` directory did not contain a standalone license/notice file in the inspected location. | Verify authoritative distribution license material and bundled component notices for the exact release artifact. |

Examples requiring particular attention remain `soxr` (`LGPL-2.1-or-later`) and `certifi` (`MPL-2.0`), as already identified in Phase 2A.3. Compound expressions, multiple notices, free-text-only metadata, and bundled third-party content require individual review. The inventory does not find a license conflict; it also does not establish compatibility.

## UI and bundled assets

- The inspected application directories contain no standalone external logo, image, font, JavaScript, or CSS asset files. The app theme uses system-font fallbacks and Streamlit/Unicode icons.
- The installed Streamlit distribution bundles a `static` directory. The read-only local inventory found 317 `.js`, 26 `.woff2`, 10 `.png`, and 3 `.css` files, plus at least one each of `.html`, `.svg`, `.json`, and `.gif`. These are dependency-bundled frontend assets, not project-authored standalone files.
- The inspected Streamlit distribution includes an Apache-2.0 metadata declaration and a third-party-component guidance document; that guidance document is not a complete asset-level license/notice inventory. The package-level declaration alone does not prove the provenance or notice obligations of each bundled frontend file and font.
- Other installed dependencies may bundle fonts, icons, native libraries, or frontend material. Those assets are not cleared by the package-level table. The six dataset-derived charts in the archive are separately classified `HOLD_PROVENANCE`.
- The existing Phase 2A.3 report's statement that no standalone app assets were found is accurate for the inspected source directories, but must not be interpreted as “the runtime contains no bundled UI assets.”

## Project and distribution license state

No root `LICENSE` file exists, and the README contains no software-license statement. No owner-confirmed license selection or scope was found in the reviewed local records. The project software license is **OWNER DECISION REQUIRED**. Dataset, model/weights, UI assets, documentation, and reports are separate rights categories; a software license cannot grant rights in third-party content.

## Required follow-up

1. Map the exact release dependency tree, including transitive parents and distribution form, to authoritative license texts.
2. Review every required `LICENSE`, `NOTICE`, copyright, source-offer, and modification obligation for the intended distribution.
3. Inventory the Streamlit frontend bundle and other bundled fonts/icons/images by upstream source and license; verify notices are shipped or otherwise met.
4. Resolve the 66 `NEEDS_REVIEW` packages and confirm the narrow `VERIFIED` rule against actual license texts and bundle notices.
5. Obtain the project owner's decision on whether and how to license project-authored code.

**Status:** partial local evidence; package and asset clearance remains **OPEN**, and project-license selection remains **OWNER DECISION REQUIRED**.
