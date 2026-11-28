# MusicScope AI — Final Research Report

- **Generated (UTC):** `2026-11-28T07:42:47.618328+00:00`
- **Metadata Status:** `VERIFIED` | **Audio Pilot:** `BLOCKED` | **ML Evaluation:** `NOT VERIFIED`

## 1. Abstract
MusicScope AI is an independent music audio analytics and multi-label genre classification platform built in Python, Librosa, scikit-learn, SciPy, Statsmodels, Plotly, and Streamlit on the MTG-Jamendo Dataset. All metadata, split-integrity, and per-track licensing audits are complete and verified (`55,609` tracks, `36,728` license-eligible tracks, `349` Pilot candidates). Real audio experiments remain blocked pending legitimate acquisition of `raw_30s_audio-10.tar`; accordingly, no experimental audio/ML metrics are claimed.

## 2. Introduction
Automatic music tagging and acoustic exploration require transparent signal descriptors, strict artist-disjoint evaluation, and auditable Creative Commons license compliance independent of proprietary streaming platforms.

## 3. Research Questions
1. How are acoustic descriptors distributed across MTG-Jamendo tracks?
2. Which acoustic descriptors correlate significantly after Benjamini–Hochberg FDR correction?
3. Does K-Means discover coherent unsupervised groupings in standardized acoustic feature space?
4. How much variance does PCA retain and how does reduction impact clustering and classification?
5. How accurately can multi-label classifiers predict overlapping genre tags on artist-disjoint splits?

## 4. Dataset Description
- **Source:** MTG-Jamendo (`https://github.com/MTG/mtg-jamendo-dataset`, commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`).
- **Verified Metadata:** `55,609` tracks, `3,565` unique artists, `195` tags (`95` genre, `41` instrument, `59` mood/theme). `78.8%` of genre-tagged tracks carry >=2 genres.
- **Official Split Integrity (`split-0`):** Zero artist overlap (`{'train_validation': 0, 'train_test': 0, 'validation_test': 0}`) and zero track ID overlap; `25` cross-split bitwise SHA-256 duplicate audio groups (`60` tracks in genre subset) identified and excluded from Pilot candidates.

## 5. Licensing
- Repository code: `Apache-2.0`; Metadata: `CC BY-NC-SA 4.0`; Audio: individual CC licenses audited across `55,701` entries (`36,728` `ELIGIBLE`; `18,973` `REQUIRES_REVIEW`/`EXCLUDED` including all `CC BY-ND`, `CC BY-NC-ND`, and `License Art Libre`).
- Strictly non-commercial academic research; zero Spotify Content or Spotify Audio Features.

## 6. Methodology
Two aligned data branches linked by `track_id`: Branch A (65 independent Librosa descriptors) and Branch B (labels, official splits, local audio paths, and license records).

## 7. Data Preprocessing
Implemented in `src/preprocessing/dataset_builder.py` with leakage firewall (`FORBIDDEN_MODEL_COLUMNS`), `SimpleImputer(median)`, and `StandardScaler` fit strictly on `train`.

## 8. Feature Engineering
Implemented in `src/feature_extraction/extractor.py` (`librosa==1.0.1`, `22050 Hz` mono, centered 30s deterministic window, `librosa.feature.tempo`). **Execution Status:** `BLOCKED` (`0` MTG-Jamendo MP3s downloaded).

## 9. Statistical Analysis
Implemented in `src/statistical_analysis/` (descriptive stats, normality checks, Kruskal-Wallis, Pearson/Spearman + BH-FDR). **Real Audio Status:** `NOT VERIFIED`.

## 10. Clustering
Implemented in `src/clustering/kmeans_pipeline.py` (K-Means `K=2..10`, Elbow, Silhouette, Davies–Bouldin, post-hoc genre profiling). **Real Audio Status:** `NOT VERIFIED`.

## 11. PCA
Implemented in `src/dimensionality_reduction/pca_pipeline.py` (Scree, cumulative variance, 2D/3D, loadings, before/after comparison). **Real Audio Status:** `NOT VERIFIED`.

## 12. Machine Learning
Implemented in `src/classification/multilabel.py` (train-only `MultiLabelBinarizer`, `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR`, validation-only threshold tuning). **Real Audio Status:** `NOT VERIFIED`.

## 13. Evaluation
Implemented in `src/evaluation/metrics.py` (Micro/Macro/Weighted F1, Precision, Recall, Hamming Loss, Subset Accuracy, per-label confusion matrices, PR curves). **Real Audio Status:** `NOT VERIFIED`.

## 14. Limitations
- Official audio distribution channels (`cdn.freesound.org`, `essentia.upf.edu`) currently return `HTTP 403`; Google Drive IDs return `HTTP 404`; Zenodo `3826813` hosts metadata only.
- Uploader-provided Jamendo tags contain community labeling noise; ND exclusions restrict eligible sample coverage.

## 15. Conclusion
The MusicScope AI software architecture, verified metadata/license/leakage pipelines, notebooks, dashboard, and automated tests are complete and ready to process real audio once `raw_30s_audio-10.tar` is legitimately supplied.

## 16. References
1. Bogdanov, D., Won, M., Tovstogan, P., Porter, A., & Serra, X. (2019). *The MTG-Jamendo Dataset for Automatic Music Tagging*. ICML 2019 Workshop.
2. MTG-Jamendo Repository: `https://github.com/MTG/mtg-jamendo-dataset` (commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`).
3. McFee, B., et al. `librosa`: Audio and Music Signal Analysis in Python.
4. Pedregosa, F., et al. `scikit-learn`: Machine Learning in Python.
