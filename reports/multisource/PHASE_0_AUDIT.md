# PHASE 0 — READ-ONLY REPOSITORY AUDIT (`MusicScope AI`)

- **Audit Timestamp (Local):** `2026-12-12`
- **Repository Root:** `D:\CSA\MusicScope AI`
- **Current Git Branch / HEAD:** `phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a` (with `origin/phase-8-accuracy-reliability` at `4e1c66786204f49f27eef896fbd51d893068af9c`)
- **Working Tree State Before Audit:** Unchanged (`6` pre-existing modified provenance JSONs in `outputs/exports/*_provenance.json`; zero source-code edits)
- **Active Runtime Verified:** `.venv\Scripts\python.exe` — `Python 3.14.8`, `pandas 3.1.1`, `numpy 2.5.5`, `scipy 1.18.1`, `scikit-learn 1.9.1`, `librosa 1.0.1`, `soundfile 0.14.0`, `streamlit 1.67.0`, `pyarrow 26.0.1`, `statsmodels 0.15.0` (`torch` and `xgboost` absent in `.venv`; `torch 2.15.0+cpu` present only in global `py -3.14`)
- **Local Storage Baseline Verified:** Drive `D:` has `42.17 GB` free (`162.35 GB` used); `data/` currently consumes `4,226.62 MB` (`~4.13 GiB`: `backup/gtzan` `2,432.59 MB`, `backup/fma` `1,650.44 MB`, `raw` `76.82 MB`, `backup/magnatagatune` `28.73 MB`, `manifests` `22.1 MB`, `processed` `13.02 MB`, `metadata` `2.73 MB`, `synthetic` `0.18 MB`, `splits` `0.02 MB`).

---

## Executive Summary of Codebase State

The repository no longer relies solely on MTG-Jamendo: commit `73f7ac2` ("update") already introduced an initial 4-dataset backup integration layer (`BACKUP_DATASET_AUDIT.md`, `BACKUP_DATASET_IMPLEMENTATION_REPORT.md`, `src/data/adapters/`, `src/feature_extraction/pipeline.py`, `src/classification/benchmark.py`, `src/services/backup_dataset_service.py`, `dashboard/components/backup_datasets.py`, and GTZAN local artifacts). However, **rigorous inspection reveals critical architectural coupling, schema fragmentation, leakage-guard gaps, latent multi-label runtime defects, and `.gitignore` tracking hazards** that block clean scaling to 11 diverse MIR/audio/metadata sources across 6 distinct tasks.

---

## 1. Existing MTG-Jamendo Ingestion Dependencies

