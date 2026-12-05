# Phase 8.14 — Runtime & Input Security Audit

**Status: PASS — cross-platform CI verified**  
**Audited code commit:** `f4967596365d74c99b56599eb924ea3fdf54ba62`  
**Branch:** `phase8.7-linux-ci`  
**Date:** 2026-12-05

## Scope

Harden audio validation and user-controlled dashboard/upload inputs against resource exhaustion, unsafe filenames, regex interpretation, and unnecessary error disclosure.

## Changes

- Audio validation now rejects files larger than 50 MiB before metadata probing, audio longer than 600 seconds, native sample rates above 192 kHz, and channel counts above 8 before waveform decoding.
- Audio decode is duration-capped and checks decoded samples for non-finite values and truncation.
- Uploaded filenames are validated, bounded to 255 characters, normalized to a basename across Windows/POSIX separators, and checked for control characters.
- Uploaded content must be bytes-like and non-empty, and remains subject to the 50 MiB limit.
- Genre filters use literal tag-token matching rather than interpreting user input as a regular expression.
- Artist/title search uses literal case-insensitive matching, with a 128-character query limit.
- The audio analyzer UI no longer echoes raw exceptions or temporary filesystem paths.
- Streamlit upload/message limits are explicitly configured (50 MiB / 60 MiB).

## Verification

All listed workflow runs completed successfully on the audited commit:

| Check | Result |
|---|---|
| Ubuntu Python 3.12 CI — run [47508440048](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47508440048) | 78 passed, 5 skipped, 1 warning |
| Windows Python 3.12 CI — run [47508440136](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47508440136) | 78 passed, 5 skipped, 1 warning |
| Hashed lock generation/install — run [47508440137](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47508440137) | Ubuntu + Windows + lockfile commit job succeeded |
| Python application security / Bandit — run [47508440138](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47508440138) | Success |
| Dependency vulnerability audit — run [47508440143](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47508440143) | Success |

Both operating systems installed from their platform-specific hashed lockfiles, passed dependency/runtime checks, compiled application/source modules, ran the workflow security audit, and completed pytest.

## Skips and limitations

Five tests on each OS are skipped because optional verified MTG-Jamendo manifests/downloaded metadata are not present in a clean checkout. These skips are explicitly reported by pytest. They do **not** establish that real audio is present or that real-data feature extraction/model training has occurred.

One pytest warning remains; it did not fail either CI job. Security scans are point-in-time checks and do not prove the application is vulnerability-free. Audio limits are defensive defaults, not a substitute for production resource monitoring or sandboxing.

## Outcome

Phase 8.14 is complete for the scope above. PR #1 remains Draft and unmerged. No direct `main` changes and no deployment were performed.
