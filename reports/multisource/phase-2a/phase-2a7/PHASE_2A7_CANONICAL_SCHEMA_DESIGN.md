# Phase 2A.7 - Canonical Schema Design

## Existing schema

`src/data/adapters/base_adapter.py` already defines `STANDARD_METADATA_COLUMNS`:

- `track_id`
- `dataset_id`
- `artist_id`
- `artist_name`
- `title`
- `audio_path`
- `duration_seconds`
- `task_type`
- `taxonomy_name`
- `target_labels`
- `primary_label`
- `split`
- `license_info`
- `is_corrupted`
- `corruption_reason`

This is sufficient for the existing adapter layer and should be reused rather than replaced.

## Recommended additions

Only add fields that the pipeline and dashboard can consume:

| Field | Reason |
|---|---|
| `source_id` | Distinguishes archive/source URL or mirror from dataset ID |
| `provenance_status` | Records VERIFIED/PARTIALLY_VERIFIED/UNRESOLVED |
| `source_sha256` or applicable source digest | Binds a local archive/metadata snapshot |
| `audio_sha256` | Supports duplicate/cross-split audit and cache integrity |
| `channels` | Required for audio validation and downstream feature consistency |
| `native_sample_rate_hz` | Avoids assuming all datasets are 44.1 kHz |

Do not add label-equivalence fields that imply MTG, GTZAN or FMA taxonomies are the same. The `taxonomy_name` and native `target_labels` must remain distinct.

## Pipeline

The existing architecture should remain:

Dataset Adapter
→ Dataset Verification Manifest
→ Canonical Metadata Schema
→ Feature Extraction
→ Label Normalization Within Native Taxonomy
→ Dataset-Appropriate Split
→ Model Pipeline
→ Evaluation
→ Visualization with Dataset Provenance

## MTG decoupling rules

- The benchmark must receive `dataset_id`, `task_type`, `taxonomy_name` and provenance.
- No function should infer real-audio authorization solely from `inspect_platform_status()`.
- Synthetic and real data must remain separate with explicit origin fields.
- Labels must never be mapped across taxonomies automatically.
- Dashboard defaults must show the selected dataset, not assume MTG.
- Historical MTG references may remain as documentation and examples.
