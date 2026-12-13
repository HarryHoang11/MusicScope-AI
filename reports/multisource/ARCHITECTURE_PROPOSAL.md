# PHASE 1 — MULTI-SOURCE ARCHITECTURE PROPOSAL

> **Design Principle:** Evolve MusicScope AI's existing 4-dataset backup adapter foundation (`src/data/adapters/`) into a clean, schema-validated, license-enforced, **task-isolated** multi-source MIR architecture **without breaking** existing 15-page Vietnamese Streamlit navigation, Dark-Navy theme, synthetic-listener safeguards, or Phase 2 MTG-Jamendo provenance contracts.

---

## 1. End-to-End Pipeline Architecture

```mermaid
flowchart TD
    SR["1. Source Registry\n(YAML + Status Enum)"] --> LV["6. License Validator\n(Policy & Track CC Gate)"]
    SR --> DM["3. Download Manager\n(Resume, Throttle, Multi-part ZIP/TAR, Free-Disk Check)"]
    DM --> MP["4. Metadata Parser\n(Format-Specific Schemas + KG IDs)"]
    DM --> AV["5. Audio Validator\n(Per-Task Min Duration, SR/Nyquist Check, Corruption)"]
    LV --> MP
    LV --> AV
    MP --> DD["7. Cross-Source Deduplication Engine\n(SHA-256 + Metadata + Artist Closure)"]
    AV --> DD
    DD --> CDM["8. Canonical Data Model v2\n(Immutable Track + Task-Specific Target Tables)"]
    CDM --> FE["9. Sharded Feature Extraction Pipeline\n(65f Parquet + Sharded Mel + 2 Hz Sequences)"]
    CDM --> SM["10. Dataset Split Manager\n(Artist & Cluster-Disjoint Splits + Zero-Leakage Fitting)"]
    FE --> SM
    SM --> T1["Task 1: Genre (FMA, GTZAN)"]
    SM --> T2["Task 2: Multi-Label Tags (MTT, MTG*)"]
    SM --> T3["Task 3: Instruments (NSynth, OpenMIC*)"]
    SM --> T4["Task 4: Emotion 2Hz/Static V-A (DEAM)"]
    SM --> T5["Task 5: Audio Events (AudioSet Emb, FSD50K)"]
    SM --> T6["Task 6: Similarity & KG (Wikidata, Features)"]
    LV --> PR["11. Immutable Provenance Registry\n(SHA-256, Citations, Split Audits, Commercial Flag)"]
    SM --> PR
```

---

## 2. Evaluation of the 11 Required Architectural Components

### 2.1 Source Registry (`configs/datasets/datasets_registry.yaml` + `src/data/adapters/dataset_registry.py`)
- **Current State (`[VERIFIED]`):** Manages 4 dataset IDs (`mtg_jamendo`, `magnatagatune`, `gtzan`, `fma_small`) strictly asserted by `tests/unit/test_dataset_adapters.py:L163` (`list_dataset_ids()` exact match). Missing typed lifecycle status enum (`AVAILABLE`, `FEATURES_ONLY`, `METADATA_ONLY`, `LICENSE_REVIEW`, `BLOCKED`, `LINK_ONLY`, `PARTIALLY_AVAILABLE`) and storage/feature-profile fields.
- **Proposed Evolution:** Keep `list_dataset_ids()` returning the legacy 4 IDs (or introduce `list_enabled_dataset_ids(task=..., include_blocked=False)`) so zero existing adapter tests break while registering new sources (`deam`, `nsynth_valid_test`, `openmic_2018`, `audioset_features`, `fsd50k`, `wikidata_sparql`) with:
  - `availability_status` (7-state enum), `governance_status`, `task_type`, `min_required_disk_gb`, `requires_external_storage`, `audio_profile` (`min_duration_sec`, `expected_sr_hz`), `official_urls`, and `attribution_citation`.

