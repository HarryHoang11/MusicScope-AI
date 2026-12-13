# Phase 2A.7.4 — Dataset Adapter Contract v2 Specification

**Phase Status:** DESIGN-ONLY SPECIFICATION  
**Existing Modules Covered:** `src/data/adapters/{base_adapter,dataset_registry,mtg_adapter,gtzan_adapter,fma_adapter,magnatagatune_adapter}.py`  

---

## 1. Contract Overview & Mandatory Fail-Closed Guarantees

Every dataset adapter (`MTGJamendoAdapter`, `GTZANAdapter`, `FMAAdapter`, `MagnaTagATuneAdapter`) MUST be instantiated explicitly via `get_adapter(dataset_id, root_dir=..., policy_config=...)` and satisfy an 8-method programmatic contract replacing ad-hoc scripts and silent filtering.

### Non-Silent Behavior Prohibitions
No adapter implementation may ever silently:
1. Substitute `data/synthetic/synthetic_audio_features.parquet` when real files are absent (`SyntheticSubstitutionError`).
2. Treat unverified/missing audio paths as `"PASS"` (`audio_status="MISSING"` or `"UNVERIFIED"` must block real training).
3. Bypass license restrictions (`ND`, `HOLD`, `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` must be materialized cleanly in `license_status` and exclusion logs).
4. Drop invalid, corrupted, unlabeled, or duplicate records without emitting them in `get_exclusion_report()`.
5. Remap or merge labels without recording explicit `label_mapping_version` and preserving raw source labels.
6. Perform filesystem cache writes inside read-only audit/import calls without explicit `write_cache=True` parameter (closing side-effect hazard noted in existing `gtzan_adapter.py:139,263` & `fma_adapter.py:158`).

### Canonical Exception Hierarchy
- `AdapterError(RuntimeError)`: Base adapter failure.
- `AdapterSourceMissingError(AdapterError)`: Required upstream metadata/catalog file missing on disk.
- `SchemaValidationError(AdapterError)`: Raw metadata schema/header violates dataset expectation.
- `LicensePolicyBlockedError(AdapterError)`: Attempt to build production dataset from `HOLD` (`magnatagatune`), `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` (`gtzan` without `allow_internal_poc=True`), or missing rights.
- `AudioUnavailableError(AdapterError)`: Audio validation/training requested when zero verified audio exists locally.

---

## 2. Standard 8-Method Adapter Contract Specification

| Method | Signature | Responsibilities | Return Schema / Side Effects | Failure & Exception Behavior |
|---|---|---|---|---|
| **1. `load_metadata()`** | `load_metadata(self) -> RawCatalogFrame` | Read verbatim upstream metadata sources (`TSV`, MultiIndex CSV, directory audio tree, MIRG CSVs) **without filtering out invalid/corrupt/unlabeled rows** and without mutating labels or assigning ML splits. | Wrapper dataclass / `pd.DataFrame` containing raw columns + `source_record_id` + `metadata_sha256` snapshot. Zero disk writes. | Raises `AdapterSourceMissingError` cleanly if core metadata missing (when `strict=True`, or returns explicit `MetadataValidationReport` status `MISSING` in inspection mode). |
| **2. `validate_metadata()`** | `validate_metadata(self, raw_df: pd.DataFrame) -> MetadataValidationReport` | Validate expected columns/types, duplicate `dataset_track_id`s, non-null IDs, duration sanity (`> 0` where present), label presence, and source digest verification against expected registry hashes (`EXPECTED_*_HASHES`). | `MetadataValidationReport`: `{dataset_id, status: PASS\|WARN\|FAIL, total_rows, malformed_rows, duplicate_id_count, missing_label_count, missing_artist_count, source_hashes_ok, details_df}`. Read-only. | Emits per-row validation errors; critical schema mismatch raises `SchemaValidationError`. |
| **3. `normalize_metadata()`** | `normalize_metadata(self, raw_df: pd.DataFrame, validation: MetadataValidationReport) -> pd.DataFrame` | Convert validated raw data into **Canonical Schema v2 (`31` columns)** preserving ALL upstream records (assigning `None` where unavailable, e.g. GTZAN `artist_id`), integrating outputs of `get_labels()`, `get_license_status()`, and `get_provenance()`. Marks corrupt/excluded records with codes rather than deleting rows silently. | Exact 31-column Canonical Schema v2 `pd.DataFrame` checked against Pandera/column-dtype validator. | Raises `SchemaValidationError` if output violates uniqueness on `track_id` or contains invalid enum values. |
| **4. `validate_audio()`** | `validate_audio(self, norm_df: pd.DataFrame, *, max_checks: int \| None = None, verify_sha256: bool = True, read_only: bool = True) -> AudioAuditResult` | Inspect resolved `audio_path` via `src/audio/validator.py`: file existence, byte size > 0, `audio_sha256`, SoundFile native SR/channels/duration, Librosa decode finite waveform check, min duration (`10.0s` benchmark default). Reject macOS `._*` sidecars explicitly. Updates `audio_status`, `audio_sha256`, `audio_size_bytes`, `sample_rate`, `channels`, `duration_seconds`. | `AudioAuditResult`: `{dataset_id, audio_available, checked_count, valid_count, missing_count, corrupted_count, sr_distribution, duplicate_sha_groups, updated_df, failures_df}`. Does **NOT** overwrite cache JSON unless caller explicitly opts in (`read_only=False`). | Raises `AudioUnavailableError` if `require_audio=True` and `valid_count == 0`. Never treats `MISSING` files as `PASS`. |
| **5. `get_labels()`** | `get_labels(self, raw_df: pd.DataFrame) -> LabelExtractionResult` | Extract task-appropriate labels preserving native taxonomy (`single_label`: `primary_label`, single-item `labels`; `multi_label`: normalized list `labels`, empty `[]` flagged, deterministic tag sorting). No taxonomy merging. | `LabelExtractionResult`: `{task_type, taxonomy_version, label_mapping_version, primary_series, labels_series, label_counts, empty_label_mask, conflicting_label_mask}`. | Flags missing or conflicting multi-label-in-single-label records explicitly via masks (`AMBIGUOUS_MULTI_LABEL_FOR_SINGLE_TASK` / `EMPTY_LABELS`). |
| **6. `get_provenance()`** | `get_provenance(self, norm_df: pd.DataFrame \| None = None) -> DatasetProvenanceRecord` | Collect verified source URLs, official vs mirror origin disclosure, archive/metadata SHA-256/SHA-1 hashes, `dataset_version`, known scientific caveats (e.g., GTZAN repeats, Magna folder leak), and `provenance_status`. | `DatasetProvenanceRecord`: JSON-serializable object containing source digests, caveats list, retrieval timestamps, mirror status. | Raises `AdapterError` if provenance checksum mismatch against official verified hashes is detected unless explicitly acknowledged. |
| **7. `get_license_status()`** | `get_license_status(self, raw_df: pd.DataFrame) -> LicenseAuditResult` | Evaluate dataset-level and per-track licenses conservatively (`src/ingestion/licenses.py` parity): map raw strings -> `license_status` + `attribution_required` + `commercial_use_allowed` + `derivatives_allowed` + `redistribution_allowed`. Enforces disposition gate (`INTERNAL_POC_ONLY`, `CONDITIONAL_RESEARCH_CANDIDATE`, `HOLD`, `HISTORICAL_REFERENCE_ONLY`). | `LicenseAuditResult`: `{dataset_disposition, policy_version, summary_counts, per_track_rights_df, blockers: list[str]}`. | Marks `HOLD`, `ND`/`NC-ND`, `Unknown`, and `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` ineligible for standard distribution (`redistribution_allowed=False`, `derivatives_allowed=False`). |
| **8. `get_exclusion_report()`** | `get_exclusion_report(self, norm_df: pd.DataFrame, stage_logs: dict[str, Any] \| None = None) -> ExclusionReport` | Aggregate EVERY record dropped or flagged across validation, labeling, license gating, missing/corrupt audio, and deduplication, reconciling exact input count = eligible count + excluded count (`0` unaccounted rows). | `ExclusionReport`: `{dataset_id, total_input_records, eligible_records, excluded_records, reconciliation_ok: bool, counts_by_reason: dict[str, int], excluded_rows_df}`. | Raises `AssertionError` / `AdapterError` if `eligible_records + excluded_records != total_input_records`. |

