# PHASE 2A.3 — Software License Decision Package

## Current state

No root `LICENSE` file exists in the repository or current release archive. The inspected `README.md` provides dataset/source context but does not grant a license to project-authored software. No owner-confirmed software-license selection or scope statement was found in the reviewed local records.

**Project software license: OWNER DECISION REQUIRED.** This document is a neutral comparison, not legal advice and not a license grant. No `LICENSE` file was created and no license was selected.

## Keep these rights decisions separate

| Content category | Current evidence | Required decision / evidence |
|---|---|---|
| MusicScope AI source code | No root project license identified. | Owner selects and scopes a software license, confirms authority to license project-authored code, and approves the exact release notice. |
| Dataset metadata and audio | Dataset-specific entries and restrictions are documented in the registry/card/matrix; track-level audio terms differ. | Verify each dataset's authoritative terms and artifact-level lineage; do not infer redistribution or commercial rights from an aggregate or internal `ELIGIBLE` label. |
| Models and weights | Local records state no verified real model result/weights are included in the audited archive. | If model assets are later included, identify provenance, training-data terms and applicable model/weight license separately. |
| UI assets, icons, fonts and bundled frontend material | No standalone local image/font/logo/CSS/JS asset files were found in the inspected app directories; system font fallbacks and Streamlit/Unicode icons are used. Dependency distributions may carry bundled assets/notices. | Identify and review any bundled third-party assets and their notices before distribution. |
| Documentation and reports | Reports include dataset-derived, synthetic/demo, internal and generated materials with different dispositions. | Decide licensing and attribution per content class after provenance and release exclusions are approved. Do not apply a software license automatically to third-party data or reports. |

## Neutral software-license comparison

The comparison describes commonly published terms at a high level. Exact obligations must be checked against the selected license text, the distribution form, and every included dependency and asset. Compatibility is not certified by this table.

| Option | Use | Modify | Redistribute | Copyright / notice | Source disclosure | Derivative-work implications | Compatibility with current dependencies |
|---|---|---|---|---|---|---|---|
| MIT | Broad permission, including commercial use, subject to terms. | Permitted. | Permitted, including commercial redistribution, subject to notice conditions. | Include copyright and permission notice in substantial portions. | No general source-disclosure requirement. | Derivative works may use different terms, subject to preserving required notices. | Not determined. Check every included package and bundled asset; this option does not override third-party license conditions. |
| BSD 3-Clause | Broad permission, including commercial use, subject to terms. | Permitted. | Permitted, subject to conditions. | Retain copyright, conditions and disclaimer; do not use contributor names for endorsement without permission. | No general source-disclosure requirement. | Derivative works may use different terms, subject to notices and non-endorsement terms. | Not determined; requires the same package and asset review. |
| Apache License 2.0 | Broad permission, including commercial use, with an express patent license and patent-termination terms. | Permitted. | Permitted subject to license, notice and attribution conditions. | Retain license/copyright notices; mark modified files; include applicable `NOTICE` content. | No general source-disclosure requirement. | Derivative works may use different terms, while preserving Apache obligations for covered material. | Not determined. Review dependencies, patent terms and bundled notices; no conclusion is implied. |
| GNU GPL 3.0 | Permitted under copyleft conditions, including commercial use. | Permitted. | Permitted subject to GPL conditions. | Preserve copyright and license notices and provide required notices. | Distribution of covered binaries requires corresponding source under the license's terms. | Convey covered derivative/combined works under GPL-compatible terms; scope depends on the work and distribution facts. | Not determined. Conduct compatibility analysis for every dependency and combination; current inventory is not enough. |
| Mozilla Public License 2.0 | Permitted, including commercial use, subject to file-level copyleft terms. | Permitted. | Permitted subject to MPL conditions. | Preserve notices and identify modified files as required. | Source availability applies to covered MPL files and modifications when distributed in executable form. | Larger combined works may use different terms, while covered files remain under MPL conditions. | Not determined. Check actual package terms, files and distribution layout. |

## Dependency and attribution caveat

The companion `PHASE_2A3_THIRD_PARTY_LICENSE_INVENTORY.md` inventories 104 locked distributions from local metadata. Its `VERIFIED` label is narrowly an observation of SPDX `License-Expression` metadata plus one local license file; it is not legal clearance. Sixty-six distributions need review, including packages with free-text/classifier declarations, compound terms, multiple notices, or bundled third-party material. Examples observed locally include `soxr` declaring `LGPL-2.1-or-later` and `certifi` declaring `MPL-2.0`. Review distribution and modification obligations before selecting a project license.

No project license can authorize rights that belong to dataset providers, authors, contributors, or bundled-asset owners. A project-license selection does not resolve any of the 19 held dataset-derived archive entries or the 77 internal-only entries.

## Required owner decisions

1. Confirm who has authority to license project-authored code and approve the intended scope (source code only, or another clearly bounded scope).
2. Select a software license after reviewing dependency and asset compatibility, or direct that no public code license be issued.
3. Approve the exact license text and required notices for the eventual release. The approval must be documented before adding a root `LICENSE`.
4. Decide separately whether and under what terms any documentation, reports, dataset-derived outputs, UI assets, or future model artifacts may be distributed.

**Status: OWNER DECISION REQUIRED.** No release authorization follows from preparing this comparison.