### 2.2 Independent Dataset Adapters (`src/data/adapters/`)
- **Current State (`[VERIFIED]`):** `BaseDatasetAdapter` cleanly defines `DatasetDescriptor`, `DatasetVerificationManifest`, and 15 `STANDARD_METADATA_COLUMNS`, implemented by `MTGJamendoAdapter`, `MagnaTagATuneAdapter`, `GTZANAdapter`, and `FMAAdapter`. Weaknesses: `FMAAdapter` reads `('track', 'license')` without validating CC restrictions; no adapter handles sparse observation masks (OpenMIC), 2 Hz sequential labels (DEAM), TFRecord embeddings (AudioSet), or SPARQL entity graphs (Wikidata).
- **Proposed Evolution:** Retain `BaseDatasetAdapter` and add independent task-aware adapters ONLY for sources passing license & storage gates:
  - `DEAMAdapter` (static + 2 Hz V/A time-series + source crosswalk to Jamendo/FMA/MedleyDB)
  - `NSynthAdapter` (`jsonwav` tar/folder reader, `instrument_family`, `instrument_source`, instrument-disjoint splits)
  - `OpenMICAdapter` *(gated behind owner Spotify-sponsorship clearance)* (`(Y, obs_mask)` sparse 20-instrument arrays + `vggish.npz`)
  - `AudioSetFeaturesAdapter` (`ontology.json` + CSVs + precomputed 128-d TFRecord embeddings; zero YouTube fetch logic)
  - `FSD50KAdapter` *(eval / cloud tier)* (per-clip license parser + ontology hierarchy)
  - `WikidataSPARQLAdapter` *(knowledge graph enrichment ONLY)*

### 2.3 Download Manager (Evolving `src/ingestion/archive_pilot.py`)
- **Current State (`[VERIFIED]`):** `archive_pilot.py` handles MTG archive headers and resume logic for small pilot tar fetches, NOT multi-part archives (`.zip.001..003` or `.z01..z05`), HTTP bandwidth throttling (MIRG `~0.16–0.30 MB/s`), or OS free-disk gating.
- **Proposed Evolution:** Build `src/ingestion/download_manager.py`:
  1. **Host Allowlist & Anti-Circumvention Guard:** Download ONLY directly from registry-verified official endpoints (`os.unil.cloud.switch.ch`, `zenodo.org`, `cvml.unige.ch`, `mirg.city.ac.uk`, `download.magenta.tensorflow.org`, `storage.googleapis.com/us_audioset`, `huggingface.co/datasets/marsyas/gtzan`, `query.wikidata.org/sparql`). Refuse YouTube URLs, Cloudflare-gated scraping, or credentialed endpoints when unconfigured.
  2. **Disk Headroom Preflight:** Query `shutil.disk_usage()`; abort BEFORE download if `free_bytes < peak_bytes_needed + 10 GiB`.
  3. **Resumable Chunked Fetch + Streaming Verification:** Support HTTP `Range` resume, progress checkpoints, exponential backoff for `mirg.city.ac.uk` (`0.2 MB/s`), and immediate SHA-256 / MD5 / SHA-1 check.
  4. **Archive Handling + Rolling Cleanup:** Python-native binary concatenation (`shutil.copyfileobj` stream without doubling RAM) for `mp3.zip.001..003`; explicit `7z` / multi-part detector (`fail loudly with actionable error` rather than crashing `zipfile.ZipFile` on `.z01` files); optional `delete_archive_after_verify=True` flag for tight local disks.

### 2.4 Metadata Parser (`src/ingestion/metadata.py` + Per-Adapter Parsers)
- **Current State (`[VERIFIED]`):** `metadata.py` parses MTG-Jamendo TSV cleanly; `fma_adapter.py` uses `pd.read_csv(..., header=[0, 1], index_col=0)`.
- **Proposed Evolution:** Keep format parsing strictly inside each adapter (`Header-2 MultiIndex CSV`, `UTF-8 JSON-per-note`, `2 Hz CSV with t>=15s alignment`, `SPARQL JSON`), normalize Unicode (`NFC`), strip `._*` macOS AppleDouble artifacts, and extract optional **External Linkage Keys** (`source_track_id`, `fma_track_id`, `jamendo_track_id`, `musicbrainz_id`, `wikidata_qid`, `isrc`) for downstream cross-source deduplication without merging raw label strings.