---

## 3. Dataset-Specific Adapter Implementation Requirements (For Phase 2B+)

1. **`MTGJamendoAdapter` (`src/data/adapters/mtg_adapter.py`):**
   - **Verified bug to fix:** Replace `work.get("duration")` with `"duration_seconds"` (`L85`) so `36,367` durations parse cleanly instead of `NaN`.
   - Enforce read-only `HISTORICAL_REFERENCE_ONLY` disposition; surface `data/splits/split_audit.json` `25` cross-split SHA duplicate groups (`62` tracks) in `leakage_warnings` & `get_exclusion_report()`.
2. **`GTZANAdapter` (`src/data/adapters/gtzan_adapter.py`):**
   - Enforce `INTERNAL_POC_ONLY` disposition (`LicensePolicyBlockedError` unless `allow_internal_poc=True`).
   - **CRITICAL FIX:** Remove premature `assign_artist_grouped_splits()` from metadata loading (`L182-188`) — split generation moves exclusively post-deduplication into `TrainingDatasetBuilder` / Split Manager!
   - Remove hardcoded `30.0` duration fallback (`L166`); source durations strictly from SoundFile validation (`None` if unverified). Log `jazz/jazz.00054.wav`, `1,000` AppleDouble sidecars, and all `14` exact-SHA duplicate pairs in `get_exclusion_report()`.
3. **`FMAAdapter` (`src/data/adapters/fma_adapter.py`):**
   - Enforce `CONDITIONAL_RESEARCH_CANDIDATE`: implement conservative per-track CC license classifier (`get_license_status()`) excluding `2,786` ND/NC-ND + `23` Art Libre/CC-Unknown/Sampling+/Music Sharing (`2,809` tracks) while preserving raw strings in `license_id`.
   - Fix `inspect_status()` (`L219-223`) to check ALL 3 split pairs (`train∩val`, `train∩test`, `val∩test`) + forbid reading `echonest.csv` or `features.csv`.
   - Require explicit `write_cache=False` default inside `_cached_digest()`.
4. **`MagnaTagATuneAdapter` (`src/data/adapters/magnatagatune_adapter.py`):**
   - Default `HOLD` disposition (`LicensePolicyBlockedError` until owner rights review closes + audio downloaded).
   - Export `4,221` empty-tag clips explicitly in `get_exclusion_report()` (`EMPTY_LABELS`), retain `GroupShuffleSplit` replacement for `45`-artist folder leak, and surface `16,000 Hz` sample rate in provenance.
