# Phase 8.18 — Automated Data Quality Monitoring

## Objective
Provide a deterministic, offline audit over parsed MTG-Jamendo metadata and license records. The audit consumes existing parser outputs; it does not download data or change the dataset.

## Checks
- Non-empty parsed metadata.
- Parser-reported malformed rows and duplicate track IDs.
- Finite, positive track durations.
- Non-empty tags and duplicate tags within a track.
- Metadata-to-license coverage, unmatched license IDs, and duplicate license IDs.
- Consistency of `ELIGIBLE` decisions with the four approved research license categories and parser status.

## Status semantics
- `PASS`: no detected quality issue.
- `WARN`: incomplete optional evidence or non-critical data-quality issue.
- `FAIL`: invalid core metadata, duplicate identifiers, invalid durations, duplicate license IDs, or inconsistent eligibility decisions.

## Privacy and provenance
The result contains aggregate counts and check codes only; it does not expose track IDs, attribution text, local paths, or source file contents. The audit does not infer that audio is locally available and does not imply model training.

## Validation
Six unit tests cover clean data, parser warnings, duplicate IDs, invalid durations, tag anomalies, license coverage, and eligibility consistency. Cross-platform CI is the acceptance gate; exact results are recorded after workflows complete.
