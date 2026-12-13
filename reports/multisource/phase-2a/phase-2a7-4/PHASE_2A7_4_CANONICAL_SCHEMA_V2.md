# Phase 2A.7.4 — Canonical Schema v2 Specification

**Phase Status:** DESIGN-ONLY SPECIFICATION  
**Target Replacement Baseline:** `src/data/adapters/base_adapter.py:STANDARD_METADATA_COLUMNS` (`15` columns) + `src/preprocessing/dataset_builder.py:build_verified_metadata_catalog()` (`24` MTG columns)  

---

## 1. Design Principles & Non-Fabrication Guarantee

1. **Verified Current Defect:** `STANDARD_METADATA_COLUMNS` (`15` columns) omits cryptographic digests, version/provenance chain, fine-grained rights booleans, eligibility audit flags, and multi-label collection semantics, while `GTZANAdapter.load_metadata():166` defaults missing duration to `30.0` and `MTGJamendoAdapter.load_metadata():85` fails to read `"duration_seconds"` (`100% NaN`).
2. **Strict Non-Fabrication Invariant:** If a source dataset lacks `artist_id` (`gtzan`), `album_id`, or local decoded audio (`fma_small`, `magnatagatune`, `mtg_jamendo`), Canonical Schema v2 MUST store `None`/`pd.NA` (or empty audio validation state `MISSING`), **NEVER** synthetic placeholders or hardcoded `30.0s` durations.

---

## 2. Canonical Schema v2 Field Specification (`30 Columns`)

### Group A — Identity (`5` Columns)
| Column | Logical Type / Arrow-Pandas Dtype | Nullable | Allowed Values / Format Constraint | Uniqueness & Validation Rule |
|---|---|---|---|---|
| `track_id` | `string` (UTF-8) | **No** | Deterministic canonical composite ID `<dataset_id>::<dataset_track_id>` (e.g., `gtzan::blues.00000`, `fma_small::000002`) | **Strictly UNIQUE** across entire normalized dataset (`duplicated().sum() == 0`). Non-empty. |
| `dataset_id` | `string` | **No** | Registry enum: `{"mtg_jamendo", "gtzan", "fma_small", "magnatagatune"}` | Constant per dataset catalog; verified against requested `dataset_id`. |
| `dataset_track_id` | `string` | **No** | Native identifier preserved verbatim (`track_0000001`, `blues.00000`, `2`, `clip_id`) | Unique per `(dataset_id, dataset_track_id)`. |
| `artist_id` | `string` | **Yes (`None`)** | Source artist ID (`track_...`/`artist_...`, FMA integer ID, Magna `mtt_art_<12hex>`); `None` ONLY when absent upstream (`gtzan`) | Never empty string `""` masked as valid group; explicit `artist_id_available` derived cleanly via `.notna()`. |
| `album_id` | `string` | **Yes (`None`)** | Source album identifier when provided (`MTG`, optional `FMA`); else `None` | Must not be synthesized from filenames. |

### Group B — Audio (`7` Columns)
| Column | Logical Type / Dtype | Nullable | Allowed Values / Constraints | Validation Rule |
|---|---|---|---|---|
| `audio_path` | `string` | **Yes (`None`)** | POSIX-normalized relative path (relative to dataset root) or resolved verified `Path` string; `None` if audio file absent | Must resolve inside configured dataset root (no `..` escape). Sidecars (`._*`) blocked prior to row emission. |
| `audio_sha256` | `string` | **Yes (`None`)** | Lowercase 64-hex SHA-256 digest of **raw audio file bytes**; `None` only when audio unverified/missing | Computed lazily/verified by `validate_audio()`; primary key for Layer-1 deduplication. |
| `audio_size_bytes` | `Int64` (nullable int) | **Yes (`pd.NA`)** | Integer `>= 0` (`> 0` for valid audio) | Must equal `stat().st_size`; `0` triggers `audio_status = "FAIL_EMPTY"`. |
| `duration_seconds` | `Float64` (nullable float) | **Yes (`pd.NA`)** | Positive finite float `> 0.0`; prefer decoded header duration when local audio exists, else documented metadata duration | **Never** fabricate `30.0` when metadata & audio are both absent; record difference against metadata in exclusion check if `|decoded - meta| > tolerance`. |
| `sample_rate` | `Int64` | **Yes (`pd.NA`)** | Native file sample rate in Hz (`> 0`, e.g. `22050`, `44100`, `16000`) | Captured from SoundFile/decoder header (`None` if audio absent or `FAIL_SOUNDFILE_DECODE`). |
| `channels` | `Int64` | **Yes (`pd.NA`)** | Native channel count (`1`, `2`, etc., `> 0`) | Captured from decoder header. |
| `audio_status` | `string` | **No** | Enum: `{"PASS", "MISSING", "FAIL_EMPTY", "FAIL_CHECKSUM", "FAIL_SOUNDFILE_DECODE", "FAIL_LIBROSA_DECODE", "FAIL_NAN_INF", "FAIL_TRUNCATED", "UNVERIFIED"}` | TrainingDatasetBuilder permits ONLY `"PASS"`. `"MISSING"` or `"UNVERIFIED"` cannot pass training gates. |

