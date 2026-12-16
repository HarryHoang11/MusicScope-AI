# Phase 2A.7.4 — Task-Aware TrainingDatasetBuilder Specification

**Phase Status:** DESIGN-ONLY SPECIFICATION  
**Target Module:** Proposed `src/preprocessing/training_dataset_builder.py` (integrating existing `select_model_features()` in `src/preprocessing/dataset_builder.py` and `extract_and_cache_dataset_features()` in `src/feature_extraction/pipeline.py`)  

---

## 1. Builder Signature & Mode Isolation

```python
@dataclass(frozen=True)
class TrainingDatasetConfig:
    seed: int = 42
    allow_internal_poc: bool = False          # Required True ONLY for GTZAN (blocks models/trained promotion)
    exclude_nonderivatives: bool = True       # Conservative ND exclusion across CC tracks
    min_audio_duration_s: float = 10.0        # Benchmark clip length floor (matching configs/audio_config.yaml)
    target_sample_rate_hz: int = 22050
    extract_mel: bool = True
    n_mels: int = 64
    target_mel_frames: int = 128
    split_ratios: tuple[float, float, float] = (0.70, 0.15, 0.15)
    min_label_frequency: int = 5              # Multi-label train-only vocab floor
    top_k_labels: int | None = 50             # Multi-label closed-set vocab cap
    synthetic_demo: bool = False              # Explicit opt-in ONLY; NEVER auto-enabled when real audio missing
```

```python
class TrainingDatasetBuilder:
    def __init__(self, dataset_id: str, task_type: Literal["single_label", "multi_label"], config: TrainingDatasetConfig): ...
```

### Mandatory Loud-Failure & Zero-Fallback Rules
1. **Task Validation:** `task_type` MUST match `adapter.get_descriptor().task_type` (`single_label` for `gtzan`/`fma_small`; `multi_label` for `mtg_jamendo`/`magnatagatune`) unless explicit config-approved override exists -> otherwise raise `TaskMismatchError`.
2. **Disposition Validation:**
   - `dataset_id == "magnatagatune"` -> raises `LicensePolicyBlockedError("Dataset on HOLD pending license/artist-count closure")`.
   - `dataset_id == "mtg_jamendo"` -> raises `AudioUnavailableError` if audio blocked, OR `LicensePolicyBlockedError` because disposition is `HISTORICAL_REFERENCE_ONLY`.
   - `dataset_id == "gtzan"` without `config.allow_internal_poc=True` -> raises `LicensePolicyBlockedError`.
3. **Strict Synthetic Isolation:** `synthetic_demo=False` (default) MUST NEVER fall back to `data/synthetic/synthetic_audio_features.parquet`. When `synthetic_demo=True`, return strictly labeled `SYNTHETIC_DEMO_ONLY` bundle (`is_synthetic=True`, output path persistence permanently disabled).

---

## 2. Exact 15-Step Pipeline Execution Contract

