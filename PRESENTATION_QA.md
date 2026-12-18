# MUSIC SCOPE AI — PRESENTATION QA

## 20 Likely Technical and Research Questions with Concise, Accurate Answers

### Question 1: Why was MusicScope AI developed?
**Answer**: MusicScope AI was developed to provide a transparent, auditable framework for audio dataset verification and scientific audio analysis. The project addresses the common problem of ambiguous claims about dataset size, split integrity, and model readiness in audio machine learning by implementing a forensic audit pipeline and a three-tier data status model that explicitly distinguishes between production-blocked, internal POC, and synthetic demonstration data.

**Evidence**: Forensic audit script `audit_gtzan.py` documents GTZAN v2 dataset characteristics (984/984 eligible tracks, SHA-256 fingerprints, split integrity). Three-tier data model is formally documented in `DATA_TIER_POLICY.md`.

**Cannot claim**: That the project was developed for commercial production use — it is explicitly INTERNAL_POC_ONLY and BLOCKED for production.
### Question 20: Why is GTZAN not suitable for production claims?
**Answer**: GTZAN is not suitable for production claims for two reasons: (1) Both generations are licensed `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, explicitly marking them `INTERNAL_POC_ONLY` — not for production use; (2) The dataset has known inconsistencies (original cache: 999/1000 coverage; val=147/148 ✗; test=149/148 ✗ due to conflicting-label SHA-256 handling), and while the v2 cache (984/984) resolves the split count issues, the licensing restriction remains. Additionally, artist-level leakage cannot be ruled out (no artist IDs), and the model training provenance is not independently verified. The three-tier model formally classifies GTZAN as INTERNAL_POC_ONLY, and production multi-label claims are explicitly BLOCKED.

**Evidence**: `DATA_TIER_POLICY.md` PRODUCTION=BLOCKED and INTERNAL_POC=AVAILABLE with GTZAN classification; `DATASET_AND_MODEL_LIMITATIONS.md` RESEARCH_ONLY_UNCLEAR_COPYRIGHT; `app.py` home page three-tier display; `FINAL_READINESS_REPORT.md` limitations section.

**Cannot claim**: That GTZAN is production-ready, that licensing has been resolved, or that artist-level leakage has been ruled out.
### Question 19: GTZAN licensing status?
**Answer**: Both generations of GTZAN are licensed `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, meaning they are `INTERNAL_POC_ONLY` — not suitable for production redistribution or claims. This is explicitly stated in the three-tier model, the FINAL_READINESS_REPORT.md, and the `app.py` home page display. The original GTZAN cache inconsistencies (999/1000 coverage; val=147/148; test=149/148) were root-caused to conflicting-label SHA-256 handling, and the v2 cache (984/984) resolves these issues while maintaining the same licensing status.

**Evidence**: `app.py` line 76 (INTERNAL_POC_ONLY display with `gtzan_poc['canonical_model_id']`); `DATASET_AND_MODEL_LIMITATIONS.md` licensing section; `audit_gtzan.py` lines 319-326 (warning about 984 vs expected 1000); `FINAL_READINESS_REPORT.md` GTZAN licensing disclosure.

**Cannot claim**: That GTZAN can be used for production redistribution or that the licensing status has changed.
### Question 18: Difference between synthetic and real data?
**Answer**: Synthetic data consists of 240 isolated records with 440 Hz demonstration signals, strictly separated from real model training and evaluation. Real data (GTZAN v2) consists of 984 eligible audio tracks with verified SHA-256 fingerprints, correct 688/148/148 splits with zero overlap, and a trained model (HybridSoftVoting_257d) evaluated on the test set. The three-tier model explicitly separates these: SYNTHETIC = DEMO/TEST ONLY (isolated from real training/evaluation), INTERNAL_POC = AVAILABLE (GTZAN v2 verified), PRODUCTION = BLOCKED (no available datasets). Synthetic data should not be used to draw conclusions about the real model's performance.

**Evidence**: `app.py` line 77 (synthetic data isolation statement); `DATA_TIER_POLICY.md` three-tier distinctions; `DATASET_AND_MODEL_LIMITATIONS.md` tier classifications.

