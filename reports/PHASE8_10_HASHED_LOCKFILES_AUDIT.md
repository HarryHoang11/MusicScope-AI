# Phase 8.10 — Hashed Platform Lockfiles and CI Verification

**Date:** 2026-12-05  
**Repository:** `HarryHoang11/MusicScope-AI`  
**Branch:** `phase8.7-linux-ci`  
**Pull request:** #1 (Draft; open; unmerged)  
**Audited commit:** `6e4a2589b9d441600da2e036c234371e75a39936`

## Result

**PASS — platform-specific Python 3.12 lockfiles generated, committed, installed, and tested on both Ubuntu and Windows.**

Two separate hash-pinned lockfiles are committed:
- `requirements-lock-linux-py312.txt`
- `requirements-lock-windows-py312.txt`

Each file contains 2,583 lines. The generator reads build-system, runtime, and dev requirements from `pyproject.toml`, resolves dependencies on the target OS using pinned `pip-tools==7.7.0`, and generates SHA-256 hashes. The generated lock is installed with `pip install --require-hashes`; the project itself is then installed editable with dependency resolution disabled.

## Verification evidence

### Lock generation workflow

- Push generation run: [47500856158](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47500856158) — successful on Ubuntu and Windows; artifacts committed by the workflow.
- PR generation run: [47500860202](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47500860202) — successful on Ubuntu and Windows. The PR commit job is intentionally skipped.

### CI consuming the committed lockfiles

- Ubuntu dispatch run: [47501552825](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47501552825) — success.
  - Hashed lock installation: success.
  - `pip check`: `No broken requirements found.`
  - Runtime imports/version verification: success.
  - `compileall`: success.
  - pytest: **61 passed, 5 skipped, 0 failed** (21.60 s).
- Windows dispatch run: [47501554816](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47501554816) — success.
  - Hashed lock installation: success.
  - `pip check`: `No broken requirements found.`
  - Runtime imports/version verification: success.
  - `compileall`: success.
  - pytest: **61 passed, 5 skipped, 0 failed** (51.88 s).

Both manual dispatches ran against commit `6e4a2589`, so they verify the lockfiles as committed, not merely as temporary generated artifacts.

## Skips and limitations

Five tests per platform skip because the clean checkout does not contain optional local MTG-Jamendo manifests or downloaded metadata. The skip messages identify the missing local files. These skips do not validate the real dataset, audio archive, audio decoding, or trained model.

The generated locks pin the target-platform dependency resolution and include hashes. They do not guarantee byte-for-byte identical wheels across future Python patch releases or runner images, and they do not establish application production readiness.

PR-triggered checks currently report `action_required` due repository workflow approval policy. The equivalent workflow-dispatch jobs were explicitly run on the audited head and passed on both operating systems.

## Safety and scope

- No private MTG-Jamendo dataset or local manifest was uploaded.
- No direct changes to `main`.
- PR #1 remains Draft and unmerged.
- No deployment was performed.

## Assessment

**Phase 8.10: PASS — hash-pinned platform dependency locks and consuming CI verified on Windows and Ubuntu / Python 3.12.**  
Next sensible workstream: security and supply-chain audit of the pinned dependencies and GitHub Actions configuration. This is separate from dependency reproducibility and must be reported independently.
