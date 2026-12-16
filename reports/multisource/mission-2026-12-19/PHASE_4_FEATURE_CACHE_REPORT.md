# Phase 4 — Decoupled Acoustic Feature Cache Report (`gtzan`)

**Date:** `2026-12-13`  
**Cache Directory:** `data/processed/cache_v2/gtzan/acoustic/`  
**Module:** [`src/feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py) (`musicscope_fe_v3_65f_mel64`)

---

## 1. Acoustic Cache Identity & Configuration

- **`extractor_fingerprint` (SHA-256):** `c126b71d2f02bfc1eee26e668b35f35de91c6308e1a16a218ed20ba0a9b0ca51`
- **Captured Spec Parameters (`extractor_spec`):**
  - `extractor_name`: `musicscope_librosa_mel` (`2.1.0`)
  - `cache_schema_version`: `musicscope_fe_v3_65f_mel64`
  - `target_sample_rate_hz`: `22050`, `min_duration_s`: `1.0`, `window_seconds`: `30.0`
  - `n_mels`: `64`, `target_mel_frames`: `128`, `feature_names_sha256`: `93745128a17116310ed5aa95d6cafb80965797b38dab3c6feef1f226f19ceaee`
  - Libraries pinned: `librosa==1.0.1`, `numpy==2.5.5`, `soundfile==0.14.0`
- **Execution Counts:** `input_candidates = 984`, `extracted_count = 984`, `failed_count = 0`, `unique_sha256_count = 984`, `tempo_reliable_count = 984`.
- **Decoupling Verified (`decoupled_acoustic_only = True`):** `features.parquet` omits all target label (`primary_label`, `target_labels`) and split (`split`) columns cleanly.