| File Path | Symbols | Lines | Finding & Coupling Impact |
|---|---|---:|---|
| `src/config.py` | `RAW_METADATA_DIR`, `RAW_AUDIO_DIR`, `AUDIO_PILOT_DIR`, `EXPECTED_PILOT_ARCHIVE`, `EXPECTED_PILOT_TAR_SHA256`, `OFFICIAL_COMMIT_SHA` | `L15-36` | Hardcodes MTG-Jamendo commit `cafd8e20c265ed84f1e61f1c875327971f43a62f` and bucket-10 archive `raw_30s_audio-10.tar` SHA-256 `05859d91...`. |
| `src/config.py` | `PlatformStatus`, `inspect_platform_status()` | `L56-142` | Inspects ONLY `RAW_METADATA_DIR / "data/raw_30s_cleantags_50artists.tsv"`, `MANIFESTS_DIR / "audio_licenses.csv"`, `RAW_AUDIO_DIR`/`AUDIO_PILOT_DIR` MP3s, and `TRAINED_MODELS_DIR/*.joblib`. Hardcodes `lic_total = 55701` / `lic_eligible = 36728` (`L103-105`) and `metadata_tracks_count = 55609` (`L130`), completely ignoring `data/backup/*` and `models/experiments/gtzan/`. |
| `src/ingestion/metadata.py` | `EXPECTED_HEADER`, `TRACK_ID_RE`, `ARTIST_ID_RE`, `ALBUM_ID_RE`, `OFFICIAL_METADATA_FILES`, `TrackRecord`, `parse_autotagging_tsv()` | `L17-244` | Strictly bound to MTG variable-column TSV schema (`TRACK_ID`, `ARTIST_ID`, `ALBUM_ID`, `PATH`, `DURATION`, `TAGS`), `^track_\d+$` regex (`L22`), and prefixes `genre---`, `instrument---`, `mood/theme---` (`L203-208`). |
| `src/ingestion/licenses.py` | `LICENSE_URL_RE`, `JAMENDO_URL_RE`, `PATH_TRACK_ID_RE`, `CC_CATEGORY_RULES`, `_classify_license()`, `parse_audio_licenses()` | `L13-191` | Parses ONLY MTG's 3-line block text format (`audio_licenses.txt`) with `^\d{2}/(?P<num_id>\d+)\.mp3$` (`L15`) and `from Jamendo:` regex (`L14`). Cannot parse FMA license strings, Zenodo metadata, FSD50K per-clip licenses, or unclear benchmarks (GTZAN). |
| `src/ingestion/pilot.py` | `select_pilot_candidates_from_bucket()` | `L23-102` | Hardcodes MTG bucket `10`, `split-0`, `parse_autotagging_tsv()`, and Jamendo `sha256` naming. |
| `src/ingestion/channels.py` | `probe_official_audio_channels()` | `L37-92` | Hardcodes MTG endpoints (`cdn.freesound.org/mtg-jamendo/`, `essentia.upf.edu`, `zenodo.org/api/records/3826813`, `drive.google.com/uc`). |
| `src/ingestion/archive_pilot.py` | `safe_extract_tar()`, `match_pilot_candidates()`, `validate_pilot_extracted_audio()`, `evaluate_pilot_quality_gate()` | `L139-510` | Security controls (traversal/symlink/disk-budget checks on `L51-189`) are strongly reusable, but track matching (`L193-245`) hardcodes MTG `<bucket>/<id>.mp3` path conventions. |
| `src/validation/splits.py` | `SplitLeakageError`, `audit_split_partitions()`, `load_official_track_sha256()`, `audit_cross_split_checksums()` | `L13-138` | Calls `parse_autotagging_tsv()` (`L34`, `L116`) and assumes `track_<07d>` IDs (`L104`). Does NOT generalize to CSV/Parquet multi-source catalogs. |
| `src/data/adapters/mtg_adapter.py` | `MTGJamendoAdapter` | `L27-158` | Wraps `load_metadata_catalog()` and `inspect_platform_status()`; keeps MTG-specific taxonomy (`mtg_jamendo_87_genres`) and returns `audio_path = None` (`L84`). |

---

## 2. Dataset Schemas and Canonical Data Structures

Currently, the codebase maintains **three incompatible schemas** across legacy MTG, backup adapters, and listener analytics:

1. **Legacy MTG Catalog Schema (`24` columns, `data/metadata/metadata_catalog.parquet`):**
   - Defined in `src/preprocessing/dataset_builder.py::build_verified_metadata_catalog()` (`L110-163`):
     `track_id`, `artist_id`, `album_id`, `audio_relative_path`, `duration_seconds`, `track_title`, `artist_name`, `album_name`, `release_date`, `genre_tags`, `instrument_tags`, `mood_theme_tags`, `n_genre_tags`, `n_instrument_tags`, `n_mood_theme_tags`, `n_total_tags`, `split`, `license_category`, `license_status`, `eligibility_decision`, `license_url`, `is_pilot_candidate`, `audio_available_locally`, `data_origin`.
   - Documented in `docs/DATA_DICTIONARY.md` (`L7-36`).

2. **Backup Adapter Canonical Schema (`15` columns):**
   - Defined in `src/data/adapters/base_adapter.py::STANDARD_METADATA_COLUMNS` (`L24-40`):
     `track_id`, `dataset_id`, `artist_id`, `artist_name`, `title`, `audio_path`, `duration_seconds`, `task_type`, `taxonomy_name`, `target_labels`, `primary_label`, `split`, `license_info`, `is_corrupted`, `corruption_reason`.
   - Accompanied by immutable dataclasses `DatasetDescriptor` (`L44-59`) and `DatasetVerificationManifest` (`L63-88`).
   - Registry (`src/data/adapters/dataset_registry.py`): `ADAPTER_CLASSES` (`L16-21`) and `list_dataset_ids()` (`L24-26`) return `["mtg_jamendo", "magnatagatune", "gtzan", "fma_small"]`.
   - **Schema Gaps for Multi-Source:** Lacks explicit `license_category` / `commercial_allowed` / `eligibility_decision`, lacks `sample_rate_native_hz` & `audio_format` at track level, lacks `task_domain` (`genre`, `tagging`, `instrument`, `emotion`, `audio_event`, `recommendation`), lacks `label_type` (`multi_label`, `single_label`, `sparse_binary`, `continuous_static`, `continuous_dynamic_2hz`, `metadata_only`), lacks `mask_labels` (required for OpenMIC-2018 sparse observations), and lacks `source_track_id` / `external_ids` (needed for cross-dataset deduplication between FMA, OpenMIC-2018, DEAM, and MTG-Jamendo).

