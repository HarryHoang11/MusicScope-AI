# Phase 2A.7.3 — Feature Cache & Audio Processing Migration Plan

**Scope:** Design specification for Sections `16.4` (Audio & Feature Extraction Migration) and `16.9` (Historical/Cache Isolation)  
**Target Modules:** `src/audio/validator.py`, `src/feature_extraction/extractor.py`, `src/feature_extraction/pipeline.py`, `src/services/analytics_service.py`, `configs/audio_config.yaml`, `configs/feature_config.yaml`, `configs/project_config.yaml`  
**Mode:** Strictly Read-Only Planning Document (Zero cache files regenerated or modified)  

---

## 1. Audit of Current Audio Decoding & Feature Pipeline

### 1.1 Can the Current Feature Extraction Core Be Reused?
**Yes — the numeric feature extractor core (`src/feature_extraction/extractor.py`) is dataset-independent and reusable**, subject to mandatory cache-isolation, config-alignment, and acoustic sample-rate caveats documented below:
- **Extractor definition (`extractor.py:33-141`):** Computes `65` deterministic float descriptors (`FEATURE_NAMES`: 1 tempo, 2 onset strength, 4 RMS/ZCR time-domain, 8 spectral centroid/bandwidth/rolloff/contrast mean/std, 26 MFCC `01..13` mean/std, 24 Chroma `01..12` mean/std) at `SAMPLE_RATE_HZ = 22050`, `N_FFT = 2048`, `HOP_LENGTH = 512`, centered 30s deterministic window (`select_deterministic_window`), mono float32 waveform, no Spotify/EchoNest fields.
- **Validation & Single-Pass Decoding (`pipeline.py:127-167`):** Computes streaming SHA-256 (`_compute_sha256`), reads SoundFile header (`samplerate`, `channels`, `duration`), decodes mono via `librosa.load(sr=target_sr, mono=True)`, checks non-empty / finite samples / minimum duration (`FAIL_MISSING`, `FAIL_EMPTY`, `FAIL_SOUNDFILE_DECODE`, `FAIL_LIBROSA_DECODE`, `FAIL_NAN_INF`, `FAIL_TRUNCATED`), and logs failures explicitly to `failed_tracks.csv`.
- **Log-Mel Tensor Extraction (`pipeline.py:56-87`):** Computes `float16` log-Mel spectrogram (`n_mels=64`, `power=2.0`, pooled/padded to `target_frames=128` -> `(64, 128)` per track in `mel_spectrograms.npz`).

### 1.2 Identified Technical & Config Inconsistencies Requiring Remediation
1. **Schema version drift across 4 repository locations:**
   - `configs/project_config.yaml:47` declares `config_id: "librosa_v1_61f"` (outdated 61-feature doc).
   - `configs/feature_config.yaml:5` & `src/feature_extraction/extractor.py:168` declare `config_id: "librosa_v1_65f"`.
   - `src/feature_extraction/pipeline.py:28` stamps `CACHE_SCHEMA_VERSION = "musicscope_fe_v2_65f_mel64"`.
   -> **Action:** Retire `librosa_v1_61f` documentation drift in favor of canonical `feature_schema_id = "librosa_v1_65f"` and cache schema `"musicscope_fe_v3_65f_mel64"`.
2. **Minimum duration threshold discrepancy:**
   - `configs/audio_config.yaml:6` specifies `min_duration_seconds: 10.0` for dataset tracks (`upload_min_duration_seconds: 1.0`), whereas `pipeline.py:258` and `extractor.py:19` default `min_duration_s = 1.0`.
   - **Action:** Enforce dataset-configured `min_duration_s = 10.0` for `30s` benchmark datasets (`FMA Small`, `GTZAN`, `MTG`, `MagnaTagATune`) so heavily truncated files (1–9 seconds) are audited/excluded consistently rather than silently padded.
3. **Broken cache invalidation & silent metadata coupling in `pipeline.py:282-320`:**
   - **Current logic (`L309-314`):** Reuses `cached_rec` solely if `track_id in existing_by_tid`, `audio_size_bytes == audio_path.stat().st_size`, `cache_schema_version == CACHE_SCHEMA_VERSION`, and `track_id in existing_mel`.
   - **Why this is unsafe for migration:**
     1. Changing `target_sr` (`16000` vs `22050`), `window_seconds`, `min_duration_s`, `n_mels`, `target_mel_frames`, or `librosa` version does **NOT invalidate** existing cache hits!
     2. `audio_sha256` is not verified on cache hit; same-size file replacement goes unnoticed.
     3. Storing mutable `split`, `target_labels`, `primary_label`, and `license_info` inside `features.parquet` means updating splits/dedup/licenses does NOT refresh cached rows — stale labels/splits leak forward across runs!
     4. Partial debug runs (`max_tracks=N`) overwrite `mel_spectrograms.npz` (`L354-355`) using only `mel_tensors` from those `N` rows, silently wiping cached Mel tensors for tracks `N+1..M`.
     5. If `force_recompute=False` and all pending tracks fail, a stale prior `features.parquet` can survive untouched while `extraction_status.json` still fails/updates inconsistently.
