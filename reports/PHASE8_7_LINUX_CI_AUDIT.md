# Phase 8.7 — Linux CI Audit

**Date:** 2026-12-05  
**Repository:** `HarryHoang11/MusicScope-AI`  
**Branch:** `phase8.7-linux-ci`  
**Pull request:** #1 (Draft)  
**Audited head:** `c74b2e1378e3159304219669b5ef2a3279383d96`  
**Scope:** Ubuntu / Python 3.12 CI; no merge or deployment.

## Executive result

**Post-upgrade PR CI passed:** 112 passed, 5 skipped, 0 failed in 40.81 seconds. All workflow steps completed successfully on the PR merge commit. The push-only branch run also passed with 61 passed and 5 skipped; this run tests the branch head without the target-branch merge contents, so its test inventory differs from the PR merge run.

The workflow was updated to use Node.js 24-compatible GitHub Actions:
- `actions/checkout@v7.0.1`, pinned to `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- `actions/setup-python@v7.1.0`, pinned to `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`.

Both upstream action metadata files declare Node.js 24. The post-upgrade PR log contains no Node.js 20 deprecation warning.

## Post-upgrade verification

### Pull request merge CI

- Run ID: `47495880333`
- Job ID: `145598800421`
- Result: **success**
- Test summary: **112 passed, 5 skipped, 0 failed**
- Pytest duration: **40.81 seconds**
- All workflow steps: passed
- [Run details](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47495880333)

### Push CI (branch head)

- Run ID: `47495878367`
- Job ID: `145598807520`
- Result: **success**
- Test summary: **61 passed, 5 skipped, 0 failed**
- Pytest duration: **22.25 seconds**
- All workflow steps: passed
- [Run details](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47495878367)

The push run tests the branch commit alone. The PR run tests GitHub's temporary merge commit combining the PR branch with the current `main` target; it therefore includes the broader test set and is the relevant integrated result.

## Previous integrated baseline

- Run ID: `47494729735`
- Job ID: `145595160309`
- Result: success
- Test summary: 112 passed, 5 skipped
- Pytest duration: 32.68 seconds

## Skips and remaining warnings

The five skipped tests require optional MTG-Jamendo manifests or downloaded metadata absent from a clean Git checkout. They remain conditional and execute when those files are present. These skips are not evidence that the underlying private/local dataset was validated in CI.

The post-upgrade logs no longer show the Node.js 20 deprecation warning. Two non-blocking messages remain:
- Git's informational hint about the default initial branch name `master`.
- Setuptools `BuildBackendWarning` for editable installation.

Neither caused a CI failure. They are maintenance items, not blockers for the Linux CI result.

## Workflow maintenance

The workflow pins full upstream action commit SHAs rather than mutable version tags. This improves supply-chain reproducibility and uses releases whose action metadata explicitly specifies Node.js 24.

## Scope and safety boundaries

- No merge was performed.
- No deployment was performed.
- The default branch `main` was not directly modified.
- No private MTG-Jamendo dataset or local manifests were added to the repository.
- A green clean-checkout CI run does not establish real-audio availability, dataset integrity, model training, or production readiness.

## Phase 8.7 assessment

**Linux CI verification: PASS.** The integrated PR workflow is green after the Node.js 24 action upgrade. The five data-dependent skips and two non-blocking environment/build messages are documented.

PR #1 remains Draft and unmerged pending owner review. This audit does not authorize merging or deployment.