### Group C — Labels (`5` Columns)
| Column | Logical Type / Dtype | Nullable | Allowed Values / Constraints | Validation Rule |
|---|---|---|---|---|
| `primary_label` | `string` | **Yes (`None`)** | Single canonical genre token (`single_label` mandatory non-null; for `multi_label`, deterministic first sorted tag or `None` if unlabeled/non-exclusive) | MUST NOT silently promote one arbitrary tag of a multi-label track into a `single_label` training ground-truth target without mapping policy. |
| `labels` | `list<string>` (Parquet list; JSON string array when serialized to CSV) | **No** (`[]` empty list allowed for unlabeled/audit rows) | Normalized lowercase/stripped list preserving original tag tokens (`["blues"]` for `single_label`; `["guitar", "rock"]` for `multi_label`; `[]` if zero tags) | Preserves original collection (`len(labels) == 1` enforced for eligible `single_label` tasks). Unknown/empty behavior defined by task builder. |
| `label_source` | `string` | **No** | Exact field/origin (e.g., `"directory_name"`, `"fma_tracks.track.genre_top"`, `"magnatagatune.annotations_final"`, `"mtg.autotagging_tsv"`) | Traceable back to raw source column. |
| `taxonomy_version` | `string` | **No** | e.g., `"gtzan_10_genres@v1"`, `"fma_small_8_top_genres@v1"`, `"magnatagatune_188_tags@v1"`, `"mtg_jamendo_87_genres@cafd8e20c2"` | Immutable dataset taxonomy tag; prevents cross-taxonomy mixing. |
| `label_mapping_version` | `string` | **No** | Semantic mapping ID (default `"native_identity@v1"` when unmapped, or `"custom_map@vX"` if explicit verified remapping applied) | Any label renaming/normalization step must bump version & log before/after mapping. |

### Group D — Dataset Provenance & Rights (`10` Columns)
| Column | Logical Type / Dtype | Nullable | Allowed Values / Constraints | Validation Rule |
|---|---|---|---|---|
| `source_dataset` | `string` | **No** | Human/official source identifier (`"GTZAN Genre Collection (HF marsyas/gtzan)"`, `"FMA Small (Defferrard et al.)"`, etc.) | Must reflect actual disk origin. |
| `dataset_version` | `string` | **No** | Immutable snapshot version (archive SHA-256/SHA-1 or upstream Git commit SHA — NEVER MTG commit unless `dataset_id == "mtg_jamendo"`) | Validated against registry/manifest digest. |
| `source_record_id` | `string` | **No** | Exact upstream row key, line index, or relative path inside upstream archive (`"genres/jazz/jazz.00054.wav"`, `"tracks.csv:2"`, etc.) | Required for row-level audit traceability. |
| `metadata_sha256` | `string` | **No** | Lowercase 64-hex SHA-256 of the primary upstream metadata file/archive used to produce the row (or manifest digest for directory-discovered GTZAN) | Detects upstream metadata edits transparently. |
| `license_id` | `string` | **No** | Raw upstream license string preserved verbatim (e.g. `"CC BY-NC-SA 4.0"`, `"Attribution-NonCommercial-NoDerivatives 4.0"`, `"UNLICENSED_ACADEMIC_BENCHMARK"`) | Never overwritten cleanly; preserved alongside normalized decision. |
| `license_status` | `string` | **No** | Enum: `{"ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA", "EXCLUDED_ND", "EXCLUDED_UNKNOWN_OR_OTHER", "RESEARCH_ONLY_UNCLEAR_COPYRIGHT", "RIGHTS_CONFLICT_HOLD"}` | Conservative compliance classifies ND/Unknown/Conflict as non-eligible for standard release. |
| `attribution_required` | `bool` | **No** | Explicit boolean | True for CC BY* / Magnatune / etc.; False only if verified `CC0` / `Public Domain`. |
| `commercial_use_allowed` | `bool` | **No** | Explicit boolean | False for `NC`, `RESEARCH_ONLY_*`, `HOLD`. |
| `derivatives_allowed` | `bool` | **No** | Explicit boolean | **False** for `CC BY-ND`, `CC BY-NC-ND`, unclear copyright (`gtzan`), or `HOLD`. Training on extracted feature/weight derivatives respects this flag. |
| `redistribution_allowed` | `bool` | **No** | Explicit boolean | False for raw copyrighted/unclear/NC research audio; public model weights require explicit review. |

