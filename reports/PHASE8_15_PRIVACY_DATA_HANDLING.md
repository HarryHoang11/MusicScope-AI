# Phase 8.15 — Privacy & Data Handling Audit

**Status: PASS — cross-platform CI verified**  
**Audited code commit:** `8938663facc50d4a3a060f0644768d082756d746`  
**Date:** 2026-12-05

## Finding

The audio analyzer previously reused `export_table_with_provenance()`, which writes upload-derived CSV and provenance files under `outputs/exports/`. This conflicted with the page's ephemeral-upload design and could leave user-derived metadata on the server filesystem.

## Changes

- Added `build_ephemeral_audio_export()` to build CSV bytes and a provenance record entirely in memory.
- Updated the audio analyzer to use this in-memory export path; it no longer writes upload-derived artifacts into `outputs/exports/`.
- Removed the original uploaded filename from the exported CSV and provenance. The export records only a generic source label (`USER_UPLOAD` or `SYNTHETIC_TEST_SIGNAL`).
- Added an in-memory JSON provenance download alongside the CSV download.
- Added a regression test verifying that the helper returns downloadable bytes, omits the original filename, and does not create the configured exports directory.
- Temporary decoder files continue to be deleted in a `finally` block after feature extraction.

## Verification

| Check | Result |
|---|---|
| Ubuntu Python 3.12 CI — [47509479005](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47509479005) | **79 passed, 5 skipped, 0 failed, 1 warning** |
| Windows Python 3.12 CI — [47509479003](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47509479003) | **79 passed, 5 skipped, 0 failed, 1 warning** |
| Python application security / Bandit — [47509478939](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47509478939) | Success |
| Dependency security audit — [47509478947](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47509478947) | Success |
| Hashed lock generation and install — [47509479007](https://github.com/HarryHoang11/MusicScope-AI/actions/runs/47509479007) | Ubuntu + Windows + lock commit job success |

The new regression test `test_ephemeral_audio_export_is_in_memory_and_omits_original_filename` passed on both operating systems.

## Skips and limitations

Five tests per OS remain skipped because optional verified MTG-Jamendo manifests/downloaded metadata are absent from clean checkout. One non-failing pytest warning remains on each OS. This phase limits filesystem persistence of derived upload data; it does not claim that bytes held in process memory or Streamlit's active upload session are never present during analysis. Users should avoid uploading sensitive or confidential recordings unless they are comfortable with the app's hosting and data-handling environment.

## Outcome

Phase 8.15 is complete for the scope above. PR #1 remains Draft and unmerged. No direct `main` changes or deployment were performed.
