# Phase 2A.7.4 — Feature Extraction & Immutable Cache Specification

**Phase Status:** DESIGN-ONLY SPECIFICATION  
**Existing Modules Audited:** `src/feature_extraction/{extractor,pipeline}.py`, `src/audio/validator.py`, `configs/{audio,feature,project}_config.yaml`  

---

## 1. Verified Conflicts & Deficiencies in Current Implementation

1. **Conflicting Schema Versions Across Files:**
   - `configs/project_config.yaml:47`: `config_id: "librosa_v1_61f"` (stale 61-feature label)
   - `configs/feature_config.yaml:5` & `src/feature_extraction/extractor.py:168`: `"librosa_v1_65f"`
   - `src/feature_extraction/pipeline.py:28`: `CACHE_SCHEMA_VERSION = "musicscope_fe_v2_65f_mel64"`
2. **Minimum Audio Duration Mismatch:**
   - `configs/audio_config.yaml:6` declares `min_duration_seconds: 10.0` (`upload_min_duration_seconds: 1.0`), whereas `src/feature_extraction/pipeline.py:258` and `src/feature_extraction/extractor.py:19` hardcode default `min_duration_s = 1.0` (accepting severely truncated 1–9s clips in benchmark dataset extraction!).
3. **Broken Cache Key / Invalidation (`src/feature_extraction/pipeline.py:309-319`):**
   - Current hit logic matches ONLY `(track_id, audio_size_bytes, cache_schema_version)` plus key existence inside `mel_spectrograms.npz`. Changing `target_sr`, window length, FFT/hop size, `n_mels`, or `librosa` version does NOT invalidate stale entries!
   - Current `features.parquet` embeds mutable `split`, `target_labels`, `primary_label`, and `license_info`, causing stale labels/splits to persist across policy updates.
   - Partial `max_tracks` runs overwrite `mel_spectrograms.npz` (`L354-355`), discarding previously extracted tensors.

---

## 2. Clean Separation: Immutable Acoustic Cache vs Mutable Task Metadata

```text
data/processed/cache/<dataset_id>/
├── acoustic/
│   ├── features_<extractor_fingerprint>.parquet     # Immutable 65 acoustic descriptors keyed by audio_sha256
│   ├── mel_<extractor_fingerprint>.npz              # Optional (64, 128) float16 log-Mel keyed by audio_sha256
│   ├── cache_manifest_<extractor_fingerprint>.json  # Full config snapshot + file SHA-256 digests
│   └── failed_tracks_<extractor_fingerprint>.csv    # Exact decode / extraction errors (never deleted silently)
└── task_views/                                      # Written/derived ONLY via TrainingDatasetBuilder (separate)
    └── <task_type>_<manifest_sha256_short>.parquet  # Links (track_id, audio_sha256, split, labels, eligibility)
```

### Why Cache Keying Shifts from `track_id` to `(audio_sha256, extractor_fingerprint)`
1. **Immutability:** Pure waveform descriptors (`65` `FEATURE_NAMES` + `tempo_reliable`, `tempo_stability_score`, `native_sample_rate_hz`, `decoded_duration_s`) depend ONLY on audio bytes (`audio_sha256`) and extraction parameters (`extractor_fingerprint`), **NEVER** on dataset splits, labels, or licenses!
2. **Label/Split Decoupling:** Re-splitting GTZAN after dedup or filtering FMA ND licenses NEVER corrupts acoustic caches AND NEVER leaks old labels/splits out of stale `features.parquet`!
3. **Cross-Dataset Isolation:** Despite `audio_sha256` keying within `data/processed/cache/<dataset_id>/`, datasets remain isolated per directory (`cache/<dataset_id>/`), and MTG's missing legacy path `data/processed/music_features.parquet` is permanently retired from active resolution.

---

## 3. Deterministic `extractor_fingerprint` Specification

Compute lowercase SHA-256 (`[:16]` suffix in filename; full 64-hex stored inside manifest) over sorted canonical JSON of EVERY feature-affecting parameter:

```json
{
  "feature_schema_version": "librosa_v1_65f",
  "cache_schema_version": "musicscope_fe_v3_65f_mel64",
  "extractor_impl_version": "extractor_v1.1",
  "sample_rate_hz": 22050,
  "mono": true,
  "resampling_method": "soxr_hq",
  "window_policy": "center_30s_or_full_if_shorter",
  "window_seconds": 30.0,
  "min_duration_seconds": 10.0,
  "n_fft": 2048,
  "hop_length": 512,
  "n_mfcc": 13,
  "n_chroma": 12,
  "n_spectral_contrast_bands": 6,
  "extract_mel": true,
  "n_mels": 64,
  "target_mel_frames": 128,
  "mel_scale": "log_power_to_db_ref_max",
  "mel_dtype": "float16",
  "normalization_mode": "unscaled_raw_cache",
  "librosa_version": "<exact importlib version>",
  "soundfile_version": "<exact importlib version>",
  "soxr_version": "<exact importlib version>",
  "numpy_version": "<exact importlib version>"
}
```
- **Invariant:** Modifying ANY parameter (or upgrading `librosa`/`soxr`/`numpy` cleanly when breaking numerical shifts occur) automatically changes `extractor_fingerprint`, preventing silent mixing of incompatible vectors in one Parquet/NPZ!
- **Schema Cleanup:** Unify `project_config.yaml` (`librosa_v1_61f` -> `librosa_v1_65f`) and enforce `min_duration_seconds = 10.0` from `audio_config.yaml` for dataset batch jobs (`1.0s` reserved strictly for transient UI upload analyzer `Page 10`).

---

## 4. Cache Lifecycle: Keys, Invalidation, Partial Runs, Atomic Writes & Corruption Handling

1. **Cache Key & Lookup:** Primary lookup key is `(audio_sha256, extractor_fingerprint)`. A row in Parquet counts as a **Cache Hit** ONLY when:
   - Manifest `cache_manifest_<fp>.json` validates matching `extractor_fingerprint`, `features_parquet_sha256`, and `mel_npz_sha256` (if enabled).
   - Audio file size & SHA-256 match `audio_sha256` cleanly.
   - `(not extract_mel) or (audio_sha256 in npz and npz[audio_sha256].shape == (n_mels, target_mel_frames) and np.isfinite(npz[audio_sha256]).all())`.
2. **Cache Invalidation Rules:**
   - Any mismatch in `extractor_fingerprint` triggers a clean miss (writes new versioned cache file or requires explicit recompute flag without silently blending v2 + v3 rows).
   - Parquet/NPZ checksum mismatch against manifest marks cache `CACHE_CORRUPT`, refusing partial reuse.
3. **Partial Extraction (`max_tracks` / Subset Safeguard):**
   - If `max_tracks` < candidate count, write strictly to `data/processed/cache/<dataset_id>/partials/<fp>_subset_<N>/` and mark manifest `"is_partial_subset": true` — **FORBIDDEN** from overwriting the full dataset cache or `mel_spectrograms.npz`!
4. **Atomic Write Strategy:**
   - Write to temporary sibling paths (`*.parquet.tmp.<pid>`, `*.npz.tmp.<pid>`, `*.json.tmp.<pid>`), `fsync` / verify readable with PyArrow + NumPy + finite counts, then `os.replace()` atomically (`cache_manifest` written LAST so manifest existence proves complete consistent pair commit!).
5. **Corruption Detection & Feature Alignment:**
   - Reject NaN/Inf scalars (`FEATURE_NAMES`) or non-finite log-Mel bins during extraction into `failed_tracks_<fp>.csv` cleanly.
   - Downstream `TrainingDatasetBuilder` verifies strict 1:1 row/key parity across `split_df["audio_sha256"]`, `features["audio_sha256"]`, and `mel_npz.files` before feeding trainers (`AlignmentError` on partial/missing tensor mismatch instead of silent model dropping!).

---

## 5. Sample-Rate & Signal-Bandwidth Policy (FMA vs GTZAN vs MagnaTagATune)

| Dataset | Native SR | Bandwidth / Nyquist | Interaction with `target_sr=22050` Hz | Specification Rule |
|---|---:|---:|---|---|
| **FMA Small** | `44,100` Hz | `22,050` Hz | Anti-aliased downsampling `2:1` -> retains full `[0, 11,025] Hz` spectral band. | Standard `22,050` Hz valid cleanly. Log `native_sample_rate_hz` per row. |
| **GTZAN** | `22,050` Hz | `11,025` Hz | **Zero resampling** (`native == target == 22,050 Hz`). | Matches directly; still incompatible with FMA features semantically due to WAV vs MP3 compression history and label taxonomy. |
| **MagnaTagATune** (`HOLD`) | **`16,000` Hz** | **`8,000` Hz** | **WARNING:** Upsampling `16 kHz -> 22.05 kHz` leaves frequencies `8,000–11,025 Hz` near-zero, biasing `spectral_rolloff`, `spectral_centroid`, `spectral_contrast`, and high-order MFCCs! | Do **NOT** pretend `16 kHz` upsampled features are physically comparable to `44.1 kHz`/`22.05 kHz` tracks. If Magna activates later, enforce native `target_sr = 16000` (distinct `extractor_fingerprint`) and prohibit cross-dataset comparisons. |
