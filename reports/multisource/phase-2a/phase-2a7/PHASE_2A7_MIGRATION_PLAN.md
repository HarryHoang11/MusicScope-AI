# Phase 2A.7 - Migration Plan

## Approach

Use the existing four-dataset adapter architecture. No new framework or synthetic replacement is needed.

## Phase 1: remove MTG-only real-data assumptions

1. Replace `inspect_platform_status()` real-audio checks in legacy training with an explicit dataset verification result.
2. Replace `MTG_JAMENDO_VERIFIED_PILOT` with an explicit dataset provenance label such as `gtzan:<snapshot>` or `mtg_jamendo:<snapshot>`.
3. Keep synthetic origin as a separate boolean/status.
4. Pass `dataset_id` through page 08, page 09 and export paths.

## Phase 2: make GTZAN the technical default

1. Use `GTZANAdapter` for a local real-audio demo where ownership/status is internal academic benchmarking.
2. Keep MTG as a registered historical/metadata dataset, not the default real-audio backend.
3. Exclude corrupt `jazz.00054.wav` and AppleDouble sidecars.
4. Preserve duplicate-hash warnings and the known lack of artist IDs.
5. Do not claim artist-disjoint validity for GTZAN.

## Phase 3: normalize provenance

1. Reuse `STANDARD_METADATA_COLUMNS`.
2. Add source/archive digest and provenance status only if needed by existing pipeline consumers.
3. Surface dataset ID and source on charts, exports and reports.
4. Keep native taxonomy names separate.

## Phase 4: test before implementation adoption

Tests to execute once the environment permits it:

- MTG-free adapter import/registry test.
- GTZAN metadata and feature cache test.
- Missing-MTG test with GTZAN selected.
- Synthetic origin warning test.
- Provenance export test.
- Existing adapter and backup-dataset integration tests.

## Explicit exclusions

- Do not delete MTG manifests or reports.
- Do not replace missing real audio with synthetic data.
- Do not merge taxonomies.
- Do not package or distribute GTZAN as formally licensed audio.
- Do not run full training or model persistence until tests pass.

## Implementation readiness

No code was modified in this phase because the available test runner could not execute the focused suite. The migration plan is ready for a separate implementation/test turn.