3. **Feature Cache Schema (`musicscope_fe_v2_65f_mel64`):**
   - Defined in `src/feature_extraction/pipeline.py` (`L28`, `L226-250`): stores `19` metadata/audit columns (`track_id`, `dataset_id`, `artist_id`, `artist_name`, `title`, `audio_path`, `audio_sha256`, `audio_size_bytes`, `native_sample_rate_hz`, `target_sample_rate_hz`, `duration_seconds`, `task_type`, `taxonomy_name`, `target_labels`, `primary_label`, `split`, `license_info`, `tempo_reliable`, `tempo_stability_score`, `cache_schema_version`) plus `65` Librosa features (`FEATURE_NAMES`).
   - Compare with synthetic schema (`src/preprocessing/dataset_builder.py` `L241`): `["track_id", "artist_id", "split", "genre_tags", "is_synthetic", "data_origin", *FEATURE_NAMES]` (`71` columns). Notice real cached features use `target_labels`, whereas synthetic & legacy pipelines expect `genre_tags`!

4. **Listener Analytics Schemas:**
   - Defined in `src/listener_analytics/schemas.py`: `VOLUNTARY_SURVEY_SCHEMA` (`L12-23`, 10 cols), `LISTENING_SESSION_SCHEMA` (`L25-32`, 6 cols), `ListenerDataValidationResult` (`L55-64`), strict consent coercion `_coerce_strict_consent_bool()` (`L38-51`), PII/Spotify check `src/listener_analytics/privacy.py::check_no_pii_or_spotify_leak()` (`L60-83`).

---

## 3. Audio Ingestion, Validation and Feature Extraction

| File Path | Symbols | Lines | Finding & Limitations |
|---|---|---:|---|
| `src/audio/validator.py` | `AudioValidationResult`, `validate_audio_file()` | `L16-185` | Reads header via `soundfile.info()`, decodes full file via `librosa.load(sr=target_sr, mono=True)`, enforces `min_duration_s=1.0`, verifies SHA-256 and finite floats. **Caveats for multi-source:** (a) FSD50K has legitimate clips as short as `0.3s` (<`1.0s` threshold); (b) `validate_audio_file` decodes the *entire* audio file in RAM, which is risky for full-length FMA/DEAM tracks (e.g., 10–30 min live tracks); (c) `configs/audio_config.yaml` (`L6`) specifies `min_duration_seconds: 10.0` while code uses `1.0` (`extractor.py` `L19`); (d) MagnaTagATune & NSynth native audio is `16 kHz` while `SAMPLE_RATE_HZ = 22050` (`extractor.py` `L15`) — upsampling `16 kHz -> 22.05 kHz` inserts empty spectrum above `8 kHz` (`spectral_rolloff`, `spectral_contrast`, higher MFCC filterbanks will reflect zeroed Nyquist energy!). |
| `src/feature_extraction/extractor.py` | `FEATURE_DEFINITIONS`, `FEATURE_NAMES`, `select_deterministic_window()`, `extract_features_from_waveform()`, `extract_pilot_feature_table()` | `L15-215` | `65` Librosa features (`librosa_v1_65f`), mismatching legacy `configs/project_config.yaml` (`librosa_v1_61f`, `L47`). `select_deterministic_window()` (`L77-83`) crops center `30s` — valid for stationary music tagging/genre, but **loses temporal alignment for DEAM dynamic 2 Hz Valence/Arousal sequences** and wastes compute on 4s NSynth single notes. `extract_pilot_feature_table()` (`L173-215`) is MTG-only. |
| `src/feature_extraction/pipeline.py` | `CACHE_SCHEMA_VERSION`, `compute_tempo_reliability()`, `compute_log_mel_spectrogram()`, `extract_and_cache_dataset_features()` | `L28-377` | Solid single-pass extraction + `failed_tracks.csv` error isolation + `ProcessPoolExecutor`. **Critical Gaps:** (1) Cache hit check (`L308-314`) inspects ONLY `track_id`, `cache_schema_version`, and `audio_size_bytes` — it ignores `target_sr`, `window_seconds`, `n_mels`, `target_mel_frames`, and content `audio_sha256`; (2) `mel_spectrograms.npz` (`L354-355`) bundles ALL spectrograms into one monolithic compressed archive in RAM (`dict[tid -> ndarray]`), which will fail/OOM on 20k–300k clip datasets (OpenMIC, FMA Medium/Large, FSD50K, NSynth); (3) **No frame-level / 500 ms sequence export** needed for DEAM dynamic emotion regression. |
| `src/data/adapters/gtzan_adapter.py` | `GTZANAdapter._discover_audio_files()` | `L72-96` | Properly ignores macOS `._*` AppleDouble sidecars (`L91-93`); `data/backup/gtzan/` contains 1,000 valid/corrupt `.wav` candidates + `1,000` `._*` sidecars on disk. Lacks native support for Sturm (2013) fault-filtered splits. |
| `src/data/adapters/fma_adapter.py` | `FMAAdapter.load_metadata()` | `L80-134` | Hardcoded ONLY to `subset_col == "small"` (`L87`, `8,000` tracks) and `genre_top` single-label (`L93`). Does NOT expose `medium` (`25k`), `large`/`full` (`106,574`), multi-label `genres_all`, or per-track license filtering (`NC`/`ND` exclusion!). Note `echonest.csv` was already deleted from local `data/backup/fma/metadata/fma_metadata/`. |
| `src/data/adapters/magnatagatune_adapter.py` | `MagnaTagATuneAdapter` | `L29-305` | Enforces `assign_artist_grouped_splits()` (`L171-178`) preventing the 45-artist overlap present in upstream `0-b/c/d-f` folder splits (`L232-245`). Drops `4,221` untagged clips cleanly when `clean_only=True`. Note `load_metadata()` calls `assign_artist_grouped_splits()` dynamically and also reads raw TSV every call without caching. |