### Group E — Eligibility & Audit (`4` Columns -> Total `31` Columns; wait: `5+7+5+10+4 = 31` Columns! Verify arithmetic!)
*(Wait — let's double-check Section 5 list: Identity `5` + Audio `7` + Labels `5` + Provenance `10` + Eligibility `4` = **`31` Canonical Columns**! Exact count verified: `5+7+5+10+4 = 31`.)*

| Column | Logical Type / Dtype | Nullable | Allowed Values / Constraints | Validation Rule |
|---|---|---|---|---|
| `is_eligible` | `bool` | **No** | Explicit boolean (`True` only if metadata valid, labels valid for task, license permitted by policy, audio `PASS`, and canonical representative if deduplicated) | Training matrices built STRICTLY from `is_eligible == True` rows (`is_eligible` MUST belong to `FORBIDDEN_MODEL_COLUMNS`). |
| `exclusion_reason` | `string` | **Yes (`None`)** | Semicolon-joined deterministic reason codes when `is_eligible == False`, e.g. `NONE` / `None` when eligible, else `{CORRUPT_AUDIO, MISSING_AUDIO, EMPTY_LABELS, AMBIGUOUS_MULTI_LABEL_FOR_SINGLE_TASK, LICENSE_ND_RESTRICTED, LICENSE_HOLD_OR_UNCLEAR, EXACT_SHA_DUPLICATE, CONFLICTING_LABEL_SHA, SHORT_DURATION}` | Zero silent drops: every upstream record appears in normalized audit with either `is_eligible=True` or non-empty `exclusion_reason`. |
| `validation_status` | `string` | **No** | Enum: `{"VALIDATED", "INVALID_METADATA", "INVALID_AUDIO", "INVALID_LABELS", "PENDING_AUDIO_CHECK"}` | Tracks validation pipeline state cleanly. |
| `provenance_status` | `string` | **No** | Enum: `{"COMPLETE", "PARTIAL_MISSING_ARTIST_ID", "PARTIAL_MISSING_AUDIO_HASH", "HOLD_UNVERIFIED"}` | `gtzan` permanently receives `"PARTIAL_MISSING_ARTIST_ID"` rather than `"COMPLETE"`. |

---

## 3. Feature Leakage Firewall Update Required (`FORBIDDEN_MODEL_COLUMNS`)

**Verified Existing Behavior:** `src/preprocessing/dataset_builder.py:31-76` enforces `FORBIDDEN_MODEL_COLUMNS` and strict `ALLOWED_MODEL_FEATURE_COLUMNS` (`FEATURE_NAMES` = `65`).  
**Required Implementation for Phase 2B+:** Add ALL new Schema v2 columns (`dataset_track_id`, `audio_status`, `labels`, `label_source`, `taxonomy_version`, `label_mapping_version`, `source_dataset`, `dataset_version`, `source_record_id`, `metadata_sha256`, `license_id`, `license_status`, `attribution_required`, `commercial_use_allowed`, `derivatives_allowed`, `redistribution_allowed`, `is_eligible`, `exclusion_reason`, `validation_status`, `provenance_status`, `sample_rate`, `channels`) into `FORBIDDEN_MODEL_COLUMNS` so `select_model_features()` fails closed on any leak or proxy. *(Note: boolean/string columns are also already blocked by `assert_numeric_non_boolean_features()`.)*

---

## 4. Legacy Schema Migration Mapping

| Legacy Field (`STANDARD_METADATA_COLUMNS` 15 cols / `metadata_catalog.parquet`) | Canonical Schema v2 Field(s) | Migration Rule |
|---|---|---|
| `track_id` | `dataset_track_id` & `track_id` | Prefix with `<dataset_id>::` for globally unambiguous `track_id`, keep raw in `dataset_track_id`. |
| `artist_id` | `artist_id` | Convert `""` (empty GTZAN string) -> explicit `None` + set `provenance_status = "PARTIAL_MISSING_ARTIST_ID"`. |
| `audio_path` | `audio_path` | Normalize path separators (`/` relative to dataset root where stored) and verify non-existence -> `audio_status = "MISSING"`. |
| `duration_seconds` | `duration_seconds` | Fix `mtg_adapter.py:85` (`"duration"` -> `"duration_seconds"`); remove hardcoded `30.0` fallback in `gtzan_adapter.py:166`. |
| `target_labels` (`"a\|b"`) | `labels` (`list[str]`) | Split on `\|`/`|` filtering whitespace without losing track rows; retain empty as `[]` with `exclusion_reason="EMPTY_LABELS"`. |
| `taxonomy_name` | `taxonomy_version` | Append `@v1` (or commit/tag version). |
| `split` | Moved out of Schema v2 (`split_assignments`) | Decoupled from canonical track schema (`TrainingDatasetBuilder` attaches split manifests post-dedup rather than baking unstable splits into metadata!). |
| `license_info` | `license_id`, `license_status`, rights booleans | Preserve raw `license_info` in `license_id`, derive booleans deterministically without overwriting original text. |
| `is_corrupted` / `corruption_reason` | `audio_status`, `validation_status`, `exclusion_reason` | Map decoder error tokens directly (`FAIL_SOUNDFILE_DECODE` -> `audio_status` & `exclusion_reason="CORRUPT_AUDIO"`). |
