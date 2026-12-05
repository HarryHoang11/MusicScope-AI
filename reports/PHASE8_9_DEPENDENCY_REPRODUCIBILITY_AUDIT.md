# Phase 8.9 — Dependency Resolution Audit

**Date:** 2026-12-05  
**Repository:** `HarryHoang11/MusicScope-AI`  
**Branch:** `phase8.7-linux-ci`  
**Pull request:** #1 (Draft; open; unmerged)  
**Audited branch head:** `72de0058332ccea8ab7079f5968bb125d90af7de`  
**Scope:** dependency installation and compatibility audit on Windows and Ubuntu with Python 3.12.

## Executive result

**PASS — 4/4 GitHub Actions jobs succeeded.** Both operating systems completed dependency installation, the resolved-environment audit, runtime verification, compilation, and pytest. Every `pip check` invocation printed `No broken requirements found.`

The workflows now run:

```bash
python -m pip check
python -m pip freeze --all
```

This checks installed dependency metadata and records the exact resolved environment in the Actions log. It improves traceability, but it does not make dependency resolution deterministic.

## Verified runs

| Event | Platform | Run ID | Job ID | Conclusion | Tests |
|---|---|---:|---:|---|---:|
| Push | Windows / Python 3.12 | 47498753878 | 145607764925 | success | 61 passed, 5 skipped |
| Push | Ubuntu / Python 3.12 | 47498753901 | 145607807211 | success | 61 passed, 5 skipped |
| Pull request | Windows / Python 3.12 | 47498758015 | 145607782748 | success | 112 passed, 5 skipped |
| Pull request | Ubuntu / Python 3.12 | 47498758005 | 145607827502 | success | 112 passed, 5 skipped |

All four jobs show every workflow step completed successfully, including `Audit resolved dependency environment`, runtime verification, compile, and pytest.

The push and pull-request test counts differ because the push workflow tests the branch head, while the PR workflow tests GitHub's temporary merge commit with the base branch. The PR-integrated run is the broader integrated test inventory. Both event types passed on both operating systems.

## Resolved package versions

The `pip freeze --all` logs show the following key application and test dependencies resolved to the same versions on Windows and Ubuntu:

| Package | Resolved version |
|---|---:|
| librosa | 1.0.1 |
| NumPy | 2.5.5 |
| pandas | 3.1.2 |
| SciPy | 1.18.1 |
| scikit-learn | 1.9.1 |
| Plotly | 7.2.0 |
| Matplotlib | 3.11.2 |
| Streamlit | 1.68.0 |
| PyArrow | 26.0.1 |
| pytest | 9.2.0 |
| soundfile | 0.14.0 |
| statsmodels | 0.15.0 |

The full environment inventories, including transitive packages, are retained in the corresponding GitHub Actions job logs through `pip freeze --all`.

## Skipped tests

Each job skipped five tests that require optional local MTG-Jamendo manifests or downloaded metadata absent from a clean checkout. The skip reasons are explicit in pytest output. These tests remain conditional and can execute when the data is available.

These skips do **not** establish validation of the private/local dataset, audio archive, real audio decoding, or trained models.

## Dependency reproducibility findings

- `pyproject.toml` and `requirements.txt` primarily specify version ranges, not a fully pinned environment.
- The existing `requirements-lock.txt` is a local Windows / Python 3.14 environment snapshot. It is not a verified lock for the Python 3.12 Linux and Windows CI targets and should not be reused as one.
- The existing lock snapshot has no package hashes and includes a development release; it is not a suitable security/reproducibility lock for these CI targets.
- `pip check` verifies installed dependency consistency, while `pip freeze --all` records what was installed. Neither guarantees that a future resolver run will select the same packages.
- Strict reproducibility still requires separately resolved and tested Python 3.12 lockfiles for each target platform, ideally with hashes and a documented regeneration process.

## Assessment

**Phase 8.9 dependency audit: PASS (environment audit and traceability).**  
**Strict deterministic dependency reproducibility: NOT YET VERIFIED.**

No lockfile was generated or substituted in this phase. No dependency ranges were changed.

## Safety and scope

- No private MTG-Jamendo dataset or local manifest was uploaded.
- No direct changes were made to `main`.
- PR #1 remains Draft and unmerged.
- No deployment was performed.
- A green CI result does not imply production readiness or real-data/model validation.
