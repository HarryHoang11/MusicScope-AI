# Phase 2A.7.4 — Model Training, Evaluation, Calibration & Registry Specification

**Phase Status:** DESIGN-ONLY SPECIFICATION  
**Existing Modules Covered:** `src/classification/{benchmark,multilabel}.py`, `src/evaluation/metrics.py`, `src/statistical_analysis/{stats,correlation}.py`, `src/services/advanced_statistics.py`, `configs/model_config.yaml`, `models/experiments/gtzan/`

---

## 1. Evidence Summary — Verified Current Implementation Gaps

### Verified Existing Behavior
1. **Silent Mel-Modality Omission (`src/classification/benchmark.py:89-104, 262`):**
   - `_extract_mel_summary_matrix(track_ids, mel_npz_path)` returns `(None, [])` silently if **even one** `tid` is absent from `mel_npz_path`, causing `run_dataset_benchmark()` to skip `MelSpectrogramMLP` completely without raising an alignment error or surfacing a structured skip reason.
2. **Unfair Baseline Threshold Tuning (`src/classification/benchmark.py:435-438` vs `src/classification/multilabel.py:263-266`):**
   - `train_and_evaluate_multilabel_suite()` in `multilabel.py:263-266` keeps `DummyPriorBaseline` fixed at threshold `0.5`, whereas `run_dataset_benchmark()` in `benchmark.py:435-438` tunes per-label validation thresholds on ALL candidates including `DummyPriorBaseline_OVR`, distorting trivial baseline sensitivity comparisons.
3. **Evaluation Metric & Diagnostic Parity Gaps (`src/evaluation/metrics.py:24-151` & `benchmark.py`):**
   - `evaluate_multilabel_predictions()` (`metrics.py:24-92`) computes micro/macro/weighted F1, micro/macro precision & recall, `hamming_loss`, `subset_accuracy`, `map`, `per_label_df`, `confusion_matrices`, `classification_report`, and `pr_curves`, but omits **`jaccard_score`**, **`brier_score`**, and **`calibration`** reliability outputs; furthermore `run_dataset_benchmark()` does not persist `pr_curves`, `threshold_sensitivity`, or `bootstrap_metric_intervals` for multi-label runs.
   - `evaluate_single_label_predictions()` (`metrics.py:95-151`) computes `accuracy`, `balanced_accuracy`, micro/macro/weighted precision/recall/F1, `map`, `per_label_df`, and `confusion_matrix`, but omits structured `classification_report` dict parity and probability calibration diagnostics (`brier_score`, `calibration_curve`).