| Step | Operation | Module / Method | Inputs -> Outputs | Failure / Audit Behavior |
|---:|---|---|---|---|
| **1** | Explicit Dataset Selection | `get_adapter(dataset_id)` | `dataset_id` -> concrete `BaseDatasetAdapter` | Unknown ID raises `ValueError`; checks disposition lock before data load. |
| **2** | Load Metadata | `adapter.load_metadata()` | Upstream TSV/CSV/dir -> raw catalog frame + `metadata_sha256` | Missing source files raise `AdapterSourceMissingError`. |
| **3** | Validate Metadata | `adapter.validate_metadata(raw_df)` | Raw catalog -> `MetadataValidationReport` | Critical missing schema columns raise `SchemaValidationError`. |
| **4** | Validate License Eligibility | `adapter.get_license_status(raw_df)` | Raw license field + policy flags -> rights table & `is_eligible_license` mask | Conservative ND exclusion logs exact counts (`2,809` excluded on `fma_small`); `HOLD`/`RESEARCH_ONLY_UNCLEAR_COPYRIGHT` fail loudly unless authorized POC. |
| **5** | Validate Audio Availability & Integrity | `adapter.validate_audio(norm_df, ...)` | Resolved paths -> real `AudioAuditResult` (`PASS` mask + native SR/dur/SHA-256) | Zero local `PASS` audio raises `AudioUnavailableError`. Truncated (`< 10.0s`) & decode errors logged to exclusion ledger (`FAIL_*`). |
| **6** | Normalize Canonical Schema v2 | `adapter.normalize_metadata(raw_df, val)` | Raw + audit flags -> 31-col Canonical Schema v2 `DataFrame` | Enforces unique `track_id`; forbids fabricating `artist_id` or `30.0s` durations. |
| **7** | Normalize Labels (`single_label` / `multi_label`) | `adapter.get_labels(raw_df)` + `TaskValidator` | Native labels -> validated `primary_label` or `labels: list[str]` + `taxonomy_version` | **Task A:** rejects multi-label/ambiguous rows unless explicit single-label mapping policy approved.<br>**Task B:** records empty `[]` tracks in exclusion audit (`EMPTY_LABELS`). |
| **8** | Apply Layered Duplicate Policy | `DeduplicationEngine.run(eligible_df)` | Audio-`PASS` + license-eligible rows -> conflicting-hash drops + canonical first rep per SHA-256 + similarity candidate log | **Pre-split invariant:** excludes conflicting-label SHA pairs (`metal.00058` & `rock.00016`) and excess exact-SHA duplicates BEFORE any split assignment! |
| **9** | Generate / Verify Split Assignments | `SplitManager.assign_or_verify(dedup_df)` | Deduplicated canonical rows -> `{train, validation, test}` assignments + `SplitAuditReport` | Verifies ALL 3 pairs (`train∩val`, `train∩test`, `val∩test`) on `track_id`, `artist_id` (where available), `audio_sha256`, and minimum per-class support. Any leak fails loudly (`SplitLeakageError`). |
| **10** | Extract or Retrieve Valid Features | `FeatureCacheManager.load_or_extract(...)` | `(track_id, audio_path, audio_sha256, extractor_fingerprint)` -> acoustic `65`-col `X_raw_df` + optional `mel_tensors` | Keyed strictly by `audio_sha256` & `extractor_fingerprint` (no label/split leakage into cache). Fails if extraction fails for required split rows. |
| **11** | Validate Feature Alignment | `align_and_guard_features(split_df, feat_df, mel_dict)` | Exact inner verification on `(track_id, audio_sha256)` parity & non-empty checks | Row count mismatch, unordered track IDs, missing Mel tensor (`when extract_mel=True`), NaN/Inf, or bool/forbidden columns abort build (`AlignmentError` / `TypeError` / `ValueError`). |
| **12** | Construct Matrices & Targets | `select_model_features()` + Task Target Encoder | Aligned clean rows -> **`X_train, X_val, X_test`** (`float64`, `65` `FEATURE_NAMES`), **`Mel` arrays**, **`y_train, y_val, y_test`**, train-only encoder (`LabelEncoder` or `train`-vocab `MultiLabelBinarizer` with `non_empty_mask`) | Applies `select_model_features()` fail-closed boundary (`dataset_builder.py:299`) to EVERY split matrix; ensures `non_empty_mask` filters OOV/empty multi-label targets identically across `X`, `mel`, and `y` BEFORE fitting. |
| **13** | Produce Dataset & Exclusion Audit | `adapter.get_exclusion_report()` + build summary | Input ledger + step exclusion masks -> reconciled `exclusions_audit.csv` | Asserts `eligible + excluded == total_input_records` (`0` silent drops). |
| **14** | Freeze Immutable Dataset Manifest | `write_training_manifest()` (Phase 2B runtime) | Hashes & paths -> `data/manifests/<dataset_id>_<task_type>_training_manifest.json` | Computes `manifest_sha256` binding metadata, licenses, splits, and feature cache hashes. |
| **15** | Generate Reproducibility Metadata | `build_reproducibility_record()` | Software versions, `seed`, `extractor_fingerprint`, `taxonomy_version`, `dataset_version`, `provenance_status` | Attaches complete lineage bundle consumed downstream by Model Training & Evaluation. |

---

## 3. Built Artifact Payload Schema (`BuiltTrainingDataset`)

Returned to `Trainer` / `run_dataset_benchmark()` cleanly in memory alongside frozen manifests:
- `dataset_id`, `task_type`, `taxonomy_version`, `is_synthetic: False`
- `X_train`, `X_val`, `X_test`: `pd.DataFrame` (`65` validated non-bool `FEATURE_NAMES` columns, aligned indices)
- `mel_train`, `mel_val`, `mel_test`: optional aligned `np.ndarray` (`N × 192` summaries or `(N, 64, 128)` `float16` tensors)
- `y_train`, `y_val`, `y_test`: `np.ndarray` (`(N,)` int for `single_label`; `(N, C)` int multi-hot for `multi_label`)
- `target_names`: `list[str]` (frozen from `train` only)
- `mask_audit`: exact counts of post-vocabulary `non_empty_mask` retained/dropped rows in `train/val/test`
- `manifest_sha256`, `split_audit_sha256`, `extractor_fingerprint`, `features_sha256`, `mel_npz_sha256`
- `provenance`: full Schema v2 provenance & license compliance summary (preventing promotion when `dataset_disposition != "ELIGIBLE"`).