---

## 4. K-Means, PCA, Classification & Similarity Dependencies

| File Path | Symbols | Lines | Finding & Critical Defects |
|---|---|---:|---|
| `src/preprocessing/dataset_builder.py` | `FORBIDDEN_MODEL_COLUMNS`, `assert_no_leakage_columns()` | `L21-56` | **CRITICAL LEAKAGE-FIREWALL GAP:** `FORBIDDEN_MODEL_COLUMNS` (`L21-49`) lists legacy MTG names (`genre_tags`, `track_title`, `audio_relative_path`, `license_category`, etc.), but is **MISSING canonical adapter & feature-cache non-feature columns**: `dataset_id`, `title`, `audio_path`, `audio_sha256`, `audio_size_bytes`, `native_sample_rate_hz`, `target_sample_rate_hz`, `task_type`, `taxonomy_name`, `target_labels`, `primary_label`, `license_info`, `is_corrupted`, `corruption_reason`, `cache_schema_version`, `tempo_reliable`, `tempo_stability_score`! Passing multi-source feature DataFrames directly to `kmeans_pipeline.py` or `pca_pipeline.py` can leak metadata or crash on strings unless sliced explicitly to `FEATURE_NAMES`. |
| `src/clustering/kmeans_pipeline.py` | `run_kmeans_k_sweep()`, `fit_kmeans_clustering()`, `analyze_posthoc_genre_composition()` | `L18-116` | Fits `SimpleImputer(median)` + `StandardScaler` + `KMeans`. `analyze_posthoc_genre_composition()` (`L97-116`) works on delimited string series (`L104-106`, uses `ignore_index=True`), while `pages/06_KMeans_Clustering.py` (`L129-131`) checks specifically for `"genre_tags" in work_df.columns` — silently skipping post-hoc analysis on canonical `target_labels` DataFrames. |
| `src/dimensionality_reduction/pca_pipeline.py` | `fit_pca_analysis()`, `compare_kmeans_before_after_pca()` | `L20-108` | Train-only `StandardScaler + PCA` (`L26-39`) relies on `assert_no_leakage_columns()` (`L27`, `L38`, `L82`) — inherits the `FORBIDDEN_MODEL_COLUMNS` gap above. |
| `src/classification/multilabel.py` | `select_train_genre_vocabulary()`, `encode_multilabel_targets()`, `train_and_evaluate_multilabel_suite()` | `L39-299` | Hardcodes MTG blocker (`inspect_platform_status().audio_status != "VERIFIED"`, `L208-213`), requires `"genre_tags"` & `"artist_id"` columns (`L217`), and `save_verified_model_bundle()` (`L302-309`) checks only `is_synthetic`. Cannot run dense multi-label benchmarks for MagnaTagATune or MTG without bypassing its MTG check or routing through `benchmark.py`. |
| `src/classification/benchmark.py` | `run_dataset_benchmark()`, `_extract_mel_summary_matrix()`, `check_optional_backends()` | `L61-497` | **CONFIRMED LATENT DEFECT (`multi_label` branch, `L340-406`):** (1) `L345` calls `select_train_genre_vocabulary(tr_lists, min_support=min_genre_support, max_genres=top_k_tags)` — `multilabel.py:L41` defines `top_k`, **NOT `max_genres`** (raises `TypeError`); (2) `L346-348` unpacks `y_train, label_names = encode_multilabel_targets(...)` — `multilabel.py:L60,66` returns a **3-tuple `(Y, mlb, non_empty_mask)`**, raising `ValueError: too many values to unpack` and omitting `non_empty_mask` row filtering on `X_train`/`mel_train` + `mlb.classes_` conversion! Only the `single_label` branch (`L271-339`, GTZAN) was actually exercised. Additionally: (3) `check_optional_backends()` (`L61-85`) checks `xgboost`/`torch`, yet NO `XGBClassifier` or PyTorch `CNN` model class is implemented anywhere in `benchmark.py`; (4) No continuous regression / Pearson $r$ / RMSE support for emotion (DEAM) and no sparse observation mask support (`Y_mask`) for OpenMIC-2018. |
| `src/services/music_similarity.py` | `get_available_similarity_features()`, `prepare_scaled_similarity_pool()`, `search_similar_tracks()` | `L67-327` | Clean Spotify column blocker (`L70-72`), reference-split (`train`) fit (`L127-141`), O(N*d) vector search, and covariance rank/condition guard for Mahalanobis (`L207-227`). However `display_meta_cols` (`L239`) looks for legacy MTG columns (`genre_tags`, `license_category`) and metadata feature fallback (`L15-21`) hardcodes 5 MTG catalog counts. |

