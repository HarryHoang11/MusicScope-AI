# Phase 2A.7.3 — Model Retraining, Evaluation & Governance Plan

**Scope:** Design specification for Sections `16.7` (Model Training Migration), `16.8` (Model Evaluation Migration), `16.9` (Artifact Separation), and `16.11` (Final Acceptance Conditions)  
**Target Modules:** `src/classification/benchmark.py`, `src/classification/multilabel.py`, `src/evaluation/metrics.py`, `src/reporting/generator.py`, `src/services/research_report_generator.py`, `pages/08_Genre_Classification.py`, `pages/09_Model_Evaluation.py`, `configs/model_config.yaml`  
**Mode:** Strictly Read-Only Planning Document (No training run, no model overwrite)  

---

## 1. Current Model Artifact & Governance Status

- **`models/trained/`:** Empty (no production-verified trained MTG-Jamendo model exists; `trained_model_available=False` in `src/config.py:139`).
- **`models/experiments/gtzan/`:** Contains a pre-migration single-label GTZAN benchmark snapshot (`trained_at_utc = 2026-12-05T09:54:50.636808+00:00`) created by `run_dataset_benchmark()` under `musicscope_fe_v2_65f_mel64`:
  - `LinearSVC_Calibrated` selected on validation (`val_macro_f1 = 0.7268`, `test_macro_f1 = 0.6898`, `test_accuracy = 0.7047`).
  - `RandomForest`: `val_macro_f1 = 0.6756`, `test_macro_f1 = 0.7307`, `test_accuracy = 0.7315`.
  - `LogisticRegression`: `val_macro_f1 = 0.7108`, `test_macro_f1 = 0.6823`, `test_accuracy = 0.6913`.
  - `MelSpectrogramMLP`: `val_macro_f1 = 0.4944`, `test_macro_f1 = 0.5286`, `test_accuracy = 0.5302`.
  - `DummyPriorBaseline`: `test_accuracy = 0.1007`.
- **Why `models/experiments/gtzan/` MUST be classified `PRE_MIGRATION_PROTOTYPE` (and NOT treated as finished migration):**
  1. `model_config.json` & `model_bundle.joblib` lack `source_version`, `input_manifest_sha256`, `features_sha256`, `split_audit_sha256`, `cache_schema_version`, hyperparameters, training duration, artifact self-SHA-256, and `license_status` (`RESEARCH_ONLY_UNCLEAR_COPYRIGHT`).
  2. Trained from `features.parquet` before pre-split deduplication (post-hoc dedup reduced `999` -> `984` inside `benchmark.py`, breaking split stability relative to frozen clean split manifests).
  3. Built under `allow_synthetic=False`, setting `"verified_real_data": True` in `model_bundle.joblib` without encoding non-redistributable / POC copyright constraints or `artist_disjoint_verified: False`.

---

## 2. Model Training & Hyperparameter Migration Design (Section 16.7)

