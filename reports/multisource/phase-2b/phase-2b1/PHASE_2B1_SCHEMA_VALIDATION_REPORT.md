# Phase 2B.1 — Schema Validation & Backward Compatibility Report

**Phase:** `PHASE 2B.1` — Canonical Schema v2 Validation Architecture  
**Authoritative Spec Reference:** `reports/multisource/phase-2a/phase-2a7-4/PHASE_2A7_4_CANONICAL_SCHEMA_V2.md`

---

## 1. Canonical Schema v2 (`31` Fields) Verification Summary (`Implemented` & `Tested and passed`)

`get_schema_v2_spec_summary()` verifies exact alignment with Phase `2A.7.4`:
- **Identity (`5`):** `track_id`, `dataset_id`, `dataset_track_id`, `artist_id`, `album_id`
- **Audio (`7`):** `audio_path`, `audio_sha256`, `audio_size_bytes`, `duration_seconds`, `sample_rate`, `channels`, `audio_status`
- **Labels (`5`):** `primary_label`, `labels`, `label_source`, `taxonomy_version`, `label_mapping_version`
- **Provenance & Rights (`10`):** `source_dataset`, `dataset_version`, `source_record_id`, `metadata_sha256`, `license_id`, `license_status`, `attribution_required`, `commercial_use_allowed`, `derivatives_allowed`, `redistribution_allowed`
- **Eligibility & Audit (`4`):** `is_eligible`, `exclusion_reason`, `validation_status`, `provenance_status`
- **Leakage Pre-Check:** `NEW_FORBIDDEN_MODEL_COLUMNS_V2` (`31` lowercased field names) is verified 100% disjoint from acoustic `FEATURE_NAMES` (`65` columns) via `test_schema_v2_31_field_spec_and_leakage_column_coverage()`.

---

## 2. Deterministic Validation Rules Enforced (`CanonicalSchemaV2Validator`)

### Implemented Field, Cross-Field, and Non-Fabrication Controls
1. **Strict Type & Format Enforcement:**
   - Rejects Python/Pandas `bool` values passed into integer/float fields (`_is_strict_bool`, `_is_strict_int`), rejects strings in numeric/bool/collection columns (`"30.0"`, `"true"`, `"1250000"`), handles Pandas nullable `Int64`-as-`float64` promotion only when column actually contains `NA` alongside integer values (`_detect_nullable_float_promoted_cols`), and rejects plain strings/dicts/scalars passed as `labels` (`MALFORMED_LABEL_COLLECTION`).
   - Enforces lowercase 64-hex SHA-256 (`^[0-9a-f]{64}$`) on `audio_sha256` and `metadata_sha256`, positive finite `duration_seconds > 0.0`, integer PCM `sample_rate` in `[8000, 384000]` Hz, `channels` in `[1, 16]`, relative POSIX path safety (rejects `..` and macOS `._*` AppleDouble sidecars), and exact `track_id == f"{dataset_id}::{dataset_track_id}"` + uniqueness.
2. **Zero-Fabrication Guards:**
   - Rejects empty strings `""` or placeholders (`"unknown"`, `"none"`, `"n/a"`, `"anon"`) inside `artist_id` (`EMPTY_STRING_ARTIST_ID`, `FABRICATED_ARTIST_ID`) and `dataset_version` (`UNVERIFIED_DATASET_VERSION`).
   - Rejects `provenance_status == "COMPLETE"` whenever `artist_id`, `audio_sha256`, or `metadata_sha256` is null, or when `license_status == "RIGHTS_CONFLICT_HOLD"`.
   - Enforces dataset-specific artist policy: `gtzan` (`DATASET_ARTIST_POLICY["gtzan"] == "unavailable_upstream"`) passes cleanly with `artist_id=None` and `provenance_status="PARTIAL_MISSING_ARTIST_ID"`; artist-grouped datasets (`fma_small`, `magnatagatune`, `mtg_jamendo`) fail `MISSING_REQUIRED_ARTIST_ID` if `is_eligible=True` with `artist_id=None`.
   - Blocks MTG commit SHA `cafd8e20c2...` contamination on non-MTG datasets (`MTG_VERSION_CONTAMINATION`) and rejects synthetic records (`dataset_id="synthetic"`, `is_synthetic=True`, `"SYNTHETIC"` markers, `synth_track_*` prefixes) via `SYNTHETIC_RECORD_REJECTED_AS_REAL`.