---

## 5. Synthetic-Data Generation and Isolation Safeguards

- **Audio synthetic fixture (`src/preprocessing/dataset_builder.py`):** `generate_synthetic_feature_dataset()` (`L174-246`) & `load_or_create_synthetic_demo()` (`L249-254`) generate `240` records (`data/synthetic/synthetic_audio_features.parquet`) stamped with `"is_synthetic": True` (`L212`) and `"data_origin": "SYNTHETIC DATA — FOR UI/TESTING ONLY"` (`L213`).
- **Listener synthetic demo (`src/listener_analytics/analytics.py`):** `SYNTHETIC_LISTENER_ORIGIN` (`L29`) and `generate_synthetic_listener_demo()` (`L94-184`) generate 120 surveys / 480 sessions isolated from `data/listener_data/`.
- **Persistence & Benchmark Guards:**
  - `src/classification/multilabel.py`: blocks training real data when MTG `audio_status != "VERIFIED"` (`L208-213`), requires `allow_synthetic=True` (`L214-215`), refuses saving synthetic bundles (`save_verified_model_bundle()`, `L307-308`).
  - `src/classification/benchmark.py`: blocks synthetic datasets unless `allow_synthetic=True` (`L193-194`), sets `verified_real_data = False` if synthetic (`L434`), and sets `if save_artifacts and not allow_synthetic:` (`L477`) before writing to `models/experiments/<dataset_id>/`. **Minor gap:** `models/experiments/` (`gtzan`) is separate from `models/trained/` (which `src/config.py:L88` inspects), causing `trained_model_available=False` globally even while GTZAN trained artifacts exist on `pages/08` and `09`.
  - `dashboard/components/backup_datasets.py`: explicitly warns when `evaluation_report.json` is missing (`L277-283`) and enforces `cross_taxonomy_caveat` (`L93-98`, `L290`).

---

## 6. Dataset Manifests, Checksums, Provenance & Git Tracking

