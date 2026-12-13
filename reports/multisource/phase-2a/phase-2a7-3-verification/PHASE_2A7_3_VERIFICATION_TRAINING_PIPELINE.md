# Phase 2A.7.3 Verification — End-to-End Training Pipeline Audit

**Audit Mode:** Strictly Read-Only Independent Verification  
**Interpreter:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe -B`  

---

## 1. Stage-by-Stage Verification Matrix (8 Explicit Evidence Levels)

Every stage below explicitly separates the 8 levels defined in Section 5:  
`(1) Code exists` · `(2) Code imports` · `(3) Unit tests pass` · `(4) Real data loads` · `(5) Real features extracted` · `(6) Valid training dataset produced` · `(7) Model trained on dataset` · `(8) Reproducible & scientifically valid evaluation`.

### Stage 1: Dataset Adapter (`src/data/adapters/{base,mtg,gtzan,fma,magnatagatune}_adapter.py`, `dataset_registry.py`)
- **Input / Output Schema:** Raw metadata/directories -> `pd.DataFrame` with `STANDARD_METADATA_COLUMNS` (`15` columns) + `DatasetVerificationManifest`.
- **Required Files / Config:** `configs/datasets/datasets_registry.yaml`; `data/metadata/metadata_catalog.parquet` (`MTG`); `data/backup/gtzan/genres/` (`GTZAN`); `tracks.csv` (`FMA`); `annotations_final.csv` + `clip_info_final.csv` (`Magna`).
- **Highest Verified Level:** **Level 4 (`Real data loads`)** for metadata across all 4 adapters (`audio_path` populated **only** for GTZAN); GTZAN splits defective pre-dedup; FMA missing ND gate; MTG duration all `NaN`.
- **Execution & Tests:** `test_dataset_adapters.py` PASSED inside `46 passed` safe suite (`-B -p no:cacheprovider`).

### Stage 2: Metadata & License Normalization (`src/ingestion/{metadata,licenses}.py`, `src/preprocessing/dataset_builder.py`)
- **Input / Output Schema:** Raw TSV / `audio_licenses.txt` -> `metadata_catalog.parquet` (`55,609 × 24`) / canonical adapter DataFrames.
- **Verified Evidence:** `load_metadata_catalog()` loads `(55609, 24)` Parquet; `parse_autotagging_tsv()` passed `test_track_uniqueness.py` (`55,609` unique tracks, `0` duplicates on `raw_30s_cleantags_50artists.tsv`). Conservative ND filtering (`36,664 ELIGIBLE`) verified for MTG, **ABSENT** for FMA (`2,809` restricted/ND unfiltered in `FMAAdapter`).
- **Highest Verified Level:** **Level 4** for MTG metadata & license catalog; **Level 3** for multi-source post-license normalization (not yet implemented in adapters).

### Stage 3: Label & Taxonomy Normalization (`src/classification/multilabel.py`, `benchmark.py`, `base_adapter.py:get_taxonomy`)
- **Input / Output Schema:** `target_labels` (`|`-separated) / `primary_label` -> native `LabelEncoder` (`single_label`) or `MultiLabelBinarizer` (`multi_label`, train-only vocabulary selection via `select_train_genre_vocabulary`).
- **Verified Evidence:** Native label spaces strictly preserved (never merged). Legacy `multilabel.py:217,236` requires MTG column `"genre_tags"`, whereas `benchmark.py` uses canonical `"target_labels"` & `"primary_label"`.
- **Highest Verified Level:** **Level 7** on pre-existing `gtzan` (`10` classes); **Level 3** on multi-label fixtures (`test_ml_benchmark_and_single_label.py`, `test_model_accuracy.py`).

### Stage 4: Audio Loading & Validation (`src/audio/validator.py`, `src/feature_extraction/pipeline.py:_validate_and_load_waveform`)
- **Input / Output Schema:** Local audio path -> `AudioValidationResult` / mono waveform `(n_samples,)` @ `target_sr=22050` + native SR/duration/SHA-256.
- **Verified Evidence:** Direct read-only probe over all `1,000` GTZAN `.wav` files confirmed `999` readable (`22,050 Hz`, `29.932s–30.6489s`), `1` corrupt (`jazz/jazz.00054.wav`, `LibsndfileError(149)`), `1,000` `._*` AppleDouble files skipped. **`0` local audio files exist for MTG, FMA Small, or MagnaTagATune.** Tests in `test_audio_validation.py` PASSED on synthetic WAVs + `data/raw/audio == []`.
- **Highest Verified Level:** **Level 5** on GTZAN (`audio_validation` real pass); **Level 3** on MP3 datasets (code exists + unit tests pass, zero local MP3s).

### Stage 5: Acoustic & Mel Feature Extraction (`src/feature_extraction/extractor.py`, `pipeline.py`)
- **Input / Output Schema:** Validated mono waveform -> `65` float descriptors (`FEATURE_NAMES`) + `(64, 128)` `float16` log-Mel spectrogram.
- **Verified Evidence:** `test_feature_extraction.py` PASSED (exact 65 descriptors on synthetic waveform & ephemeral bytes + blocked pilot guard); pre-existing `data/processed/cache/gtzan/` contains real extracted features for `999` GTZAN tracks (`0` NaNs, `tempo_reliable_count=999`, `failed_tracks.csv` = `1`).
- **Config Drift Note:** `configs/project_config.yaml:47` lists `librosa_v1_61f` vs `feature_config.yaml:5`/`extractor.py:168` (`librosa_v1_65f`) vs `pipeline.py:28` (`musicscope_fe_v2_65f_mel64`). `audio_config.yaml:6` declares `min_duration_seconds: 10.0` while `pipeline.py:258` defaults to `1.0s`.
- **Highest Verified Level:** **Level 5 (`Real features extracted`)** for **GTZAN only**; **Level 3** for other datasets.

### Stage 6: Feature Cache (`src/feature_extraction/pipeline.py:253-377`, `src/services/backup_dataset_service.py`)
- **Input / Output Schema:** Track catalog + extracted rows -> `data/processed/cache/<dataset_id>/{features.parquet, mel_spectrograms.npz, failed_tracks.csv, extraction_status.json}`.
- **Verified Evidence:** Pre-existing GTZAN cache read cleanly (`(999, 85)` + `999` `(64, 128)` tensors, SHA-256 `5b0e6536...`). `test_feature_cache_and_mel.py` PASSED (`11` extracted + `1` corrupt + `n_workers=2` cache hit).
- **Verified Defect (`pipeline.py:309-319`):** Cache hit compares ONLY `(track_id, audio_size_bytes, cache_schema_version)` and NPZ key presence — fails to invalidate on parameter (`target_sr`, `window_seconds`, `n_mels`, `librosa.__version__`), `audio_sha256`, or split/label updates; `max_tracks` partial runs overwrite `mel_spectrograms.npz`. Legacy `services/analytics_service.py:135` still looks for nonexistent `data/processed/music_features.parquet`.
- **Highest Verified Level:** **Level 5** on **GTZAN** cache (pre-existing); **Level 0 real / Level 3 unit** for FMA/Magna/MTG.

### Stage 7: Dataset Builder & Leakage Firewall (`src/preprocessing/dataset_builder.py`)
- **Input / Output Schema:** DataFrame -> fail-closed feature matrix via `select_model_features()` + `FORBIDDEN_MODEL_COLUMNS` (`bool`/`boolean`/`complex`/duplicate-name/unknown rejection).
- **Verified Evidence:** `test_split_leakage.py` PASSED (all Phase 2A & 2A.1 leakage guards verified across clustering, PCA, multilabel, similarity, benchmark).
- **Architectural Gap:** **No unified pre-training `TrainingDatasetBuilder`** cleanly performs `License Filter -> Decode Validation -> SHA Deduplication -> Clean Split Freeze` across backup datasets yet; dedup currently happens inside `run_dataset_benchmark()` AFTER `GTZANAdapter` already emitted overlapping split labels.
- **Highest Verified Level:** **Level 3** for canonical feature firewall (`select_model_features` verified via unit tests and benchmark execution on GTZAN).

### Stage 8: Train / Validation / Test Splitting (`src/validation/splits.py`, `base_adapter.py:assign_artist_grouped_splits`)
- **Verified Evidence:**
  - **MTG `split-0`:** `data/splits/split_audit.json` passed ID/artist overlap checks (`0` overlap) YET documented `25` cross-split duplicate audio SHA-256 groups (`62` tracks).
  - **GTZAN:** `GTZANAdapter` split `999` tracks (`699/150/150`) **before** SHA deduplication, placing `7` exact-SHA duplicate pairs across splits; `run_dataset_benchmark()` subsequently stripped `2` conflicting + `13` duplicate rows leaving `984` tracks (`688/147/149`), still **without artist IDs** (Sturm 2013 caveat).
  - **FMA Small:** Official `set.split` verified with `0` artist/track overlaps across all 3 pairs (`6400/800/800`, and `4142/579/470` post-ND); cross-split audio SHA audit blocked by missing audio.
  - **MagnaTagATune:** `GroupShuffleSplit` verified `0` artist/track overlap (`15886/2646/3110`), missing audio blocks SHA check.
- **Highest Verified Level:** **Level 6** (`984` post-dedup track-only splits produced for GTZAN during `2026-12-05` benchmark with artist-disjoint caveat); **Level 4 (metadata-only)** for FMA/Magna splits; **Level 3** for `splits.py` tests.

### Stage 9: Model Training (`src/classification/multilabel.py`, `src/classification/benchmark.py`)
- **Verified Evidence:**
  - Legacy `multilabel.py:208` (`train_and_evaluate_multilabel_suite`) blocked on real data by `inspect_platform_status().audio_status != 'VERIFIED'`; runnable **only** on synthetic toggle/test fixtures (`test_split_leakage.py` PASSED).
  - Multi-source `benchmark.py:180-556` (`run_dataset_benchmark`) passed synthetic single-label & multi-label tests (`test_ml_benchmark_and_single_label.py` PASSED, including `top_k` & `non_empty_mask`) and was executed historically (`2026-12-05T09:54:50Z`) on **GTZAN** saving `models/experiments/gtzan/` (`model_bundle.joblib`, `model_config.json`, `evaluation_report.json`).
  - **Identified Training/Bundle Defects:** `models/trained/` unused/empty; `benchmark.py:550` stamps `verified_real_data: True` into `model_bundle.joblib` without encoding GTZAN's `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` POC limit or `artist_disjoint_verified: False`; `model_config.json` lacks data/cache/split SHA-256s, hyperparameters, fit duration, and bundle SHA-256; `benchmark.py:437` threshold-tunes `DummyPriorBaseline_OVR` in multi-label mode.
- **Highest Verified Level:** **Level 7** (`Model trained on real data`) ONLY as a pre-migration POC artifact for **`gtzan`** (`models/experiments/gtzan/`); **Level 3** for `multilabel.py` & `FMA`/`Magna` benchmarks. **No new training was executed in this audit.**

### Stage 10: Model Evaluation & Provenance (`src/evaluation/metrics.py`, `src/reporting/generator.py`)
- **Verified Evidence:** `test_model_accuracy.py` & `test_ml_benchmark_and_single_label.py` PASSED. GTZAN `evaluation_report.json` (`2026-12-05`) properly selected `LinearSVC_Calibrated` via validation (`val_macro_f1 = 0.7268`, `test_macro_f1 = 0.6898`, `test_accuracy = 0.7047`; vs `RandomForest` `val = 0.6756`, `test = 0.7307`, `DummyPriorBaseline` `test_accuracy = 0.1007`), preserving strict `cross_taxonomy_comparable` warnings and deduplication audit.
- **Verified Gaps:** Multi-label branch in `benchmark.py:445-452` omits `pr_curves`, `confusion_matrices`, `compute_threshold_sensitivity()`, and `bootstrap_metric_intervals()` (which exist in `metrics.py`); `src/reporting/generator.py:32` hardcodes `dataset_version = OFFICIAL_COMMIT_SHA` (`cafd8e20c2...`) into provenance sidecars.
- **Highest Verified Level:** **Level 8 (Scoped Technical POC with Explicit Caveats)** for `gtzan` pre-migration snapshot (reproducible seed `42` design, valid validation-only selection, caveats logged — **invalidated as a generalizable artist-disjoint benchmark or licensed release model**); **Level 3** for multi-label evaluation parity.

---

## 2. Clean Read-Only Test Suite Execution Record

Executed after pre-baseline verification under **zero-write isolation flags** (`-B -p no:cacheprovider --basetemp="$env:TEMP\ms_ro_pytest"`):
- **Command:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider --basetemp="$env:TEMP\ms_ro_pytest" tests/unit/test_dataset_adapters.py tests/integration/test_backup_datasets_e2e.py tests/unit/test_feature_cache_and_mel.py tests/unit/test_feature_extraction.py tests/unit/test_ml_benchmark_and_single_label.py tests/unit/test_model_accuracy.py tests/unit/test_audio_validation.py tests/unit/test_track_uniqueness.py tests/unit/test_archive_pilot.py tests/leakage/test_split_leakage.py -ra`
- **Outcome:** **`46 passed in 146.04s (0:02:26)`** (`0 failed`, `0 skipped`).
- **Coverage Scope Note:** Remaining test suites not in that 10-file subset (such as `tests/dashboard/test_streamlit_smoke.py` or `tests/unit/test_research_report_generator.py`) were **NOT executed** during this read-only verification turn so `outputs/exports/` would remain undisturbed.

---

## 3. UI & Notebook Training Coupling Status

Inspection of `app.py`, `dashboard/components/sidebar.py`, `dashboard/components/page_helpers.py`, `dashboard/components/backup_datasets.py`, `pages/01_Overview.py`, `pages/02_Dataset_Explorer.py`, `pages/03_Audio_Features.py`, `pages/08_Genre_Classification.py`, `pages/09_Model_Evaluation.py`, and `scripts/build_notebooks.py` confirms:
- `render_backup_datasets_overview()`, `render_backup_feature_cache_section()`, and `render_backup_ml_section()` render real cached GTZAN results honestly and gate missing FMA/Magna models (`AppTest` checks in `test_backup_datasets_e2e.py` PASSED).
- Primary top sections of `app.py`, `sidebar.py`, `page_helpers.py`, `pages/08`, `pages/09`, `pages/10` (`classification_available`), and `scripts/build_notebooks.py` remain MTG-coupled via `inspect_platform_status()`, `data/processed/music_features.parquet`, `models/trained/`, and `"MTG_JAMENDO_VERIFIED_PILOT"`.