### 2.5 Audio Validator (`src/audio/validator.py`)
- **Current State (`[VERIFIED]`):** Validates readability via `soundfile.info`/`librosa`, non-empty finite waveform, `min_duration_seconds=1.0`, peak amplitude > threshold (`1e-5`), channels, and SHA-256 (`14` GTZAN duplicates + corrupt `jazz.00054.wav` caught accurately!).
- **Proposed Evolution:**
  1. Parameterize validation profiles per dataset/task (`ValidationProfile`: `min_duration_sec=0.2` for FSD50K vs `1.0` for music clips; filter macOS `._*` hidden sidecars BEFORE touching `soundfile`).
  2. Record **Native Sample Rate & Bandwidth Fidelity Metadata (`native_sr_hz`, `nyquist_hz`, `is_upsampled_from_16khz`)**: MagnaTagATune (`16 kHz`) and NSynth (`16 kHz`) lack energy above `8 kHz`; downstream feature pipelines MUST tag or downsample comparisons rather than mixing `8 kHz`-bandlimited spectral rolloff/centroid features directly against `44.1 kHz` FMA/DEAM audio in cross-corpus models!

### 2.6 License Validator (`src/ingestion/licenses.py` -> New `src/governance/license_validator.py`)
- **Current State (`[VERIFIED]`):** `licenses.py` robustly filters MTG-Jamendo `CC BY-NC-ND` / `BY-ND`, but `FMAAdapter` leaves `'track', 'license'` unfiltered, `package_release.py` omits `data/backup` + `.gz`/`.zip`, and no centralized policy gate governs Spotify/Echo Nest exclusions or `CC Sampling+`.
- **Proposed Evolution:** Every ingest and training run passes through `LicenseValidator.validate(dataset_descriptor, metadata_df, purpose="academic"|"commercial")`:
  - **Hard Blocks:** Reject Spotify/Echo Nest derived features (`echonest.csv`, MSD Echo Nest descriptors unless owner exemption exists), YouTube audio scraping (`AudioSet`), and `OpenMIC-2018` while status = `LICENSE_REVIEW`.
  - **Track-Level CC Parsing:** Normalize license strings (`CC0`, `CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA`, `CC BY-ND`, `CC BY-NC-ND`, `CC Sampling+`, `UNKNOWN`); automatically drop `BY-ND`/`BY-NC-ND`/`Sampling+` tracks for ML derivative feature training per conservative MusicScope policy; drop `NC`/`UNCLEAR_COPYRIGHT` (`GTZAN`, `MTG`, `MTT`, `DEAM`) if `purpose="commercial"`.
  - **Obligation Manifest:** Automatically generate `attribution_requirements.json` alongside every `model_config.json`.

### 2.7 Deduplication Engine (`src/data/dedup.py`)
- **Current State (`[VERIFIED]`):** Intra-dataset SHA-256 hash checking inside `base_adapter.py` (fixed GTZAN 14 duplicates); zero cross-dataset identity tracking.
- **Proposed Evolution:** Three-tier deterministic deduplicator:
  1. **Tier 1 (Byte SHA-256):** Exact compressed/decoded bitstream hash.
  2. **Tier 2 (Acoustic Fingerprint / Decoded Waveform Hash + Duration):** Detect re-encoded copies across bitrates/formats (`44.1 kHz` MP3 vs `10s` OGG snippet or WAV re-encode).
  3. **Tier 3 (Canonical Metadata & Crosswalk Key):** `(normalized_artist, normalized_title)` fuzzy threshold + explicit upstream source provenance (`DEAM metadata.zip` source IDs matching `MTG-Jamendo` / `FMA`; `OpenMIC-2018` matching `FMA` clip IDs!). Output `cross_source_cluster_id` used to ensure **zero leakage across combined research evaluations**.