- **MTG-Jamendo Manifests (`VERIFIED` baseline):** `data/raw/metadata/download_manifest.json` (31 pinned files), `data/manifests/{audio_licenses.csv, exclusions.csv, pilot_candidates_proposed.csv, pilot_actual.csv, pilot_missing.csv, audio_channel_probe.json}`, `data/splits/split_audit.json`, `reports/archive_readiness_audit.json`.
- **Backup Manifests & Local Caches:**
  - `configs/datasets/datasets_registry.yaml` (`L1-97`): YAML descriptor registry for `4` datasets (`mtg_jamendo`, `magnatagatune`, `gtzan`, `fma_small`).
  - `data/manifests/{mtg_jamendo,magnatagatune,gtzan,fma_small}_manifest.json`: verified per-dataset `DatasetVerificationManifest` JSONs.
  - Ad-hoc checksum/validation caches: `data/backup/fma/checksum_cache.json`, `data/backup/gtzan/archive_checksum_cache.json`, `data/backup/gtzan/audio_validation_cache.json`, `data/processed/cache/gtzan/{extraction_status.json, failed_tracks.csv}`. Notice inconsistent naming (`checksum_cache.json` vs `archive_checksum_cache.json`) and lack of a unified download-history or provenance ledger.
- **Provenance Export Hardcoding:**
  - `src/reporting/generator.py::build_provenance_record()` (`L21-43`) hardcodes `"dataset_version": OFFICIAL_COMMIT_SHA` (`L32`) regardless of `source_dataset`.
  - `src/services/research_report_generator.py::generate_research_report()` (`L474-507`) hardcodes MTG commit SHA, `metadata_catalog.parquet` + `synthetic_audio_features.parquet` fingerprints (`L480-483`), and MTG text (`L430-435`), offering zero support for backup or multi-source reports (DEAM, FMA, OpenMIC, FSD50K, GTZAN).
- **`.gitignore` Tracking Defect (Verified via `git log -6` & `git check-ignore`):**
  - `.gitignore` (`L13-34`) ignores `data/raw/`, `data/interim/`, `data/processed/*.parquet`, `models/experiments/*.json`, `*.mp3`, `*.wav`, `*.tar.gz`, `*.zip`, **but does NOT ignore** `data/backup/` uncompressed metadata CSVs (`fma_metadata/features.csv` 951 MB, `tracks.csv` 260 MB, `raw_tracks.csv` 122 MB), `data/processed/cache/<ds>/*.parquet|*.npz`, or `models/experiments/<ds>/*.json|*.joblib`. Consequently, local commit `73f7ac2` tracked large extracted dataset CSVs and binary model artifacts in Git history! Any multi-source expansion without fixing `.gitignore` rules first would catastrophically bloat Git repositories.

---

## 7. Streamlit Pages Depending on Current Schemas