4. **Silent Mel-matrix drop in `src/classification/benchmark.py:97-99,262`:**
   - If even one deduplicated track in `work["track_id"]` is absent from `mel_spectrograms.npz`, `_extract_mel_summary_matrix()` returns `(None, [])`, silently skipping `MelSpectrogramMLP` without emitting a diagnostic warning.
5. **Legacy MTG feature cache coupling (`src/services/analytics_service.py:135-137`):**
   - `get_feature_dataset_for_page()` checks `data/processed/music_features.parquet` exclusively and returns `"MTG_JAMENDO_VERIFIED_PILOT"`. Neither `features.parquet` under `data/processed/cache/<dataset_id>/` nor replacement provenance is resolved.
6. **Redundant double audio load in `extractor.py:151-162`:**
   - `extract_features_from_file()` decodes audio inside `validate_audio_file()` AND immediately calls `librosa.load()` a second time (slower for 5,000+ FMA MP3s if called directly; batch pipeline already avoids this via `_validate_and_load_waveform()`).

---

## 2. Dataset Audio Format, Sample-Rate & Normalization Compatibility Matrix

| Dataset | Format | Native Sample Rate | Channels | Nyquist Limit | Compatibility with `target_sr=22050` Mono | Normalization Rule |
|---|---|---|---|---:|---|---|
| **GTZAN** (cached locally) | `.wav` PCM | `22,050` Hz (`999/999` verified) | Mono | `11,025` Hz | **Exact native 1:1 match** (`0` resampling distortion). | Acoustic features kept unscaled inside cache; fitted `StandardScaler` computed STRICTLY on train split inside ML/PCA pipelines. |
| **FMA Small** | `.mp3` | Mostly `44,100` Hz (variable upstream encodings possible) | Stereo / Mono | `22,050` Hz | Downsampled cleanly (`44.1 -> 22.05 kHz`) anti-aliased; zero Nyquist upsample artifacts. MP3 backend (`libsndfile`/`audioread`/ffmpeg) requires validation of corrupt upstream headers (`~6` known in FMA small). | Same: unscaled raw Librosa features cached; scaler fit train-only. Native sample rate logged per track in `native_sample_rate_hz`. |
| **MagnaTagATune** (on hold) | `.mp3` | **`16,000` Hz** | Mono | **`8,000` Hz** | **Caution:** Upsampling `16 kHz -> 22.05 kHz` leaves bins `8–11.025 kHz` empty, shifting `spectral_rolloff`, `spectral_centroid`, and upper `mfcc`/`contrast` scales! Inspect adapter sets `target_sr=16000` in validation while default `pipeline.py` uses `22050`. Must lock one dataset-specific `target_sr` in config and NEVER compare spectral distributions cross-dataset. | If activated later, lock native `target_sr=16000` or record upsampling caveat explicitly in cache fingerprint. |
| **MTG-Jamendo** (historical/blocked) | `.mp3` | `44,100` Hz (`320` kbps / `low`) | Stereo | `22,050` Hz | Downsampled cleanly (`44.1 -> 22.05 kHz`) if audio ever unblocked. | Never mix historical or synthetic MTG tables with GTZAN/FMA feature caches. |

**Feature normalization separation:** Cached Parquet MUST always store **raw extracted acoustic values** (unstandardized physical units: BPM, RMS amplitude, Hz, dB, MFCCs, Chroma). Feature standardization (`StandardScaler` / `MinMaxScaler`) and median imputation (`SimpleImputer`) belong exclusively inside train-fitted scikit-learn `Pipeline`s (`benchmark.py`, `kmeans_pipeline.py`, `pca_pipeline.py`) or `prepare_scaled_similarity_pool(reference_split="train")`.

---

## 3. Hardened Feature Cache Architecture (`cache_schema_version = musicscope_fe_v3_65f_mel64`)