### 2.8 Canonical Data Model v2 (`STANDARD_METADATA_COLUMNS` Preserved + Task Target Tables)
- **Current State (`[VERIFIED]`):** `STANDARD_METADATA_COLUMNS` has 15 columns (`target_labels` semicolon-joined strings, `primary_label`, `task_type`, `taxonomy_name`). Works for `genre_single_label` and simple `multi_label`, CANNOT losslessly represent continuous 2 Hz curves (DEAM), sparse ternary observation masks `(pos/neg/unobserved)` (OpenMIC), hierarchical ontology DAGs (AudioSet/FSD50K), or 128-d precomputed embeddings.
- **Proposed Evolution:** Preserve the 15-column `tracks_canonical.parquet` summary contract for legacy UI/adapter compatibility while storing normalized task tables alongside it:
  - `tracks_canonical.parquet`: Track & provenance identity (`track_uid`, `dataset_id`, `source_track_id`, `artist_uid`, `cross_source_cluster_id`, `duration_seconds`, `native_sample_rate_hz`, `license_tier`, `commercial_allowed`, `split`, `is_corrupted`).
  - `targets_single_label.parquet` (`label_id`, `label_name`) — Genre (`FMA Small`, `GTZAN`), Instrument Family (`NSynth`).
  - `targets_multilabel_dense.parquet` (`tag_matrix` / CSR or `tag_list` with zero unobserved ambiguity) — `MagnaTagATune`, `FSD50K`.
  - `targets_multilabel_masked.npz` (`Y`, `obs_mask` bool/float) — `OpenMIC-2018` *(if cleared)*.
  - `targets_emotion_static.parquet` (`valence_mean`, `valence_std`, `arousal_mean`, `arousal_std`) + `targets_emotion_dynamic_2hz.parquet` (`track_uid`, `time_sec`, `valence`, `arousal`) — `DEAM`.
  - `embeddings_precomputed.parquet` / TFRecord reader (`128-d VGGish` sequence) — `AudioSet`.

### 2.9 Feature Extraction Pipeline (`src/feature_extraction/pipeline.py` & `extractor.py`)
- **Current State (`[VERIFIED]`):** `CACHE_SCHEMA_VERSION = "musicscope_fe_v2_65f_mel64"` writes 65 Librosa summary stats to `features.parquet` + `[64, 128] float16` Mel tensors to monolithic `mel_spectrograms.npz` (`13.02 MB` for 999 GTZAN tracks).
- **Proposed Evolution:**
  1. **Patch `FORBIDDEN_MODEL_COLUMNS` (`dataset_builder.py:L21-49`) Immediately:** Add `dataset_id`, `title`, `audio_path`, `audio_sha256`, `audio_size_bytes`, `native_sample_rate_hz`, `target_sample_rate_hz`, `task_type`, `taxonomy_name`, `target_labels`, `primary_label`, `license_info`, `is_corrupted`, `corruption_reason`, `cache_schema_version`, `tempo_reliable`, `tempo_stability_score` (and `cross_source_cluster_id`, `artist_uid`, `commercial_allowed`) so metadata columns can NEVER leak into ML `X`!
  2. **Sharded Spectrogram Storage (`musicscope_fe_v3_sharded`):** Partition `mel_spectrograms` into `shards/mel_shard_{i:04d}.npz` (~`500–1,000` tracks/shard) indexed by `features.parquet` (`mel_shard_id`, `mel_shard_idx`). Enables batch streaming without loading multi-GB arrays into Streamlit's `~1 GiB` RAM.
  3. **2 Hz Windowed Extractor (`DEAM` Mode):** Compute aligned `500 ms` frame statistics (matching DEAM `t >= 15.0s` grid) alongside `65f` whole-clip summary features (`tempo` marked unreliable/disabled cleanly on `<= 4s` NSynth/FSD50K clips).
  4. **Explicit Sample Rate Policy:** Track `target_sr_hz`; use `16000 Hz` cleanly for `MagnaTagATune` & `NSynth` (never blindly upsample 16 kHz -> 22,050 Hz and pretend empty upper bins carry musical timbre).

### 2.10 Dataset Split Manager (`src/validation/splits.py`, `src/classification/benchmark.py`)
- **Current State (`[VERIFIED]`):** `splits.py` supports artist-disjoint `GroupShuffleSplit`; `dataset_builder.py` asserts zero `artist_id` intersection (`test_split_leakage.py`). Critical gaps found in Phase 0: `benchmark.py:L345-348` crashes on `multilabel` calls (arg mismatch `max_genres` vs `top_k` + 2-vs-3 tuple unpack); `OpenMIC` lacks a pre-built `validation` split; `GTZAN` lacks `artist_id`.
- **Proposed Evolution:**
  1. **Zero-Leakage Group Key:** Require splitting on `group_key = cross_source_cluster_id or artist_uid or track_uid` — strictly verify **zero artist AND zero cross-dataset track intersection** across `train / validation / test`.
  2. **Explicit Split Quality Badges:** `ARTIST_DISJOINT_VERIFIED` (`FMA`, `DEAM`, `MagnaTagATune` custom split, `OpenMIC` grouped split), `INSTRUMENT_DISJOINT_VERIFIED` (`NSynth`), `NO_ARTIST_METADATA_CAUTION` (`GTZAN`).
  3. **Train-Only Pipeline Fitting:** Strictly fit `SimpleImputer`, `StandardScaler`, `PCA`, `Top-K` tag selection (`multilabel.py:select_train_genre_vocabulary`), and threshold optimizers on `train`/`val` — never `full` dataset.

