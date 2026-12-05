# Phase 8.17 — Application Health Monitoring & Graceful Degradation

## Scope
- Add deterministic, offline health reporting around the existing verified platform status.
- Distinguish minimum metadata capability from downstream real-audio and trained-model readiness.
- Keep diagnostics path-free and avoid exposing exception messages.
- Preserve explicit data provenance: verified metadata is not equivalent to decoded audio; synthetic previews are not represented as real training data.

## Health states
- `HEALTHY`: verified metadata, real audio, and a trained model are all available.
- `DEGRADED`: verified metadata remains usable, while real audio and/or model readiness is blocked.
- `UNAVAILABLE`: verified metadata is unavailable or the status provider fails.

## Graceful degradation
When audio is unavailable, metadata exploration remains usable and ML inference is reported as not trained. Spotify remains explicitly disabled. No synthetic data is promoted to real data.

## Privacy
The health report contains component identifiers, statuses, counts, and generic details only. It does not include local paths, uploaded filenames, exception messages, or audio content.

## Validation
Unit tests cover degraded operation, full recovery, missing metadata, and safe handling of unexpected status-provider errors. Cross-platform CI is the acceptance gate; test counts and workflow results are added after GitHub Actions completes.