### 3.1 Strict Cache Directory & Isolation Contract
- Path: `data/processed/cache/<dataset_id>/`
  - `features.parquet` — Pure immutable acoustic features + technical track/hash columns (`track_id`, `dataset_id`, `audio_path`, `audio_sha256`, `audio_size_bytes`, `native_sample_rate_hz`, `target_sample_rate_hz`, `duration_seconds`, `tempo_reliable`, `tempo_stability_score`, `cache_schema_version`, `extractor_fingerprint`, `librosa_version`, + `65` `FEATURE_NAMES`).
  - `mel_spectrograms.npz` — Compressed dict keyed by `track_id` (`float16`, `(64, 128)`), built atomically via temp file rename so partial failures never corrupt existing NPZ archives.
  - `failed_tracks.csv` — Explicit decode/truncation/extraction failures (`track_id`, `dataset_id`, `audio_path`, `audio_sha256`, `status`, `error`).
  - `extraction_status.json` — Complete cache provenance manifest.

### 3.2 Separating Acoustic Cache from Mutable Split/Label Metadata
- **Critical architectural improvement:** Remove mutable `split`, `target_labels`, `primary_label`, and `license_info` dependence from cache reuse decisions!
- When `TrainingDatasetBuilder` loads a feature cache:
  1. Look up acoustic feature row by `(track_id, audio_sha256, extractor_fingerprint)`.
  2. Assert `extraction_status.json["source_manifest_sha256"]` or re-join live `split`, `target_labels`, `primary_label`, `license_status`, and `eligibility_decision` from the audited split/catalog frame (`TrainingDatasetBuilder`) on `(track_id, audio_sha256)`.
  3. Thus updating a license decision (`FMAAdapter`) or fixing GTZAN cross-split SHA deduplication immediately propagates WITHOUT recomputing 5,000+ spectrograms OR risking stale labels inside `features.parquet`!

### 3.3 Exact Cache Key & Invalidation Policy
Define deterministic **`extractor_fingerprint`** = SHA-256[:16] of JSON:
```json
{
  "cache_schema_version": "musicscope_fe_v3_65f_mel64",
  "feature_config_id": "librosa_v1_65f",
  "target_sr": 22050,
  "min_duration_s": 10.0,
  "window_seconds": 30.0,
  "n_fft": 2048,
  "hop_length": 512,
  "n_mfcc": 13,
  "n_chroma": 12,
  "extract_mel": true,
  "n_mels": 64,
  "target_mel_frames": 128,
  "librosa_version": "<exact runtime version>"
}
```
- **Cache Hit Requires ALL of:**
  1. `existing_status["extractor_fingerprint"] == current_fingerprint` (otherwise full cache invalidation -> clean recompute).
  2. `audio_path.is_file()` and `audio_path.stat().st_size == cached["audio_size_bytes"]` AND (`verify_hash=False` or `compute_sha256(audio_path) == cached["audio_sha256"]`).
  3. `(not extract_mel) or (track_id in existing_mel and existing_mel[track_id].shape == (n_mels, target_mel_frames))`.
- **Full vs Subset Extraction Guard:** If `max_tracks` is set, mark status JSON `"partial_subset": true` and write into an isolated subset directory or refuse overwriting the full dataset cache so downstream benchmarks never mix partial caches with full-dataset reports.
- **No Cross-Dataset Cache Reuse:** `features.parquet` & `extraction_status.json` enforce `row["dataset_id"] == dataset_id`; mismatched IDs raise `ValueError` immediately. Never map `MTG-Jamendo` paths to `FMA` or `GTZAN` caches.

---

## 4. Migration Impact on `data/processed/cache/gtzan/` & `analytics_service.py`

1. **Current GTZAN cache (`features.parquet` SHA-256 `5b0e6536...`):** Generated on `2026-12-05T09:54:48Z` under `musicscope_fe_v2_65f_mel64`. Its 65 acoustic values remain mathematically valid (`0 NaNs`, `999` decoded tracks @ `22,050` Hz, `jazz.00054.wav` logged in `failed_tracks.csv`), **HOWEVER** its embedded `split` column contains pre-dedup cross-split duplicate assignments (`7` SHA pairs). Under `v3` separation, either re-stamp/join post-dedup clean splits dynamically via `TrainingDatasetBuilder` or rebuild cleanly when Phase 2B implementation runs.
2. **Retiring legacy `music_features.parquet` path (`analytics_service.py:135-140`):** Replace single hardcoded check for `data/processed/music_features.parquet` (`MTG_JAMENDO_VERIFIED_PILOT`) with explicit `get_feature_dataset_for_dataset(dataset_id, allow_synthetic_preview=False)` that resolves only verified, license-compliant real dataset caches (or explicitly labeled `synthetic`), while keeping MTG's historical `BLOCKED_NO_REAL_AUDIO` banner intact wherever MTG is selected.