### 2.1 Do Current Models & Hyperparameters Remain Appropriate?
| Dataset Scenario | Pipeline Candidates (`benchmark.py` / `multilabel.py`) | Suitability & Required Adjustments |
|---|---|---|
| **GTZAN** (POC: ~`688` train rows, `10` classes, ~`69` rows/class) | `DummyPriorBaseline`, `LogisticRegression`, `RandomForestClassifier(200)`, `CalibratedClassifierCV(LinearSVC)`, `MLPClassifier(128, 64)` on `192`-D Mel summary | **Adjustment needed:** `MLPClassifier(128, 64)` over `192`-D Mel summaries (`~33k` parameters on `688` samples!) underperformed (`test_macro_f1 = 0.5286` vs `0.6898`/`0.7307`), and `LogisticRegression(C=1.0)`/`LinearSVC` should use explicit validation-tuned regularization grid (`C in [0.05, 0.1, 1.0]`) without touching the test set. Keep `SimpleImputer(strategy="median")` + `StandardScaler` fit strictly inside `Pipeline`. |
| **FMA Small** (Target replacement: `~5,191` Non-ND CC tracks across `8` classes, `train ~ 4,150`) | Same 5 single-label pipelines (+ optional gated `XGBoost` / `PyTorch` CNN only when installed and explicitly enabled) | Scale well to `4k+` rows. Verify class weighting (`class_weight="balanced"` option) if ND-license filtering introduces mild imbalance across the `8` top genres; enforce artist-disjoint `set.split` (`0` artist overlap). |
| **Multi-label Datasets** (`MagnaTagATune` if unblocked, or `MTG-Jamendo` if audio returns) | `DummyPriorBaseline_OVR`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR`, `MelSpectrogramMLP_OVR` | **Bug fix required (`benchmark.py:437`):** keep `DummyPriorBaseline_OVR` fixed at threshold `0.5` (`multilabel.py:264` already does this; `benchmark.py` currently threshold-tunes the dummy baseline on validation!). Maintain strict **train-only closed-set vocabulary** (`top_k`, `min_support`), **`non_empty_mask` alignment** across tabular + Mel matrices, and **validation-only per-label threshold optimization**. |

### 2.2 Strict Separation Between MTG Gate & Replacement Training
1. Replace `multilabel.py:208` `inspect_platform_status()` MTG-only gate with explicit `DatasetTrainingPolicy` verification:
   - Requires verified non-empty `TrainingDatasetBuilder` output + passing `<dataset_id>_split_audit.json` (`PASS`).
   - Refuses `synthetic` fixtures from artifact persistence (`save_artifacts` ignored / raises `RuntimeError` into `models/`).
   - Never loads or reuses any MTG weights/artifacts (`models/trained/` remains empty of MTG models).
   - Explicitly separates **Experiment POC persistence (`models/experiments/<dataset_id>/`)** from **Production Research persistence (`models/trained/<dataset_id>/`)**:
     - Datasets with `license_status != "ELIGIBLE_CC"` or `artist_disjoint_verified == False` (including `GTZAN`) are **blocked from `models/trained/` promotion** and tagged `artifact_tier = "INTERNAL_POC_EXPERIMENT"` inside `models/experiments/<dataset_id>/`.

### 2.3 Mandatory Training & Model Provenance Contract
Every clean training run MUST persist inside BOTH `model_config.json` and `model_bundle.joblib` (plus summary in `evaluation_report.json`):

```json
{
  "dataset_id": "<dataset_id>",
  "dataset_version": "<archive/metadata SHA-256 or SHA-1>",
  "origin_classification": "REAL_RESEARCH_MODEL | INTERNAL_POC_NON_REDISTRIBUTABLE",
  "license_status": "ELIGIBLE_CC | RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
  "artist_disjoint_verified": true,
  "taxonomy_name": "<native_taxonomy_id>",
  "task_type": "single_label | multi_label",
  "feature_schema_id": "librosa_v1_65f",
  "cache_schema_version": "musicscope_fe_v3_65f_mel64",
  "extractor_fingerprint": "<16-hex>",
  "features_parquet_sha256": "<64-hex>",
  "mel_npz_sha256": "<64-hex | null>",
  "split_audit_sha256": "<64-hex>",
  "training_manifest_sha256": "<64-hex>",
  "random_seed": 42,
  "hyperparameters": { "...": "exact sklearn get_params()" },
  "tuned_thresholds": { "...": "validation-only floats for multi_label, null for single_label" },
  "training_duration_seconds": { "LinearSVC_Calibrated": 1.23 },
  "software_dependencies": {
    "python": "3.14.8",
    "scikit_learn": "...",
    "numpy": "...",
    "pandas": "...",
    "librosa": "...",
    "joblib": "..."
  },
  "artifact_bundle_sha256": "<computed self-hash recorded in report/sidecar>"
}
```
And fix `src/reporting/generator.py:32` (`build_provenance_record`) + `src/services/research_report_generator.py` so exported reports/CSVs record the actual `source_dataset` and `dataset_version` instead of unconditionally stamping `OFFICIAL_COMMIT_SHA` (`cafd8e20c2...`).

---

## 3. Model Evaluation Migration Plan (Section 16.8)

### 3.1 Single-Label vs Multi-Label Evaluation Parity
1. **Single-label (`GTZAN`, `FMA Small`):** Continue `evaluate_single_label_predictions()` (`src/evaluation/metrics.py:95-151`): Accuracy, Balanced Accuracy, Micro/Macro/Weighted F1, Macro Precision/Recall, mAP (`predict_proba`), per-class precision/recall/F1/AP, and full $C \times C$ `confusion_matrix`.
2. **Multi-label (`MagnaTagATune`, `MTG` when unblocked):** Close existing gap in `src/classification/benchmark.py:445-452` by computing & persisting ALL metrics required by Section 16.8 using `src/evaluation/metrics.py`:
   - Aggregate: `micro_f1`, `macro_f1`, `weighted_f1`, `micro_precision`, `macro_precision`, `micro_recall`, `macro_recall`, `hamming_loss`, `subset_accuracy`, `map`.
   - Per-class table: `per_label_df` (`support`, `predicted_positives`, `precision`, `recall`, `f1`, `average_precision`, `tp/fp/fn/tn`).
   - Precision-Recall curves: `pr_curves` per label.
   - Threshold sensitivity: `compute_threshold_sensitivity()` on `0.1..0.8` grid.
   - Held-out uncertainty (diagnostic only, post-freeze): `bootstrap_metric_intervals(n_bootstrap=1000, random_state=42)`.
   - Never apply continuous regression metrics (`MAE`/`MSE`/`R²`) to nominal genre labels.

### 3.2 Cross-Taxonomy Comparison Guard & UI Integration
- Enforce explicit `cross_taxonomy_comparable = False` warning banner in BOTH `pages/08_Genre_Classification.py` and `pages/09_Model_Evaluation.py` alongside `dashboard/components/backup_datasets.py`.
- Replace MTG-hardcoded `"MTG_JAMENDO_VERIFIED_PILOT"` labels with dataset-neutral `"VERIFIED_<DATASET_ID> (<taxonomy_name>)"` provenance tags while retaining `"SYNTHETIC DATA — FOR UI/TESTING ONLY"` for synthetic toggle runs.
- In `benchmark.py:97-99,262`, log an explicit warning in `leakage_warnings` instead of silently dropping `MelSpectrogramMLP` if any track ID is absent from `mel_spectrograms.npz`.

---

## 4. Phased Implementation Roadmap & Acceptance Checklist (Section 16.11)

**Strict sequencing for authorized Phase 2B+ (NOT started in Phase 2A.7.3):**

| Step | Workstream | Primary Files Modified (Phase 2B+) | Automated Verification Gate |
|---:|---|---|---|
| **1** | Canonical metadata, license & duration fixes | `src/data/adapters/{mtg,fma,gtzan}_adapter.py`, `src/data/adapters/base_adapter.py`, `src/preprocessing/training_dataset_builder.py` | Unit tests verifying MTG `duration_seconds` != NaN, FMA `2,809` ND/restricted exclusion + `5,191` Non-ND retention, zero silent drops in exclusion CSV. |
| **2** | Feature cache fingerprint & split isolation | `src/feature_extraction/pipeline.py`, `configs/{audio,feature,project}_config.yaml`, `src/services/analytics_service.py` | Cache invalidation tests (`target_sr` / param change triggers miss; no split/label staleness; `music_features.parquet` decoupled). |
| **3** | Post-dedup split builder & complete 3-pair audits | `src/validation/splits.py`, `gtzan` & `fma_small` split manifests | Leakage tests confirming `0` exact-SHA duplicates across splits (`GTZAN` -> `984` clean tracks), all 3 pairs checked on `FMA`/`Magna`, MTG historical `split_audit.json` preserved intact. |
| **4** | Training, evaluation & provenance hardening | `src/classification/{benchmark,multilabel}.py`, `src/reporting/generator.py` | Verify `DummyPriorBaseline_OVR` threshold fixed `0.5`, multi-label `pr_curves` + `threshold_sensitivity` + CIs saved, full provenance hashes recorded, `gtzan` blocked from `models/trained/` promotion. |
| **5** | Dashboard/UI & documentation migration | `src/config.py`, `app.py`, `dashboard/components/{sidebar,page_helpers}.py`, `pages/01..14`, `src/i18n/vi.py` | Streamlit `AppTest` smoke suite across all routes confirming selected dataset banner, synthetic isolation, and preserved historical MTG section. |
| **6** | Scoped POC / Target Dataset Execution | Run clean GTZAN POC (`models/experiments/gtzan/`); if FMA `fma_small.zip` acquired & verified, run clean FMA Small pipeline (`models/trained/fma_small/`) | Reproduce seed `42` deterministic outputs, verify artifact SHA-256s, preserve all historical MTG artifacts untouched. |

### Rollback Strategy
- All historical MTG metadata (`data/metadata/`), split evidence (`data/splits/split_audit.json`), charts/tables/reports (`outputs/`), and tests remain **read-only and unedited** throughout migration.
- Reverting dataset selection defaults in `configs/datasets/datasets_registry.yaml` and `src/config.py` immediately restores the pre-migration MTG-blocked + synthetic-preview posture without altering historical research records.

### Honest Status Against Section 16.11 Acceptance Conditions
At close of **Phase 2A.7.3 (Planning & Read-Only Audit)**:
- **Training Dataset Migration Status: `INCOMPLETE` (0 of 12 completion gates closed at runtime for a production-cleared replacement dataset).**
  - *Legal/Rights:* GTZAN has unclear copyright (POC-only, non-redistributable); FMA Small lacks `fma_small.zip` locally (~7.15 GiB) and still requires ND filtering; MagnaTagATune remains HOLD.
  - *Technical:* Existing adapters (`mtg`, `gtzan`, `fma`), feature cache key, pre-split dedup, multi-label eval parity, and provenance generators require the Phase 2B implementation steps specified above before retraining and claiming migration completion.
