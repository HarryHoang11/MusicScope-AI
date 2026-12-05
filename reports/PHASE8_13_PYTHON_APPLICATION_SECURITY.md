# Phase 8.13 — Python Application Security Audit

- **Status:** PASS (static scan and targeted regression checks completed)
- **Branch:** `phase8.7-linux-ci`
- **Audited head:** `e7d4384b63fb89f726e8ef636fb9d0292c210242`
- **Date:** 2026-12-05

## Scope

- Bandit 1.9.2 over Python files in `src/`, `dashboard/`, `pages/`, and `scripts/`.
- Scan thresholds include low severity and low confidence (`-l -i`).
- Linux and Windows, Python 3.12.
- Targeted manual review of metadata downloads, HTTP calls, TAR archive inspection/extraction, and path handling.
- Regression coverage for metadata destination traversal and commit reference validation.

## Bandit results

- Linux: successful; 5,701 lines of Python scanned; **0 unsuppressed findings**.
- Windows: successful; same scan scope; **0 unsuppressed findings**.
- JSON artifacts: `bandit-report-ubuntu-latest` and `bandit-report-windows-latest`.
- Full scan includes low-severity and low-confidence checks. An initial medium-and-higher scan was not treated as conclusive.
- The full scan identified two low-severity, high-confidence rules in `scripts/generate_dependency_locks.py`: B404 (subprocess module) and B603 (subprocess call). These are intentional: the script must invoke the pinned `pip-compile` CLI; it resolves the executable with `shutil.which`, passes a fixed argument list, does not enable a shell, and checks the process exit status. Narrow rule-specific `nosec` comments document this rationale. The final JSON reports no unsuppressed findings.

## Manual review finding and remediation

### Metadata download path traversal

**Finding:** `download_official_metadata()` accepted caller-provided relative file paths and previously joined them directly to the output directory. Absolute paths, traversal segments, Windows drive paths, or symlinked parent directories could cause a download to be written outside the intended metadata root.

**Fix applied:**
- Added `_resolve_metadata_destination()` to normalize slash styles and reject absolute paths, drive-prefixed paths, traversal segments, and unsupported path characters.
- Resolve the destination and verify it remains beneath the canonical target directory, including existing symlink parents.
- Require a full 40-character hexadecimal Git commit SHA before constructing download URLs.
- Apply the same safe destination resolution to `download_manifest.json`.

### HTTP and archive handling reviewed

- Metadata and channel probes use explicit request timeouts.
- Metadata URLs are built against the fixed official GitHub raw-content host and a validated commit SHA.
- TAR processing verifies SHA-256 before inspection, rejects absolute/traversal paths, symlinks/hardlinks, special files, unsupported member types, overwrite conflicts, excessive expanded size, and insufficient disk margin.
- The archive extractor writes regular files itself rather than using unrestricted `extractall()`.
- This is a targeted source review, not a formal proof against every local filesystem race or all possible archive/parser resource-exhaustion cases.

## Regression tests

Added tests for:
- Parent-directory traversal and nested traversal.
- Absolute paths and Windows drive/backslash forms.
- Symlink destination escape (skipped only where directory symlink creation is unavailable).
- Invalid commit SHA rejected before any HTTP request.

## CI evidence on audited head

- Bandit push run: [47507461612](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507461612) — Linux and Windows jobs succeeded.
- Bandit PR run: [47507464926](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507464926) — Linux and Windows jobs succeeded.
- Linux push CI: [47507461600](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507461600) — **71 passed, 5 skipped**.
- Windows push CI: [47507461638](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507461638) — **71 passed, 5 skipped**.
- Linux PR CI: [47507464960](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507464960) — **122 passed, 5 skipped**.
- Windows PR CI: [47507464935](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507464935) — **122 passed, 5 skipped**.
- Dependency vulnerability audit: push [47507461610](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507461610) and PR [47507464925](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47507464925) succeeded.

The five skipped tests require optional verified MTG-Jamendo manifests/downloaded metadata not present in a clean checkout. They do not establish that real audio archives are present, that audio decoding succeeded, or that an ML model was trained.

## Limitations

- Bandit is static analysis; zero unsuppressed findings is not a guarantee that the application is vulnerability-free.
- The audit does not replace dynamic testing, threat modeling, dependency advisories over time, secret-scanning across every historical revision, or a formal security review.
- Archive extraction assumes the staging directory and archive file are not concurrently modified by an untrusted local process.
- Real MTG-Jamendo audio and trained-model validation remain outside this phase.

## Repository safety

- Changes are confined to `phase8.7-linux-ci`.
- PR #1 remains Draft and unmerged.
- No direct `main` changes, deployment, or private dataset upload.