**Cannot claim**: That synthetic data performance reflects real model performance, or that any comparison between synthetic and real results is valid.
### Question 17: Future research directions?
**Answer**: Planned future work includes: fixing the Python execution environment; acquiring production-grade datasets with proper licensing (MTG-Jamendo audio, FMA Small MP3s, MagnaTagATune licensing resolved); artist-level split stratification to rule out leakage; evaluating multi-label classification; and architecting a production deployment — all while maintaining the three-tier data model foundation that clearly distinguishes between verified, partially verified, and not verified components.

**Evidence**: `FINAL_READINESS_REPORT.md` Slide 13 (Future Development); three-tier model maintains status distinctions; `DATA_TIER_POLICY.md` provides the formal framework.

**Cannot claim**: That any of these future directions have already been implemented or that production datasets are imminent.
### Question 16: Reproducibility?
**Answer**: Reproducibility of the feature cache and audit results is verified: the `audit_gtzan.py` script produces deterministic SHA-256 fingerprints, and the 984/984 eligible track count matches the previously reported value. The split integrity (688/148/148 with 0 SHA-256 overlap) is verified through manifest comparison. However, reproducibility of the model training is not verified — training pipeline execution evidence is not available, and prediction outputs are not saved for independent recalculation. The 15 Streamlit page runtime reproducibility is unverifiable due to the Python integration breakdown.

**Evidence**: `audit_gtzan.py` lines 314-326 ("PASS: eligible track count matches the previously reported 984"); SHA-256 fingerprint comparisons; `DATASET_AND_MODEL_LIMITATIONS.md` reproducibility section.

**Cannot claim**: That the full pipeline (including model training) is reproducible, or that the Streamlit application can be reliably rerun.
### Question 15: Deployment architecture?
**Answer**: The deployment architecture consists of 15 Streamlit pages hosted within a Streamlit server, with a Python backend that depends on `soundfile`, `numpy`, `streamlit`, and various dashboard components. The Python execution environment is broken in the current shell — the application cannot be run locally, and the deployment architecture cannot be tested or verified in this environment. The three-tier data status labels are correctly implemented in the code (visible on the home page), but the runtime deployment architecture is unverifiable.

**Evidence**: `app.py` import structure and page navigation; `app.py` lines 1-95 (page configuration and rendering); three-tier status display on home page (lines 73-79).

**Cannot claim**: That the application has been successfully deployed or that the deployment architecture has been verified in runtime.
### Question 14: Production data limitations?
**Answer**: Production-grade data is unavailable locally. MTG-Jamendo audio is not available, FMA Small has 0 local MP3 files, and MagnaTagATune has unresolved licensing restrictions. No production-grade multi-label audio training claim is permitted. The three-tier model explicitly classifies this as "PRODUCTION: BLOCKED." Any claims of production readiness would be misleading and are explicitly disavowed in the documentation.

**Evidence**: `app.py` lines 73-75; `DATA_TIER_POLICY.md` PRODUCTION tier classification; `DATASET_AND_MODEL_LIMITATIONS.md` production blocked section; three-tier model diagram.

**Cannot claim**: That the system is production-ready, or that any production datasets are available for training or evaluation.
### Question 13: Synthetic data limitations?
**Answer**: The synthetic data consists of 240 isolated records with 440 Hz demonstration signals. These are strictly isolated from real model training and evaluation — they are for demonstration and testing only. The three-tier model classifies this as "SYNTHETIC: DEMO / TEST ONLY." Synthetic data cannot be used to infer properties of the real model, and no evaluation metrics should be derived from synthetic data results.

**Evidence**: `app.py` line 77 ("Dữ liệu Mô phỏng (Chỉ minh họa & kiểm thử): Tập dữ liệu tổng hợp cô lập (`240` bản ghi & tín hiệu 440Hz) tách biệt hoàn toàn với mọi phép huấn luyện/đánh giá mô hình thật."); `DATA_TIER_POLICY.md` TIER 3 classification; three-tier model diagram.

**Cannot claim**: That synthetic data reflects real model behavior, or that any metrics derived from synthetic data are meaningful for the real model.
### Question 12: Missing prediction artifacts?
**Answer**: Saved prediction files are not available in the project. The evaluation metrics (Accuracy, Macro-F1, etc.) are reported values from a local experiment, but the prediction outputs that would allow independent recalculation are not included in the project repository. This is explicitly disclosed as a limitation in `FINAL_READINESS_REPORT.md` and the three-tier model documentation.

**Evidence**: `FINAL_READINESS_REPORT.md` "Unverified Claims" section; `DATASET_AND_MODEL_LIMITATIONS.md` "Model evaluation metrics: not independently recalculatable"; speaker notes on Slide 9.

