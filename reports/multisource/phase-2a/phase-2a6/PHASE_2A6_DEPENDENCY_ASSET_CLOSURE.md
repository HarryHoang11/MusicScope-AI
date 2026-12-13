# Phase 2A.6 — Dependency and Bundled-Asset Closure

## Scope and evidence

Read-only reconciliation of the 104-row Phase 2A.3 dependency inventory against its lock/declaration evidence and locally installed distribution metadata. No package was installed, removed, updated, or queried over a network. The detailed 104-row source inventory remains [Phase 2A.3 Third-Party License Inventory](../PHASE_2A3_THIRD_PARTY_LICENSE_INVENTORY.md); this report records the focused recheck of all 66 entries previously marked `NEEDS_REVIEW`.

The local lock records 104 packages. The prior inventory classifies 38 as `VERIFIED` under a narrow metadata-plus-local-license-file rule and 66 as `NEEDS_REVIEW`. These classifications are evidence bookkeeping, not legal clearance or compatibility conclusions. Of the 66, 11 are direct runtime declarations, two are direct development declarations, and 53 are lock-only records whose transitive/tooling parent is not recorded. No parent was inferred.

## Recheck of all 66 `NEEDS_REVIEW` packages

Every listed version has a matching local distribution metadata record. A recursive, filename-only scan of the installed distribution metadata directories found at least one license/notice-named file for 65 packages; Streamlit had none in its `.dist-info` directory. These local files establish availability only, not whether they are complete, applicable, correctly bundled, or sufficient for the intended release artifact. `RELEASE CLEARANCE` is `NO` for every row.