| Page / Component | Line Refs | Current Schema / Dataset Coupling | Multi-Source Migration Impact |
|---|---|---|---|
| `app.py` | `L26-72` | Reads `get_verified_overview_metrics()` (`55,609` MTG tracks); text hardcodes MTG-Jamendo and warns `BLOCKED` without surfacing verified backup datasets. | Low regression if kept backward-compatible; UI messaging needs registry awareness. |
| `dashboard/components/sidebar.py` | `L24-37` | Renders fixed 15 `NAV_PAGES` links + MTG-only governance stats (`cafd8e20c2`, `55,609`, `349`). | Must keep `len(NAV_PAGES) == 15` (`test_localization_vi.py:L23`). |
| `dashboard/components/status.py` | `L11-53` | Renders global 4-pill MTG banner (`DATA`, `AUDIO`, `ML`, `SPOTIFY`). | Should preserve MTG contract while allowing secondary active-dataset indicator. |
| `dashboard/components/page_helpers.py` | `L23-45` | `require_feature_dataset_or_preview()` inspects ONLY `data/processed/music_features.parquet` (MTG) or synthetic 240-track Parquet. | **Blocks Pages 04–07** from analyzing real GTZAN/FMA/DEAM extracted feature caches! |
| `pages/01_Overview.py` | `L23-111` | MTG KPIs + `render_backup_datasets_overview()` (`dashboard/components/backup_datasets.py:L66-157`). | `st.columns(len(payload["dataset_ids"]))` (`backup_datasets.py:L76`) creates N KPI cards in 1 row — **11 datasets in 1 row will crush layout readability & cause narrow wrapping**; needs multi-row grid / task filter. |
| `pages/02_Dataset_Explorer.py` | `L24-158` | Strictly loads `load_metadata_catalog()` (`df_meta`), requires `genre_tags`, `instrument_tags`, `mood_theme_tags`, `n_*_tags`, `eligibility_decision`, `track_title`. | Cannot browse `STANDARD_METADATA_COLUMNS` datasets (`gtzan`, `fma_small`, `openmic`, `deam`, `fsd50k`). |
| `pages/03_Audio_Features.py` | `L18-51` | Shows 65f catalog + MTG/synthetic distribution + `render_backup_feature_cache_section()`. | Limited to `backup_ids` without task/domain grouping or dynamic frame feature preview. |
| `pages/04_Statistical_Analysis.py` | `L29-189` | Gated by `require_feature_dataset_or_preview()`, iterates `FEATURE_NAMES`. | Cannot select real backup dataset caches unless `page_helpers.py` exposes dataset selector. |
| `pages/05_Correlation_Analysis.py` | `L30-114` | Gated by `require_feature_dataset_or_preview()`, expects `FEATURE_NAMES` + `split`. | Same as Page 04; also could support DEAM valence/arousal correlation targets later. |
| `pages/06_KMeans_Clustering.py` | `L42-148` | Expects `FEATURE_NAMES` and checks `"genre_tags" in work_df.columns` (`L129`) for post-hoc overlay. | Needs `target_labels` / `primary_label` fallback if backup datasets are enabled. |
| `pages/07_PCA_Analysis.py` | `L36-119` | Expects `FEATURE_NAMES` and checks `"genre_tags"` (`L75`). | Same as Page 06. |
| `pages/08_Genre_Classification.py` & `pages/09_Model_Evaluation.py` | `08:L22-124`, `09:L26-167` | Top sections gated on MTG/synthetic; bottom calls `render_backup_ml_section()`. | `backup_datasets.py` (`L296-377`) handles only `classification` (`single_label` / `multi_label`); lacks emotion regression plots (Valence/Arousal scatter, RMSE, Pearson $r$) and masked sparse evaluation metrics (`OpenMIC-2018`). |
| `pages/10_Audio_Analyzer.py` | `L23-109` | Checks `analytics_service.analyze_uploaded_audio_bytes()` -> MTG-only `trained_model_available`. | Cannot run live inference using `models/experiments/gtzan/model_bundle.joblib` with explicit dataset-scope disclosure. |
| `pages/11_Research_FAQ.py` | `L66-300` | Encodes static MTG documentation, `DATA_SOURCE_FACTS`, `36,728` vs `36,664`. | Needs optional addendum section without altering verified MTG numbers. |
| `pages/12_Listener_Trends.py` | `L53-394` | Strict `VOLUNTARY_SURVEY_SCHEMA` / `LISTENING_SESSION_SCHEMA`; uses `df_meta["genre_tags"]` only for reference baseline (`L108`). | Independent; safe from audio dataset expansion. |
| `pages/13_Music_Similarity.py` | `L39-150` | Binary radio `"metadata_real"` (55,609 MTG) vs `"synthetic_audio"` (240 synthetic). | Cannot query real verified backup audio feature caches (`gtzan`, `fma_small`, etc.). |
| `pages/14_Research_Reports.py` | `L36-166` | Hardcoded to 7 MTG + synthetic report types (`run_reproducible_research_pipeline`). | Needs dataset-aware report parameter (`dataset_id`) without breaking MTG defaults. |

---

## 8. Tests and Integration Contracts (Compatibility Constraints)

Inspecting `tests/` reveals strict invariants that Phase 2+ MUST preserve:
1. **`tests/unit/test_localization_vi.py` (`L22-88`):** Asserts `len(NAV_PAGES) == 15` (`L23`), `len(PAGE_TEXT) == 15` (`L57`), exact Vietnamese strings in `STATUS_TEXT` (`L50-56`), and `len(load_metadata_catalog()) == 55609` (`L75`). Multi-source UI features MUST be integrated cleanly into existing pages or tabs rather than adding unapproved top-level `pages/15_*.py` entries unless the test contract is updated by owner approval.
2. **`tests/unit/test_cloud_deployment_readiness.py` (`L18-134`):**
   - `packages.txt` must maintain Unix `LF` bytes containing `libsndfile1` & `ffmpeg` (`L32-36`).
   - Zero Windows-only imports across `app.py`, `pages`, `dashboard`, `src` (`L39-46`).
   - AST scan of `app.py`, `pages`, `dashboard`, `src` asserts EVERY top-level third-party import from `import_to_pkg` exists in `requirements.txt` (`L62-97`) and forbids dev/Windows pins (`pytest`, `ipykernel`, `colorama`, etc., `L58`). Optional multi-source packages (`torch`, `xgboost`, `h5py`, `ijson`, `lxml`, `SPARQLWrapper`) MUST use lazy/conditional imports via `importlib` or update `requirements.txt` + `pyproject.toml` together!
   - `test_clean_git_clone_fallback_status_and_license_summary_without_raw_or_manifests` (`L100-134`) asserts `inspect_platform_status()` preserves MTG baseline (`55609`, `55701`, `36728`, `349`, `audio_status="BLOCKED"`, `trained_model_available=False`, `spotify_allowed=False`) and renders Pages `app`, `01`, `02`, `09` in clean clone without error.
