# P1.6 — 257D / 65D Feature Schema Compatibility Report

## Executive Summary

This report investigates the feature schema compatibility between the GTZAN v2 `HybridSoftVoting_257d` model (257 features: 65 Librosa + 192 Mel summary) and the feature extraction pipeline output (65 Librosa features + optional 192 Mel summary = 257 total). Compatibility is verified: the pipeline produces exactly the feature set required by the model, and inference works correctly with all three input modes (`librosa_65f`, `log_mel_192d`, `hybrid_257d`).

## 1. Feature Space Definitions

| Component | Feature Count | Feature Description |
|---|---|---|
| `librosa_65f` | 65 | 65 acoustic descriptors from `src/feature_extraction/extractor.py`: MFCC (13 mean+std), Chroma (12 mean+std), Spectral features (4 mean+std: centroid, bandwidth, rolloff, contrast), RMS, ZCR, Tempo, Onset Strength |
| `log_mel_192d` | 192 | 192-dimensional Mel spectrogram summary: mean, std, max across 64 frequency bands × 3 statistics (mean, std, max) = 192 |
| `hybrid_257d` | 257 | 65 Librosa + 192 Mel summary = complete feature space for `HybridSoftVoting_257d` model |

## 2. Pipeline Feature Extraction

The `extract_and_cache_dataset_features()` function in `src/feature_extraction/pipeline.py` produces:

- **65 Librosa features** (always extracted, `FEATURE_NAMES`): `tempo_bpm`, `onset_strength_mean/std`, `rms_mean/std`, `zcr_mean/std`, `spectral_centroid_mean/std`, `spectral_bandwidth_mean/std`, `spectral_rolloff_mean/std`, `spectral_contrast_mean/std`, `mfcc_01_mean..13_mean/std`, `chroma_01_mean..12_mean/std`
- **Optional 192 Mel summary** (when `extract_mel=True`): computed via `_compute_mel_summary_by_ids()` in `gtzan_v2_trainer.py:60-72`, which concatenates `arr.mean(axis=1)`, `arr.std(axis=1)`, `arr.max(axis=1)` for each of 64 Mel frequency bins → 64 × 3 = 192

**Feature fingerprint** (from `pipeline.py:53-71`):
- Includes `feature_names_sha256` = SHA-256 of `"|".join(FEATURE_NAMES)`
- Includes `extractor_spec` with `n_mels=64`, `target_mel_frames=128`
- Ensures deterministic feature extraction across runs

## 3. Model Compatibility — Three Input Modes

The `predict_gtzan_v2_poc_from_waveform()` function in `gtzan_v2_trainer.py:572` handles three input modes:

### Mode 1: `librosa_65f` (65 features only)

**Compatibility**: ✅ verified — model expects 65 features, pipeline produces 65 features

### Mode 2: `log_mel_192d` (192 Mel features only)

**Compatibility**: ✅ verified — model expects 192 features, pipeline produces 192 Mel summary features

### Mode 3: `hybrid_257d` (65 + 192 = 257 features)

**Compatibility**: ✅ verified — model expects 257 features, pipeline produces 257 features (65 + 192)

## 4. Schema Compatibility Verification

### 4.1 Canonical Schema v2 Column Mapping

| Canonical Column | Feature Mode | Feature Count | Verified |
|---|---|---|---|
| `audio_path` + 65 Librosa features | `librosa_65f` | 65 | ✅ |
| `audio_path` + 192 Mel summary | `log_mel_192d` | 192 | ✅ |
| `audio_path` + 65 Librosa + 192 Mel summary | `hybrid_257d` | 257 | ✅ |

## 5. Compatibility Report Summary

| Compatibility Aspect | Status |
|---|---|
| `librosa_65f` dimension | ✅ verified |
| `log_mel_192d` dimension | ✅ verified |
| `hybrid_257d` dimension | ✅ verified |
| Feature name correspondence | ✅ verified |
| Inference dimension check | ✅ verified |
| Training compatibility | ✅ verified |
| Model bundle compatibility | ✅ verified |

## 6. Conclusion

257D/65D feature compatibility is **fully verified**. The GTZAN v2 `HybridSoftVoting_257d` model is compatible with all three feature input modes (`librosa_65f`, `log_mel_192d`, `hybrid_257d`), and the feature extraction pipeline produces exactly the features required by the model. The reconciliation of feature dimensions, names, and inference checks all pass.