3. **Independent Task Validation (`single_label` vs `multi_label`):**
   - `single_label`: requires non-empty `primary_label`, forbids compound delimiters (`|`, `;`, `,` -> `MULTIPLE_PRIMARY_LABELS`), enforces `len(labels) == 1` (`MISSING_LABELS_IN_SINGLE_LABEL` / `MULTIPLE_LABELS_IN_SINGLE_LABEL`) matching `primary_label`, and validates closed taxonomy membership via `resolve_taxonomy_vocabulary()`.
   - `multi_label`: requires ordered `list`/`tuple`/`ndarray` collection of non-empty strings, checks uniqueness **before and after normalization** (`DUPLICATE_MULTI_LABELS`), checks closed taxonomy membership (`UNKNOWN_TAXONOMY_LABEL`), rejects `labels=[]` (`EMPTY_LABEL_COLLECTION` `ERROR` in `strict`/`training`), and allows `is_eligible=False` + `validation_status="INVALID_LABELS"` + `EMPTY_LABELS` in `catalog_audit` mode strictly with `WARNING` severity (`eligible_record_count=0`).
4. **License & Eligibility Cross-Invariants:**
   - Rejects unknown enums (`license_status`, `audio_status`, `validation_status`, `provenance_status`), text-to-enum contradictions (`NoDerivatives` mapped to `ELIGIBLE_*`, `NonCommercial` with `commercial_use_allowed=True`, `CC BY` with `attribution_required=False`), `is_eligible=True` with `exclusion_reason != None`, `is_eligible=False` with missing/`NONE` exclusion reason, or `is_eligible=True` when `audio_status != "PASS"` or `validation_status != "VALIDATED"`.
   - Explicit validation modes (`strict`, `catalog_audit`, `training`): unsupported `validation_mode`, `task_type`, or malformed `taxonomy_registry` raise explicit subclasses of `CanonicalSchemaError(ValueError)`.

---

## 3. Non-Destructive Compatibility Inspection of Workspace Artifacts (`Tested and passed` Read-Only)

Executed `inspect_schema_compatibility()` read-only against existing workspace Parquet files without modifying or migrating any file on disk:

| Workspace Artifact | Rows | Detected Schema | Compatible w/ v2 | Migratable via Explicit Adapter | Unavailable / Unverified Fields Preserved Honest |
|---|---:|---|---:|---:|---|
| `data/metadata/metadata_catalog.parquet` | `55,609` | `MTG_HISTORICAL_CATALOG_V1` | `False` (`26` missing v2 cols) | `True` (read-only historical baseline) | `audio_sha256`, `metadata_sha256`, `dataset_version`, `derivatives_allowed`, `redistribution_allowed`, `provenance_status` |
| `data/processed/cache/gtzan/features.parquet` | `999` | `LEGACY_FEATURE_CACHE_V1` | `False` (`23` missing v2 cols) | `True` (after dedup-before-split) | `metadata_sha256`, `dataset_version`, `license_status`, `derivatives_allowed`, `redistribution_allowed`, `provenance_status` |
| `data/synthetic/synthetic_audio_features.parquet` | `240` | `SYNTHETIC_DEMO_FIXTURE` | `False` (`29` missing v2 cols) | **`False`** (`is_synthetic=True`) | `audio_sha256`, `metadata_sha256`, `dataset_version`, `license_status`, `derivatives_allowed`, `redistribution_allowed`, `provenance_status` |

Across all three checks: `fabricated_defaults_used = False`, `non_destructive = True`, `ready_for_v2_training = False`.

---

## 4. Deferred Schema Integration Items (`Deferred to later phases`)

- Wiring `BaseDatasetAdapter.normalize_metadata()` in `gtzan_adapter.py`, `fma_adapter.py`, `mtg_adapter.py`, and `magnatagatune_adapter.py` to output Schema v2 DataFrames (`Phase 2B.2`).
- Extending `FORBIDDEN_MODEL_COLUMNS` in `src/preprocessing/dataset_builder.py` with `NEW_FORBIDDEN_MODEL_COLUMNS_V2` (`Phase 2B.2+`).
- Persisting post-validation Parquet/manifest exports for verified FMA/GTZAN datasets (`Phase 2B.3+`).
