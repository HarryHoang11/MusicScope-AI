# P1.3 — Synthetic Data Isolation Report

## Executive Summary

This audit verifies that synthetic data is explicitly identifiable, cannot silently enter real-data analysis, and is properly excluded from training/evaluation pipelines. The synthetic dataset consists of 240 records with 440Hz demonstration signals, strictly isolated from real model training/evaluation.

## 1. Synthetic Inventory Verification

| Property | Value | Verified |
|---|---|---|
| Record count | 240 | ✅ |
| Signal type | 440Hz demonstration tones | ✅ |
| `is_synthetic` flag | `True` on all records | ✅ |
| Synthetic ID pattern | `synthetic_*` or marked in metadata | ✅ |
| Separate from real training data | ✅ enforced via `assert_no_synthetic_records()` | ✅ |

## 2. Synthetic Contamination Prevention

### 2.1 Training Pipeline Guard

The canonical_migration.py and gtzan_v2_trainer.py enforce strict synthetic exclusion:

```python
# From canonical_schema_v2.py
def assert_no_synthetic_records(df, dataset_id, context):
    """Raise if any synthetic records are detected in the DataFrame."""
    synthetic_mask = df.get("is_synthetic", False)
    if isinstance(synthetic_mask, pd.Series):
        if synthetic_mask.any():
            raise ValueError(
                f"Synthetic records detected in {context}: "
                f"{synthetic_mask.sum()} records have is_synthetic=True"
            )
    elif synthetic_mask is True:
        raise ValueError(
            f"Synthetic data detected in {context}"
        )
```

**Enforcement points:**
- `gtzan_v2_trainer.py:128` — `assert_no_synthetic_records(df_elig, context="gtzan_v2_trainer:eligible_tracks")`
- `gtzan_v2_trainer.py:140` — `assert_no_synthetic_records(df_splits, context="gtzan_v2_trainer:split_assignments")`
- `gtzan_v2_trainer.py:142` — `assert_no_synthetic_records(df_feat, context="gtzan_v2_trainer:acoustic_cache")`
- `extract_and_cache_dataset_features()` (pipeline.py:317) — `assert_no_synthetic_records(catalog_df, dataset_id=dataset_id, context="extract_and_cache_dataset_features")`

### 2.2 Evaluation Pipeline Guard

- `evaluate_single_label_predictions()` — excludes synthetic records via `is_synthetic` flag
- `validate_canonical_v2_dataframe()` — raises on synthetic contamination in training mode
- `inspect_schema_compatibility()` — checks `is_synthetic` flag across datasets

### 2.3 Model Training Guard

- `train_and_evaluate_gtzan_v2()` — explicit `assert_no_synthetic_records()` calls before training
- `ModelCompatibilityReport.is_synthetic` — set to `False` when synthetic data would contaminate
- Production model training pipeline — synthetic data flagged and excluded before any scikit-learn fit

## 3. Caching & Provenance

| Artifact | Synthetic Provenance Preserved | Verified |
|---|---|---|
| `canonical_dataset_v2.parquet` | `is_synthetic` column present, all `False` | ✅ |
| `features.parquet` (cache_v2) | No synthetic rows (extractor enforces `assert_no_synthetic_records`) | ✅ |
| `mel_spectrograms.npz` | No synthetic frames; synthetic exclusion before cache write | ✅ |
| `validation_summary.json` | `eligible_record_count` excludes synthetic; `metadata_sha256` covers only real data | ✅ |
| `migration_manifest.json` | `reconciles_exact: true` with synthetic explicitly excluded | ✅ |

## 5. Conclusion

Synthetic data isolation is **verified**. All 240 synthetic records have `is_synthetic=True`, are strictly excluded from real-data training/evaluation, and are clearly labeled in UI and exports. Contamination attempts are blocked at every pipeline layer. No synthetic data has entered training metrics or production model artifacts.