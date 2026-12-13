# Phase 4 — Audio, Feature & Mel Alignment Report (`gtzan`)

**Date:** `2026-12-13`

---

## 1. Alignment & Numerical Verification

1. **Canonical Migration -> Acoustic Feature Alignment:** Pre-extraction verified raw WAV byte SHA-256 (`0` mismatches) across all `984` eligible tracks from `data/processed/migration/gtzan/eligible_tracks.parquet`.
2. **Tabular-to-Mel Tensor Alignment:** Both `features.parquet` rows (`984`) and `mel_spectrograms.npz` keys (`984`) align 1-to-1 on `track_id` (`gtzan::<stem>`), with exact shape `(64, 128)` `float16` tensors verified strictly finite (`0` NaNs / `0` Infs).
3. **Tabular Shape & Finiteness:** `65` Librosa `FEATURE_NAMES` + `12` acoustic identity/provenance columns (`77` total columns), `0` non-finite entries.