### 2.11 Provenance Registry (`outputs/exports/*_provenance.json`, `data/manifests/`, `scripts/package_release.py`)
- **Current State (`[VERIFIED]`):** Phase 8 standardized provenance JSON schemas for exports and synthetic data (`synthetic=True`, `trained_model=False`). However, `package_release.py` omits `.gz`, `.zip`, `.parquet`, `.npz`, `.joblib`, and `data/backup/`.
- **Proposed Evolution:** Introduce `outputs/registry/provenance_ledger.json` linking every cached dataset, experiment folder (`models/experiments/<task>/<dataset_id>/`), and Streamlit metric payload to: exact upstream URL, SHA-256 verification log, `LicenseValidator` filter counts, split audit hash, `synthetic_data: bool`, `trained_model: bool`, and required attribution string. Fix `package_release.py` to exclude all binary/cache/backup extensions and `.gz`/`.zip` payloads cleanly.

---

## 3. Task-Specific Architecture (6 Isolated ML/MIR Pipelines — Zero Incompatible Target Merging)

> **Scientific Non-Negotiable:** Never merge GTZAN `10` genres + FMA `8/16` genres + MagnaTagATune `188` descriptors + FSD50K `200` sound events into a single flat classifier or unified softmax! Each task owns an isolated schema, model family, evaluation suite, and UI comparison block.