| Package | Version | Role | Declared license evidence in local metadata | Local license/notice filename evidence | Status |
|---|---:|---|---|---|---|
| altair | 6.3.0 | Lock-only; parent unknown | Copyright/Vega-Altair; BSD classifier | Present | `UNRESOLVED` |
| asttokens | 3.0.2 | Lock-only; parent unknown | Apache 2.0 | Present | `UNRESOLVED` |
| beautifulsoup4 | 4.15.0 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| bleach | 6.4.0 | Lock-only; parent unknown | Apache Software License | Present | `UNRESOLVED` |
| certifi | 2026.11.20 | Lock-only; parent unknown | MPL-2.0; MPL classifier | Present | `UNRESOLVED` |
| charset-normalizer | 3.5.3 | Lock-only; parent unknown | MIT | Present | `UNRESOLVED` |
| colorama | 0.4.6 | Lock-only; parent unknown | BSD classifier | Present | `UNRESOLVED` |
| comm | 0.2.3 | Lock-only; parent unknown | BSD 3-Clause; BSD classifier | Present | `UNRESOLVED` |
| cycler | 0.12.1 | Lock-only; parent unknown | Copyright/matplotlib; BSD classifier | Present | `UNRESOLVED` |
| debugpy | 1.8.22 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| decorator | 5.3.2 | Lock-only; parent unknown | BSD-2-Clause | Present | `UNRESOLVED` |
| defusedxml | 0.7.1 | Lock-only; parent unknown | PSFL; PSF classifier | Present | `UNRESOLVED` |
| executing | 2.3.0 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| fastjsonschema | 2.22.3 | Lock-only; parent unknown | BSD-3-Clause; BSD classifier | Present | `UNRESOLVED` |
| fonttools | 4.69.1 | Lock-only; parent unknown | MIT | Present | `UNRESOLVED` |
| h11 | 0.16.0 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| interface_meta | 2.0.1 | Lock-only; parent unknown | MIT | Present | `UNRESOLVED` |
| ipython | 9.19.1 | Lock-only; parent unknown | BSD-3-Clause | Present | `UNRESOLVED` |
| ipython_pygments_lexers | 1.1.1 | Lock-only; parent unknown | BSD classifier | Present | `UNRESOLVED` |
| itsdangerous | 2.2.0 | Lock-only; parent unknown | BSD classifier | Present | `UNRESOLVED` |
| jedi | 0.20.1 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| Jinja2 | 3.1.6 | Lock-only; parent unknown | BSD classifier | Present | `UNRESOLVED` |
| jupyter_client | 8.10.0 | Lock-only; parent unknown | BSD 3-Clause; BSD classifier | Present | `UNRESOLVED` |
| jupyterlab_pygments | 0.3.0 | Lock-only; parent unknown | Copyright/Jupyter; BSD classifier | Present | `UNRESOLVED` |
| kiwisolver | 1.5.1 | Lock-only; parent unknown | Malformed separator in `License` field; BSD classifier | Present | `UNRESOLVED` |
| librosa | 1.0.1 | Direct runtime | ISC; ISC classifier | Present | `UNRESOLVED` |
| llvmlite | 0.50.0 | Lock-only; parent unknown | BSD-2-Clause AND Apache-2.0 WITH LLVM-exception | Present | `UNRESOLVED` |
| matplotlib | 3.11.2 | Direct runtime | Free-text versioned license statement; PSF classifier | Present | `UNRESOLVED` |
| mistune | 3.4.0 | Lock-only; parent unknown | BSD-3-Clause; BSD classifier | Present | `UNRESOLVED` |
| nbclient | 0.11.0 | Lock-only; parent unknown | BSD 3-Clause; BSD classifier | Present | `UNRESOLVED` |
| nbconvert | 7.17.2 | Direct development | BSD 3-Clause; BSD classifier | Present | `UNRESOLVED` |
| nbformat | 5.11.1 | Direct development | BSD 3-Clause; BSD classifier | Present | `UNRESOLVED` |
| nest-asyncio2 | 1.7.4 | Lock-only; parent unknown | BSD; BSD classifier | Present | `UNRESOLVED` |
| numba | 0.68.1 | Lock-only; parent unknown | BSD; BSD classifier | Present | `UNRESOLVED` |
| numpy | 2.5.5 | Direct runtime | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | Present | `UNRESOLVED` |
| packaging | 26.4 | Lock-only; parent unknown | Apache-2.0 OR BSD-2-Clause | Present | `UNRESOLVED` |
| pandas | 3.1.1 | Direct runtime | BSD-3-Clause | Present | `UNRESOLVED` |
| pandocfilters | 1.5.1 | Lock-only; parent unknown | BSD-3-Clause; BSD classifier | Present | `UNRESOLVED` |
| parso | 0.8.7 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| patsy | 1.0.3 | Lock-only; parent unknown | 2-clause BSD; BSD classifier | Present | `UNRESOLVED` |
| pluggy | 1.7.0 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| pooch | 1.9.0 | Lock-only; parent unknown | BSD-3-Clause | Present | `UNRESOLVED` |
| prompt_toolkit | 3.0.53 | Lock-only; parent unknown | BSD classifier | Present | `UNRESOLVED` |
| protobuf | 7.36.2 | Lock-only; parent unknown | 3-Clause BSD | Present | `UNRESOLVED` |
| psutil | 7.2.2 | Lock-only; parent unknown | BSD-3-Clause | Present | `UNRESOLVED` |
| pure_eval | 0.2.4 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| pyarrow | 26.0.1 | Direct runtime | Apache-2.0 | Present | `UNRESOLVED` |
| pydeck | 0.9.3 | Lock-only; parent unknown | Apache License 2.0 | Present | `UNRESOLVED` |
| Pygments | 2.21.0 | Lock-only; parent unknown | BSD-2-Clause | Present | `UNRESOLVED` |
| python-dateutil | 4.0.0 | Lock-only; parent unknown | BSD-3-Clause | Present | `UNRESOLVED` |
| PyYAML | 6.0.4 | Direct runtime | MIT; MIT classifier | Present | `UNRESOLVED` |
| pyzmq | 27.3.0 | Lock-only; parent unknown | BSD-3-Clause | Present | `UNRESOLVED` |
| requests | 2.34.2 | Direct runtime | Apache-2.0; Apache classifier | Present | `UNRESOLVED` |
| scipy | 1.18.1 | Direct runtime | Free-text copyright; BSD classifier | Present | `UNRESOLVED` |
| seaborn | 0.13.2 | Direct runtime | BSD classifier | Present | `UNRESOLVED` |
| soundfile | 0.14.0 | Direct runtime | BSD 3-Clause; BSD classifier | Present | `UNRESOLVED` |
| soxr | 1.1.0 | Lock-only; parent unknown | LGPL-2.1-or-later | Present | `UNRESOLVED` |
| stack-data | 0.6.3 | Lock-only; parent unknown | MIT; MIT classifier | Present | `UNRESOLVED` |
| streamlit | 1.67.0 | Direct runtime | Apache-2.0 | No license/notice filename in `.dist-info` | `BLOCKED_BY_MISSING_EVIDENCE` |
| tinycss2 | 1.5.1 | Lock-only; parent unknown | BSD classifier | Present | `UNRESOLVED` |
| tornado | 6.6.1 | Lock-only; parent unknown | Apache-2.0; Apache classifier | Present | `UNRESOLVED` |
| traitlets | 5.16.1 | Lock-only; parent unknown | BSD 3-Clause; BSD classifier | Present | `UNRESOLVED` |
| tzdata | 2026.6 | Lock-only; parent unknown | Apache-2.0 | Present | `UNRESOLVED` |
| watchdog | 7.1.1 | Lock-only; parent unknown | Apache-2.0 | Present | `UNRESOLVED` |
| wcwidth | 0.9.5 | Lock-only; parent unknown | MIT classifier | Present | `UNRESOLVED` |
| webencodings | 0.6.1 | Lock-only; parent unknown | BSD classifier | Present | `UNRESOLVED` |