3. **`tests/validation/test_platform_security_phase8_3.py` (`L80-150`):** Enforces `set(requirements.txt) == set(pyproject["project"]["dependencies"])` (`L143-150`), blocks removed Python 3.12 stdlib modules (`aifc`, `audioop`, `sunau`, `cgi`, `distutils`, etc., `L103-141`), and enforces `enableXsrfProtection=true` and `maxUploadSize=50` (`L85-86`).
4. **`tests/unit/test_dataset_adapters.py` (`L157-165`):** Currently asserts `list(df_comp["dataset_id"]) == ["mtg_jamendo", "magnatagatune", "gtzan", "fma_small"]` (`L163`). Adding new adapters will require updating or scoping this registry test cleanly.
5. **`tests/unit/test_archive_pilot.py`, `test_audio_manifest.py`, `test_metadata_parser.py`, `test_license_parser.py`, `tests/leakage/test_split_leakage.py`:** Enforce MTG Phase 2 evidence & non-leakage rules (`32,572` train rows, `55,701` licenses, `18,973` exclusions, `349` pilot candidates, `archive_readiness`).

---

## 9. Potential Breaking Changes from Multi-Source Ingestion

1. **Test Contract Failures (`test_dataset_adapters.py`, `test_cloud_deployment_readiness.py`, `test_platform_security_phase8_3.py`):** Adding adapters to `list_dataset_ids()` immediately breaks `L163` of `test_dataset_adapters.py`; importing `h5py`, `lxml`, `ijson`, or `torch` at module top-level without updating both `requirements.txt` and `pyproject.toml` breaks CI/cloud readiness tests or Streamlit Cloud installs.
2. **Label / Taxonomy Conflation Error:** Trying to reuse `multilabel.py` / `benchmark.py` blindly across `OpenMIC-2018` (sparse partial observations), `NSynth` (4s monophonic notes), `FSD50K` (non-music audio events), `DEAM` (continuous 2 Hz Valence/Arousal regression), and `GTZAN`/`FMA` (genres) will produce invalid metrics (`0` treated as false negatives in OpenMIC; regression impossible in `benchmark.py`; macro-F1 crashes on multi-label bug in `benchmark.py:L345-348`).
3. **Cross-Dataset Data Leakage:** `OpenMIC-2018` (`20,000` clips) and `DEAM` (`1,802` clips) contain tracks sourced from **FMA** and **Jamendo (MTG-Jamendo)**! Without cross-source audio SHA-256 + acoustic/title fingerprinting deduplication, combining datasets even for representation learning or transfer evaluation leaks test recordings across benchmarks.
4. **Acoustic Sampling-Rate Distribution Shift (`16 kHz` vs `22.05 kHz` vs `44.1 kHz`):** Mixing `16 kHz` sources (`MagnaTagATune`, `NSynth`) with `44.1 kHz` (`FMA`, `FSD50K`, `DEAM`, `OpenMIC`) and `22.05 kHz` (`GTZAN`) under fixed `sr=22050` upsamples `16 kHz` files, inducing artificial high-frequency spectral rolloff/zeroing between `8 kHz` and `11.025 kHz` (`librosa_v1_65f` distribution shift).
5. **Memory & Storage Exhaustion:** Monolithic `.npz` Mel cache (`mel_spectrograms.npz`) and 951 MB FMA CSV eager reads (`pd.read_csv(features.csv)`) will exhaust local `42.17 GB` disk or Streamlit Cloud's `~1 GB` RAM budget once larger datasets are ingested.
6. **Governance & Policy Contamination (Spotify / Echo Nest & Non-Commercial Licenses):** Ingesting **MSD** (`The Echo Nest` / Spotify), **FMA `echonest.csv`**, or **Freesound `CC Sampling+`** / **GTZAN** into unflagged pipelines violates MusicScope's strict no-Spotify and open-license provenance guarantees.
7. **Git Repository Bloat:** Without fixing `.gitignore` to ignore `data/backup/`, `data/processed/cache/`, and `models/experiments/`, multi-source files risk being committed into Git like `fma_metadata/features.csv` (951 MB) in `73f7ac2`.
