# MusicScope AI — Machine Learning & Statistical Validation Audit

**Audit Date:** 2026-12-14  
**Scope:** Statistical Analysis (`stats.py`, `advanced_statistics.py`, `correlation.py`, `linear_regression.py`), Clustering (`kmeans_pipeline.py`), PCA (`pca_pipeline.py`), Supervised Benchmarks (`benchmark.py`, `multilabel.py`, `gtzan_v2_trainer.py`, `evaluation/metrics.py`), Similarity (`music_similarity.py`)

---

## 1. Critical Statistical Finding — Linear Regression `Pearson r` Bug (`ISS-001`)

- **File & Lines:** `src/statistical_analysis/linear_regression.py` (`L148-151`, `L288-291`)
- **Defect:** `_compute_metrics_dict(y_true, y_pred)` computes:
  ```python
  r_val, p_val = pearsonr(y_true, y_pred)
  ```
  In `evaluation_mode="exploratory"`, `run_simple_linear_regression` overrides `pearson_r` at `L288` with `assoc_r = pearsonr(x_all, y_all)`. However, in `evaluation_mode="train_test"`, `L288` returns `primary_metrics["pearson_r"]` — which is `pearsonr(y_test, y_hat_test)`! Since `y_hat_test = slope * x_test + intercept`, whenever `slope < 0`, `y_hat_test` is negatively correlated with `x_test`, making `pearsonr(y_test, y_hat_test)` **positive** (`+ |r|`).
- **Independently Verified Live Reproduction (`gtzan_cache_v2`, `seed=42`):**
  - `mfcc_02_mean -> spectral_centroid_mean`:
    - `exploratory`: `slope = -21.447462`, `pearson_r = -0.9401`, `R² = 0.8839`
    - `train_test`: `slope = -21.571747`, **`pearson_r = +0.9473`** (`exploratory_pearson_r = -0.9401`), `R² = 0.8957`
  - `tempo_bpm -> rms_mean`:
    - `exploratory`: `slope = -0.000358`, `pearson_r = -0.1137`, `R² = 0.0129`
    - `train_test`: `slope = -0.000414`, **`pearson_r = +0.0528`** (`exploratory_pearson_r = -0.1137`), `R² = -0.0048`
- **Impact:** Severe scientific inversion displayed directly on Page 15 KPI cards and saved into provenance JSON (`pages/15_Linear_Regression.py:390-391`).
- **Exact Fix:** Compute `pearson_r` / `pearson_p` against `(x_eval[:, 0], y_eval)` cleanly inside `run_simple_linear_regression` so `pearson_r` always preserves true X–Y association sign!

---

## 2. Descriptive, Inferential & Correlation Audit

- **Descriptive Statistics (`stats.py`, `advanced_statistics.py`):** Correctly handles `±Inf -> NaN -> dropna`, `ddof=1` sample SD/variance, Fisher excess kurtosis (`bias=False`), Tukey `1.5 * IQR` fences, and Coefficient of Variation guard (`abs(mean_v) > 1e-12`).
- **Normality & Non-parametric Tests:** Dynamically selects Shapiro–Wilk (`n <= 5000`) vs D'Agostino–Pearson (`n > 5000`), Kruskal–Wallis for `>=2` groups with `>=3` observations, Benjamini–Hochberg FDR correction via `statsmodels.stats.multitest.multipletests(..., method="fdr_bh")`, and Fisher-z 95% CIs (`|r| >= 0.999999` guarded against zero division).
- **Low Issues Identified (`ISS-017`, `ISS-018`):**
  - `mode_approx` rounds to 3 decimals and selects `.iloc[0]` without flagging continuous multimodal ties.
  - `compare_groups_nonparametric` silently excludes subgroups with `< 3` samples without surfacing dropped-group names in return metadata.
  - Feature-mapping notice explaining Librosa DSP descriptors vs conceptual Spotify descriptors (`energy -> rms_mean`, etc.) exists only inside Page 15, missing in Pages 04–07.

---

## 3. Unsupervised Learning Audit (K-Means & PCA)

### K-Means (`src/clustering/kmeans_pipeline.py` & `pages/06_KMeans_Clustering.py`)
- **Leakage Guard:** Drops labels/IDs via `select_model_features()`, optionally restricts fitting to `split == "train"`, fits `SimpleImputer + StandardScaler` inside pipeline, runs post-hoc genre crosstab cleanly using `explode("genre", ignore_index=True)` (Pandas 3 safe).
- **Gap (`ISS-007`):** Audit standards require **Inertia (Elbow), Silhouette Score, Davies–Bouldin Index, AND Calinski–Harabasz Index**. Currently `calinski_harabasz_score` is completely absent from `run_kmeans_k_sweep`, `fit_kmeans_clustering`, and Page 06 UI (while already used in `listener_analytics/analytics.py:16`). Page 06 also limits sweep `K` to `2..8` (`range(2, min(9, ...))`) rather than `K=2..10`.