For the 65 `UNRESOLVED` entries, local metadata and at least one candidate notice filename do not demonstrate the complete terms, relevant files, required attribution, exact package-to-release mapping, compliance, or compatibility. Streamlit’s local metadata declares Apache-2.0, but its installed `.dist-info` contains no standalone license/notice-named file; this is a concrete evidence gap, not a conclusion that no upstream license exists.

## Filename-count reconciliation

The current recursive filename scan used case-insensitive names containing `license`, `licence`, `copying`, `notice`, `copyright`, or `third.party` under each `.dist-info` tree, including nested files. It found:

- `beautifulsoup4`: 1 candidate file versus 2 in the Phase 2A.3 table.
- `pandas`: 18 versus 19.
- `pooch`: 1 versus 2.
- `watchdog`: 2 versus 3.

The original inventory did not preserve enough scan detail to explain these four count differences. They are reported as methodology discrepancies, not proof that a license file was deleted or that a package is cleared. The current review did not change the environment.

## Bundled frontend and project assets

The installed Streamlit tree contains 317 `.js`, 3 `.css`, 26 `.woff2`, 10 `.png`, one `.svg`, one `.gif`, and other package files. No license/notice-named file was found anywhere in the inspected installed Streamlit package tree. These files are local environment evidence; they are not proof that this exact environment or bundle is what the release archive distributes.

No standalone font, icon, image, SVG, JavaScript, or CSS asset candidate was found under the inspected application `src` tree. This does not clear Streamlit’s bundled frontend or native assets and does not establish the release’s actual asset closure. A root `LICENSE` file is absent. `README.md` contains no project software-license grant. The owner has not selected a software license; dataset, software, model, UI asset, and report rights remain separate decisions.

## Required closure and status

1. Establish exact package-to-release inclusion and dependency parentage from trustworthy build/SBOM evidence; 53 lock-only parents remain unknown.
2. Obtain and preserve complete applicable license and notice materials for the actual distribution, including component-level review for `soxr`, `certifi`, NumPy, `llvmlite`, `packaging`, and Streamlit’s frontend assets.
3. Reconcile the four filename-count discrepancies using a recorded, repeatable scope.
4. Have the authorized project owner select the software license and obtain a qualified compatibility review for the actual distribution form.

No package was marked legally cleared. All 66 remain open for release; Streamlit is additionally `BLOCKED_BY_MISSING_EVIDENCE`. No license was chosen, no `LICENSE` was created, and no Phase 2B work was started.