| # | Isolated Task | Candidate Datasets (Local Phase 3 / Extended) | Target Representation | Preprocessing & Leakage Guard | Candidate Models | Primary & Secondary Metrics |
|---|---|---|---|---|---|---|
| **1** | **Genre Classification** | `FMA Small` (`8` genres, `8,000` tracks); `GTZAN` (`10` genres, `984` deduped tracks, academic-only) | Single-label categorical `class_id` (kept strictly per-dataset; distinct label spaces!) | Artist-disjoint splits (`FMA`); SHA-256 dedup (`GTZAN`, flagged no artist IDs); `22,050 Hz` uniform within dataset | Logistic Regression, Random Forest, XGBoost *(optional)*, Lightweight CNN on Mel shards | **Macro-F1**, Balanced Accuracy, Per-Class F1, Normalized Confusion Matrix |
| **2** | **Multi-Label Music Tagging** | `MagnaTagATune` (`Top-50` tags, `25,863` × 29s clips); `MTG-Jamendo` *(future only when audio unlocked)* | Dense binary matrix `[N, K]` over `train`-selected Top-K taxonomy | **Drop custom `0-b/c/d-f` split (leaks 45 artists!)**; enforce custom artist-disjoint `split`; filter un-tagged (`4,221`) consistently; `16,000 Hz` native SR; fix `benchmark.py:L345-348` | OneVsRest Logistic Regression, OneVsRest Random Forest, MLP / Multi-Label CNN (`BCEWithLogitsLoss`) | **Macro ROC-AUC**, **Macro PR-AUC (mAP)**, Micro-F1, Macro-F1 (thresholds tuned on `val` ONLY) |
| **3a** | **Monophonic Instrument Recognition** | `NSynth` (`valid+test`: `16,774` clips; full cloud: `305,979`; `11` families × `3` sources) | Single-label multi-task (`instrument_family`, `instrument_source`) | Official **instrument-disjoint** splits; `16,000 Hz` native SR; disable tempo features on 4s sustained single notes | Logistic Regression, HistGradientBoosting/RF, 2D-CNN on `16 kHz` Mel shards | **Macro-F1**, Top-1 Accuracy, Family × Source Error Breakdown |
| **3b** | **Polyphonic Instrument Recognition** *(Gated)* | `OpenMIC-2018` (`20,000` × 10s, `20` instruments) *(ONLY if Spotify sponsorship cleared)* | **Masked sparse labels `(Y, obs_mask)`** + optional precomputed `128-d VGGish` + OGG waveforms | Carve artist-disjoint `val` out of `train01.txt`; cross-dedup against FMA tracks; NEVER evaluate/train on unobserved `obs_mask == 0` entries! | Masked BCE Ridge/MLP, Masked MIL / Attention Pooling on 128-d VGGish or 44.1 kHz Mel | **Masked Macro PR-AUC**, **Masked Macro ROC-AUC**, Per-Instrument Masked F1 |
| **4** | **Music Emotion Analysis** *(Descriptive V/A)* | `DEAM` (`1,802` songs; separate Static V/A `[1..9]` & Dynamic 2 Hz `[−1..1]` sequences) | Continuous regression vectors (`Valence`, `Arousal`), NOT clinical mood labels! | Cross-check Jamendo/FMA overlap (`metadata.zip`); enforce `t >= 15.0s` slicing for 2 Hz series; validate temporal splits per song (zero song-frame leakage across splits!) | *Static:* Ridge, SVR, Random Forest Regressor on `65f` / openSMILE features. *Dynamic 2 Hz:* Windowed MLP, BiGRU / 1D-TCN over 500 ms windows | **Pearson $r$**, **$R^2$**, **RMSE** separately for Valence & Arousal (mean across test songs for dynamic 2 Hz) |
| **5** | **Audio Event Recognition** | `AudioSet` (`features.tar.gz` 128-d VGGish `12,228` TFRecords, `527` classes); `FSD50K` (`eval` / cloud `51k` WAVs, `200` classes) | Multi-label AudioSet ontology DAG (per-dataset eval, never merged with music genre) | **AudioSet:** VGGish features ONLY (zero YouTube scraping!). **FSD50K:** Filter `CC Sampling+`, enforce `min_duration=0.2s`, split strictly by Freesound uploader ID | *AudioSet:* Linear/MLP/Attention on TFRecord 1 Hz embeddings. *FSD50K:* Multi-label CRNN / ResNet-Mel + hierarchical smoothing | **lwlrap** (Label-Weighted LRAP), **mAP (Macro PR-AUC)**, d-prime |
| **6** | **Music Recommendation & Similarity + KG** | Explicit **per-dataset** similarity spaces (`GTZAN`, `FMA`, `DEAM`, `MTT`, `MTG` metadata-only) + `Wikidata SPARQL` CC0 ontology | Cosine & Mahalanobis k-NN rankings + PCA/K-Means cluster exploration + Wikidata artist/genre graph | **Strict UI/Output Separation:** Label `"Metadata Similarity"` vs `"Acoustic Feature Similarity"`; fit `StandardScaler`/`PCA`/`Covariance` on `train` ONLY; isolate `240` synthetic listener records cleanly behind disclosure banners! | Nearest Neighbors (Cosine, Regularized Mahalanobis), PCA, K-Means (`silhouette`), SPARQL Entity Linker | **Precision@K (Artist/Genre Alignment)**, Silhouette Score *(unsupervised)*, Shrinkage Condition Number, Leakage Audit Pass |

---

## 4. Compatibility with Existing 15-Page Streamlit App & CI Gates

- **Route Preservation (`tests/unit/test_localization_vi.py`):** Maintain **exact `NAV_PAGES == 15` and `PAGE_TEXT == 15` count** (pages `01` through `14` + `app.py`). Multi-source governance, storage/license matrix, task-isolated benchmark selector (`Genre`, `Tagging`, `Instrument`, `Emotion`, `Audio Events`), and Wikidata/provenance views fit cleanly as **tabbed sub-panels inside existing Vietnamese pages (`01` Overview, `02` Data Exploration, `03` Preprocessing & Split Audit, `06`/`07` Modeling & Evaluation, `13` Music Similarity, `14` Research Reports)** and `dashboard/components/backup_datasets.py`.
- **Cloud Dependency Parity (`tests/unit/test_cloud_deployment_readiness.py`, `test_platform_security_phase8_3.py`):** Any optional heavy dependency (`torch`, `xgboost`, `h5py`, `SPARQLWrapper`, `tensorflow`) MUST either remain strictly offline/training-only behind lazy imports + clean fallback guards OR be added coherently to BOTH `requirements.txt` and `pyproject.toml` only when runtime-needed and compatible with Streamlit Community Cloud `~1 GiB` RAM.