### PCA (`src/dimensionality_reduction/pca_pipeline.py` & `pages/07_PCA_Analysis.py`)
- **Leakage Guard:** Fits `SimpleImputer + StandardScaler + PCA` strictly on `X_train_df`; transforms `X_eval_df` separately without fitting.
- **Comparison Benchmark (`compare_kmeans_before_after_pca`):** Compares Silhouette, Davies–Bouldin, Adjusted Rand Index (ARI), and wall-clock fit timing before vs after PCA (`90%` cumulative variance). However, Page 07 (`L114`) hardcodes `n_clusters=4` and omits Calinski–Harabasz (`ISS-007`).

---

## 4. Supervised Classification & Evaluation Audit

### Multi-label Engine (`src/classification/multilabel.py`, `benchmark.py`, `evaluation/metrics.py`)
- **Data Hygiene Verified:** `top_k_tags >= 1` & `min_genre_support >= 1` validated; artist/track disjointness asserted; non-empty target mask applied identically to tabular `X` and `mel_summary` matrices; vocabulary and per-class thresholds tuned strictly on `validation` (never `test`).
- **Evaluation Completeness:** Outputs Micro/Macro/Weighted F1, Micro/Macro Precision/Recall, Hamming Loss, Subset Accuracy, mAP, PR curves, confusion matrices, and row-bootstrap 95% intervals (`bootstrap_metric_intervals`).

### GTZAN Schema v2 Proof-of-Concept (`src/classification/gtzan_v2_trainer.py`)
- **Split & Leak Verification:** Exact 1-to-1 SHA-256 + `track_id` inner join across `eligible_tracks`, `split_assignments`, and `cache_v2` (`984 = 688 train + 148 val + 148 test`, `0` cross-split SHA duplicates, explicit rejection of synthetic rows and `split`/`label` leakage in acoustic cache).
- **Observed Benchmarks (`models/experiments/gtzan_v2/evaluation_report.json`):**
  - **Best Model (selected on Validation Macro-F1 = `0.7772`):** `HybridSoftVoting_257d` (`65F + 192d Log-Mel`)
  - **Test (`n=148`):** Accuracy **`0.7703`** (`95% CI [0.7027, 0.8378]`), Macro-F1 **`0.7660`** (`95% CI [0.6905, 0.8275]`), Balanced Acc `0.7705`, Weighted-F1 `0.7659`, mAP `0.8265`
  - **Train+Val 5-Fold CV (`n=836`, zero test leakage):** Accuracy **`0.7740 ± 0.0444`**, Macro-F1 **`0.7745 ± 0.0445`**
  - **Baseline (`LogisticRegression_65f`):** Val Macro-F1 `0.7603`, Test Accuracy `0.6959`, Test Macro-F1 `0.6955` (`HybridSoftVoting_257d` achieves `+0.0744` Acc / `+0.0705` Macro-F1)
  - **Dummy Prior Baseline:** Test Accuracy `0.1014`, Test Macro-F1 `0.0184`
- **Training/Inference Parity:** `predict_gtzan_v2_poc_from_waveform()` extracts exact same 65 DSP descriptors + `64x128` Log-Mel mean/std/max (`192d`) -> `257D`, asserting `pipe.n_features_in_` match and failing closed (`MODEL_NOT_PACKAGED` / `MODEL_NOT_AVAILABLE`) without legacy fallback.
- **Defects Found:**
  1. `ISS-013` (`Medium`): `gtzan_v2_trainer.py:224, 247` instantiate `SVC(..., probability=True)`, triggering `scikit-learn 1.9` deprecation `FutureWarning` (scheduled for removal in `1.11`). Replace with `CalibratedClassifierCV(SVC(...), ensemble=False)` cleanly on next retrain cycle.
  2. `ISS-008` (`High`): Legacy `models/experiments/gtzan/` & `data/processed/cache/gtzan/` stay tracked in Git while `gtzan_v2/model_bundle.joblib` (`36.73 MB`) is gitignored.

---

## 5. Music Similarity Audit (`src/services/music_similarity.py`)

- **Leakage Firewall:** `_validate_similarity_features` enforces fail-closed column validation and explicit zero-Spotify guard before scaling/PCA. Constant-variance columns are dropped cleanly; scalers (`Standard`, `MinMax`, `Robust`) fit strictly on `split == "train"` when `>=5` rows exist.
- **Limitation (`ISS-015`):** On Page 13, dropdown query selection caps at `head(500)` tracks out of `55,609`, and metadata similarity uses only 5 scalar columns rather than tag similarity.