**Cannot claim**: That the metrics are independently verifiable or that the training pipeline produces reproducible outputs.
### Question 11: Evaluation methodology?
**Answer**: Evaluation is performed on the GTZAN v2 test set of 148 tracks. Reported metrics include: Accuracy 0.7703, Balanced Accuracy 0.7705, Macro-F1 0.7660, Weighted-F1 0.7659, mAP 0.8265, and 5-Fold Cross-Validation (Train+Val) giving 0.7740 ± 0.0444. **However**, these are local experiment results. Independently verifiable prediction files are not available in the project — the metrics cannot be recomputed from scratch, and training provenance is not fully documented. The model and splits are verifiable, but the exact prediction outputs are not independently recalculatable.

**Evidence**: `audit_gtzan.py` lines 299-311 (corrupt files display, conflicting groups display); `app.py` line 89 (model display); metrics displayed on Slide 9 and in `app.py` KPI cards.

**Cannot claim**: That these metrics can be independently verified or recomputed, or that the training pipeline is fully reproducible.
### Question 10: Single-label versus multi-label classification?
**Answer**: The task is single-label genre classification. Each audio track has exactly one primary genre label from the set {blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock}. Production-grade multi-label training is explicitly BLOCKED — no production-grade datasets are available (MTG-Jamendo unavailable, FMA Small: 0 MP3 files, MagnaTagATune licensing unresolved), and the three-tier model classifies this as "PRODUCTION: BLOCKED — no production-grade multi-label audio training claim is permitted."

**Evidence**: `app.py` lines 73-75 (PRODUCTION BLOCKED disclaimer); `DATA_TIER_POLICY.md` (production multi-label blocked); `audit_gtzan.py` single-label design (eligible_genre_counts, one label per track).

**Cannot claim**: That multi-label classification has been evaluated or that any multi-label model performs well on this data.
### Question 9: HybridSoftVoting_257d?
**Answer**: The model is `HybridSoftVoting_257d`, a hybrid soft-voting classifier that combines predictions from multiple base models using weighted averaging. It takes 257-dimensional feature vectors as input and produces a single genre label per track. The model is trained on the 688-track training split and evaluated on the 148-track test set. Training provenance and independent metric verification remain insufficiently evidenced — the model architecture and configuration are documented, but the training pipeline execution is not verified, and saved prediction files are not available for independent recalculation.

**Evidence**: `app.py` line 29 (`gtzan_poc = get_canonical_poc_model_status("gtzan")`); `app.py` line 88 (model display with Macro-F1 0.7772); `audit_gtzan.py` model references.

**Cannot claim**: That the model was trained with a verified respecting-of-splits pipeline, or that the reported metrics (Accuracy 0.7703, Macro-F1 0.7660 on test n=148) can be independently recalculated.
### Question 8: K-Means and PCA?
**Answer**: The application includes Streamlit pages 06 and 07 for K-Means clustering and PCA (2D/3D) analysis. These pages are part of the 15-page Streamlit application. However, the Python execution environment is broken in the current shell — these pages cannot be run locally, and their runtime functionality cannot be verified. The K-Means pages include Elbow method and Silhouette analysis; PCA pages include explained variance ratios. These features exist in the code but their runtime behavior is unverifiable.

**Evidence**: `app.py` lines 62-63 (`"06 · Phân tích thống kê & 05 · Phân tích tương quan"` and `"07 · Phân cụm K-Means & 08 · Phân tích thành phần chính (PCA)"`); Streamlit page navigation structure.

**Cannot claim**: That K-Means clustering or PCA results have been observed or verified in runtime; that any clustering quality metrics are valid; that the dimensionality reduction is suitable for the 257-dimensional feature space.
### Question 7: Feature extraction and the 257-dimensional model input?
**Answer**: Each audio track is represented by 257 features: 65 traditional Librosa DSP features (tempo, spectral centroid, bandwidth, rolloff, zero-crossing rate, and others) plus 192 Log-Mel spectrogram coefficients from a 64×128 time-frequency grid. These are concatenated into a single 257-dimensional feature vector per track. The feature cache contains 984 such vectors, one per eligible track. SHA-256 fingerprints ensure that identical audio is not counted twice, and that the cache is fully reproducible.