4. **Absence of Predictive Regression & Calibration Tooling (Verified via Code Inspection):**
   - Inspecting `src/statistical_analysis/stats.py` (`L1-116`), `correlation.py` (`L1-91`), `src/services/advanced_statistics.py` (`L123-802`), and repo-wide symbol searches confirmed **`0` implementations** of `mean_squared_error`, `mean_absolute_error`, `r2_score`, `LinearRegression`, `brier_score`, `calibration_curve`, or `jaccard_score` anywhere in `src/` or `pages/`.
   - Current statistical code computes ONLY descriptive summaries, normality checks (Shapiro-Wilk / D'Agostino-Pearson), hypothesis tests (Kruskal-Wallis, Welch ANOVA, t-tests), effect sizes, Fisher-z confidence intervals, and Benjamini-Hochberg FDR corrections.
5. **Under-Specified Artifact Provenance & Registry Mixing (`src/classification/benchmark.py:515-553` & `multilabel.py:304-312`):**
   - `run_dataset_benchmark()` persists flat `models/experiments/<dataset_id>/{model_config.json, evaluation_report.json, model_bundle.joblib}` without separating `single_label` vs `multi_label` subdirectories or checking `license_status` (existing `models/experiments/gtzan/` artifacts dated `2026-12-05T09:54:50Z` reflect unpromoted POC output: `LinearSVC_Calibrated` `val_macro_f1=0.7268`, `test_macro_f1=0.6898`, `test_accuracy=0.7047`; `RandomForest` `val=0.6756`, `test=0.7307`).
   - Saved `model_bundle.joblib` (`L541-553`) lacks `tuned_thresholds`, `license_status`, `dataset_version`, `features_sha256`, `split_audit_sha256`, `extractor_fingerprint`, and `artifact_sha256`; `model_config.json` (`L515-531`) omits full estimator hyperparameters, fit duration, and source digests. Meanwhile `save_verified_model_bundle()` (`multilabel.py:304-312`) targets `models/trained/` which is bypassed by `benchmark.py`.

---

## 2. Proposed Model Training & Reproducibility Contract (`Phase 2B+`)

### Candidate Suites (`configs/model_config.yaml` Alignment)
- **Single-Label Suite (`_build_single_label_candidates`):** `DummyPriorBaseline`, `LogisticRegression`, `RandomForest`, `LinearSVC_Calibrated` (plus optional `MelSpectrogramMLP` ONLY when `extract_mel=True` and complete `mel_npz` alignment passes).
- **Multi-Label Suite (`_build_multilabel_candidates`):** `DummyPriorBaseline_OVR`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR` (plus optional `MelSpectrogramMLP` when enabled).

### Mandatory Training Invariants
1. **Input Purity & Leakage Firewall:** Training consumes ONLY `BuiltTrainingDataset` outputs validated by `TrainingDatasetBuilder` (`65` non-boolean numeric `FEATURE_NAMES`, `select_model_features()` checked on train/val/test, Layer-1 exact-SHA dedup completed prior to splitting). Scalers, `SimpleImputer`, PCA/feature selectors, `LabelEncoder`, `MultiLabelBinarizer` vocabulary, and calibration wrappers MUST fit strictly on `train` (or inner train-CV folds) and transform `validation`/`test` read-only.
2. **Fail-Closed Mel Alignment:** When `config.extract_mel=True`, missing or non-finite log-Mel entries for ANY split row raise `AlignmentError` immediately. `MelSpectrogramMLP` may be omitted ONLY when `config.extract_mel=False` explicitly (logged in `evaluation_report.json["skipped_models"]` with exact reason). Never return `(None, [])` silently (`REQUIRED IMPLEMENTATION` at `benchmark.py:89-104`).
3. **Validation-Only Multi-Label Threshold Optimization:** Per-label decision thresholds (`configs/model_config.yaml` `threshold_grid: [0.20..0.70]` or configurable step) are tuned strictly against `y_val` predicted probabilities via `tune_thresholds_on_validation()`. **Fairness Rule:** `DummyPriorBaseline_OVR` MUST retain fixed threshold `0.5` cleanly (`REQUIRED IMPLEMENTATION` in `benchmark.py:435-438` to match `multilabel.py:264`).
4. **One-Shot Held-Out Test Evaluation & Bootstrap CIs:** Model selection (`best_model_name`), hyperparameters, and thresholds freeze on `validation` BEFORE touching `test`. Held-out test uncertainty intervals (`bootstrap_metric_intervals()`, default `n_bootstrap=1000`, `confidence_level=0.95`, `random_state=seed`) resample rows strictly within `(y_test, y_pred_test)` and MUST be enabled for BOTH single-label and multi-label evaluations (`test_size >= 30` advised; if small per-class support occurs, warn explicitly).
5. **Reproducibility Controls:**
   - Explicit `seed=42` propagation into `random_state` across splits, subsampling, `LogisticRegression`, `RandomForestClassifier`, `LinearSVC`/`CalibratedClassifierCV`, `MLPClassifier`, and bootstrap RNG.
   - Persist exact installed versions (`python`, `numpy`, `pandas`, `scikit-learn`, `scipy`, `librosa`, `soundfile`, `joblib`) and `fit_duration_seconds` inside metadata artifacts.

---

## 3. Task-Specific Evaluation Metric Contract (`src/evaluation/metrics.py`)

### Task A — `single_label` (`evaluate_single_label_predictions`)
Required outputs computed on `validation` and `test`:
- Scalar summary: `accuracy`, `balanced_accuracy`, `macro_precision`, `macro_recall`, `macro_f1`, `weighted_f1`, `micro_f1`, `map` (macro ovr-PR AP where calibrated scores finite), `macro_brier_score`, `ece` (Expected Calibration Error).
- Structured tables & plots: `per_label_df` (per-class precision, recall, f1, support, class Brier), full $C \times C$ `confusion_matrix`, structured `classification_report` dict (parity fix), held-out `bootstrap_metric_intervals` (`accuracy`, `macro_f1`, `balanced_accuracy`), and per-class/top-predicted calibration reliability curves (`calibration_curve`).

### Task B — `multi_label` (`evaluate_multilabel_predictions` & `benchmark.py`)
Required outputs computed on `validation` and `test`:
- Scalar summary: `micro_f1`, `macro_f1`, `weighted_f1`, `micro_precision`, `micro_recall`, `macro_precision`, `macro_recall`, `hamming_loss`, `subset_accuracy`, **`jaccard_score_samples` / `jaccard_score_macro` / `jaccard_score_micro`** (`REQUIRED IMPLEMENTATION`), `map`, `macro_brier_score`.
- Structured tables & plots: `per_label_df` (positive validation/test support, AP, P/R/F1, tuned threshold, class Brier), per-label `2x2` `confusion_matrices`, full `classification_report`, `pr_curves` (persisted cleanly without overflowing JSON limits via downsampled monotonic checkpoints), `threshold_sensitivity` (`compute_threshold_sensitivity`), held-out `bootstrap_metric_intervals`, and probability reliability curves (`calibration_curve`).

---

## 4. Section 12 — Regression, Probability Calibration & Error Diagnostics Specification

### 4.1 Strict Prohibition Against Invalid Linear Regression on Discrete Genre Targets
- **Rule:** Both active classification tasks (`single_label` discrete genre IDs, `multi_label` multi-hot tag vectors) operate on **nominal categorical labels**, NOT interval/ratio targets.
- Fitting OLS `y_pred = a * y_true + b` or computing `RMSE`, `MAE`, or `R²` on integer-encoded genre labels (`blues=0 .. rock=9`) is mathematically invalid (depends on arbitrary alphabetical index ordering) and **STRICTLY PROHIBITED** from codebase, tests, and reports.

### 4.2 Probability Calibration & Error Diagnostics (Mandatory for Task A & Task B)
Because all active models output class probabilities or multi-label scores $\hat{p} \in [0, 1]$, error and reliability analysis uses **Calibration & Residual Probability Diagnostics**:
1. **Reliability Curves (`sklearn.calibration.calibration_curve`, `n_bins=10`, `strategy="uniform"`):**
   - Evaluates empirical fraction of positives vs mean predicted confidence $\hat{p}$ relative to the **perfect calibration reference line $y = x$** (slope $= 1$, intercept $= 0$).
   - Calibration diagnostics MUST NEVER be evaluated or fitted using train-set predictions (`LinearSVC_Calibrated` fits internal CV calibration strictly inside `train`, then diagnostic curves are reported on `validation` and `test` separately).
2. **Proper Scoring & Calibration Metrics (`REQUIRED IMPLEMENTATION` in `src/evaluation/metrics.py`):**
   - **Brier Score (`brier_score_loss`):** Mean squared probability error $\frac{1}{N} \sum_i (\hat{p}_i - y_i)^2$ per binary label (Task B) or multiclass matrix Brier decomposition (Task A).
   - **Expected Calibration Error (ECE):** Weighted bin-gap $\sum_b \frac{|B_b|}{N} |\text{acc}(B_b) - \text{conf}(B_b)|$.
3. **Signed Probability Residual & Decision Margin Diagnostics:**
   - **Signed residual convention:** Explicitly defined as $r_i = y_i - \hat{p}_i$ (`+` indicates under-confident positive predictions; `-` indicates over-confident false predictions) across `y_true in {0, 1}`.
   - **Classification confidence margin:** Task A uses top-2 margin $(\hat{p}_{(1)} - \hat{p}_{(2)})$; Task B uses distance to tuned decision threshold $|\hat{p}_{ik} - \tau_k|$. High-confidence misclassifications (`margin > 0.4` wrong) are logged for acoustic error review (`error_diagnostics.csv`).

### 4.3 Future Continuous-Target Regression Protocol (Reserved / Inactive — e.g., DEAM Valence/Arousal)
Only if a dedicated regression dataset (e.g., `deam`, currently inactive & external) is approved in a future phase:
- Task type MUST use a separate `"regression"` branch (`RMSE`, `MAE`, `R²`, `Pearson r`, `Spearman rho`).
- Plots and reports MUST clearly distinguish:
  1. Ideal prediction reference line $\hat{y} = y$ (identity), vs
  2. Empirical calibration fit line $\hat{y} = a y + b$ (regression attenuation / bias slope $a$ and intercept $b$ reported separately).
- Residual definition $e_i = y_i - \hat{y}_i$ must be stated verbatim alongside subgroup residual invariance across artist-disjoint splits.

---

## 5. Segregated Model Registry & Promotion Rules (`Section 11`)

### Directory Hierarchy
```text
models/
├── experiments/                        # POC, benchmark, unpromoted, or unclear-copyright datasets
│   └── <dataset_id>/
│       └── <task_type>/                # e.g., models/experiments/gtzan/single_label/
│           ├── model_bundle.joblib
│           ├── model_config.json
│           ├── evaluation_report.json
│           └── model_provenance.json
└── trained/                            # PROMOTED production-grade research models ONLY
    └── <dataset_id>/
        └── <task_type>/                # e.g., models/trained/fma_small/single_label/
            ├── model_bundle.joblib
            ├── model_config.json
            ├── evaluation_report.json
            └── model_provenance.json
```

*(Note on legacy files: existing `models/experiments/gtzan/` flat artifacts remain preserved read-only during Phase 2A.7.4; future Phase 2B+ saves route to `<dataset_id>/<task_type>/`.)*

### Mandatory Promotion Gate (`experiments/` -> `trained/`)
A trained model bundle is **FORBIDDEN** from entering `models/trained/` unless `save_verified_model_bundle()` verifies ALL 7 conditions programmatically:
1. `is_synthetic == False` and `audio_status == "PASS"` across `100%` of training/validation/test rows.
2. `dataset_disposition` is `"ELIGIBLE"` (`fma_small` post-ND filter with local verified MP3s; **BLOCKS** `gtzan` permanently due to `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` & `INTERNAL_POC_ONLY`; **BLOCKS** `magnatagatune` while `HOLD`; **BLOCKS** `mtg_jamendo` while `HISTORICAL_REFERENCE_ONLY`).
3. `split_audit_status == "PASS_FULL_DISJOINT"` (`artist_disjoint_verified == True`, all 3 pairs zero `track_id`, `artist_id`, and `audio_sha256` overlap).
4. Layer-1 deduplication executed prior to split (`conflicting_label_groups_excluded`, zero exact-SHA bleed).
5. Acceptance criteria gates A–K passed on `built_dataset` and `evaluation_report`.
6. Best non-dummy candidate meaningfully exceeds `DummyPriorBaseline` on primary selection metric (`validation` and `test`).
7. Complete 14-field provenance dictionary + valid `artifact_sha256` computed.

---

## 6. Complete 14-Field Model & Evaluation Provenance Schema

Every saved `model_provenance.json` (and embedded `model_bundle.joblib["provenance"]` / `model_config.json`) MUST contain all 14 standardized fields:

| # | Field | Requirement & Format |
|---:|---|---|
| 1 | `dataset_id` | Registry dataset ID (`"gtzan"`, `"fma_small"`, etc.) |
| 2 | `dataset_version` | Verified immutable archive SHA-1/SHA-256 or release tag (NEVER hardcoded MTG SHA) |
| 3 | `manifest_sha256` | 64-hex SHA-256 of `<dataset_id>_<task_type>_training_manifest.json` |
| 4 | `audio_snapshot_sha256` | SHA-256 over canonical sorted `[(track_id, audio_sha256)]` training ledger |
| 5 | `extractor_fingerprint` | Full 64-hex deterministic feature/extractor config fingerprint |
| 6 | `split_audit_sha256` | SHA-256 of `<dataset_id>_split_audit.json` + recorded `split_audit_status` |
| 7 | `taxonomy_version` & `label_mapping_version` | Exact label vocabulary signature + mapping identifier (`"native_identity@v1"`) |
| 8 | `task_type` | `"single_label"` or `"multi_label"` + frozen `target_names` ordered list |
| 9 | `model_name`, `hyperparameters` & `tuned_thresholds` | Winning candidate parameters, full estimator `get_params()`, `cv_folds`, and per-label thresholds (`multi_label`) |
| 10 | `random_seed` & `determinism_settings` | `42`, `np`/`sklearn` seed policy, single/multi-thread metadata |
| 11 | `dependency_versions` | `{python, numpy, pandas, scikit_learn, scipy, librosa, soundfile, joblib}` |
| 12 | `evaluation_config` & `fit_duration_seconds` | `{split_ratios, min_audio_duration_s, threshold_grid, cv_metric, bootstrap_n}`, exact measured timing |
| 13 | `license_status`, `dataset_disposition`, `promotion_eligible`, `caveats` | Machine-readable rights flags (`derivatives_allowed`, `redistribution_allowed`) + mandatory scientific caveats |
| 14 | `artifact_sha256` | Lowercase 64-hex SHA-256 of `model_bundle.joblib` stored in `model_provenance.json` & `evaluation_report.json` |