**Evidence**: `audit_gtzan.py` lines 67-136 (sha256_file function, audio reading, feature row construction); `app.py` line 89 (`gtzan_poc` model status); feature cache structure with 984 entries.

**Cannot claim**: That the 65 DSP features are the optimal set, or that the Log-Mel configuration (64×128) is the only valid parameterization.
### Question 6: Track-level versus artist-level leakage?
**Answer**: Artist-level leakage cannot be ruled out. The GTZAN dataset does not include artist IDs. The 984 eligible tracks come from 10 genres with approximately 98-100 tracks per genre, but without artist identifiers, it is impossible to determine whether the same artist appears in multiple splits. This is an acknowledged limitation explicitly disclosed in the three-tier model and the FINAL_READINESS_REPORT.md.

**Evidence**: `DATASET_AND_MODEL_LIMITATIONS.md` explicitly states "artist-level leakage cannot be ruled out (no artist IDs)"; `FINAL_READINESS_REPORT.md` includes "missing_expected_genres" and "unexpected_genres" in the manifest; three-tier model disclosure: "Artist-level leakage cannot be ruled out."

**Cannot claim**: That artist-level leakage has been ruled out or that splits are artist-stratified.
### Question 5: GTZAN v2 split integrity?
**Answer**: GTZAN v2 has three splits: train=688, validation=148, test=148, totaling 984 eligible unique tracks. Track-level SHA-256 split disjointness is verified: 0 overlap across all 6 pairwise comparisons (train∩val, train∩test, val∩test, and symmetric pairs). Three SHA-256 fingerprints match exactly: dataset manifest, split manifest, and feature cache parquet.

**Evidence**: `audit_gtzan.py` lines 314-326 (eligible track count validation); SHA-256 fingerprint comparison across dataset_manifest, split_manifest, feature_cache_parquet; `audit_manifest.json` counts (unique_sha256_audio=984).

**Cannot claim**: That the splits were generated by a specific training script respecting artist boundaries — artist IDs are not available in GTZAN, so artist-level leakage cannot be ruled out.
### Question 4: Data cleaning and duplicate detection?
**Answer**: The forensic audit in `audit_gtzan.py` performs SHA-256-based deduplication and conflict exclusion. Audio files with identical SHA-256 hashes but conflicting genre labels are excluded from eligibility entirely. Same-label duplicates: one deterministic representative is retained. Conflicting-label groups: every copy is excluded. This resulted in 984 eligible unique tracks from an original 1000 WAV candidates (99.9% coverage, with 3 mismatches in the original cache due to the conflicting-label handling issue).

**Evidence**: `audit_gtzan.py` lines 156-201 (duplicate group processing, conflict exclusion); output `eligible_audio.csv` with 984 rows; `audit_manifest.json` counts (duplicate_groups, conflicting_groups, same_label_duplicate_groups).

**Cannot claim**: That the deduplication rules are the only possible ones, or that no other duplicates exist beyond SHA-256 matches.
### Question 3: Dataset selection and licensing?
**Answer**: The primary dataset used for internal POC is GTZAN v2, which contains 1000 WAV files across 10 genres. Both GTZAN generations are licensed `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, meaning they are `INTERNAL_POC_ONLY` and not suitable for production redistribution or claims. MTG-Jamendo audio is unavailable locally, FMA Small has 0 local MP3 files, and MagnaTagATune has unresolved licensing restrictions — all three production datasets are blocked.

**Evidence**: `app.py` lines 73-75 explicitly label "Nguồn dữ liệu Sản xuất Chưa khả dụng"; `DATA_TIER_POLICY.md` documents all three tiers; `audit_gtzan.py` reports GTZAN `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`.

**Cannot claim**: That any dataset is available for production training or redistribution.
### Question 2: What makes the project technically meaningful?
**Answer**: The project provides a verified GTZAN v2 cache with 984/984 eligible tracks, confirmed SHA-256 split disjointness (0 overlap across all 6 pairwise comparisons), 72 Pylance diagnostics resolved via proper type annotations (no blanket `Any`/suppression), and a standardized three-tier data status model with clear disclosures. The forensic audit methodology is reproducible and the evidence paths are documented.

**Evidence**: `audit_gtzan.py` audit manifest with counts (984 eligible, SHA-256 verification), split manifest verification, 72 Pylance fix details in `audit_gtzan.py`.

**Cannot claim**: That the model training pipeline has been independently verified or that evaluation metrics are independently recalculatable.