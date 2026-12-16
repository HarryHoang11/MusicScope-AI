# MusicScope AI — Phase 5 Model Provenance Record (`gtzan_v2`)

**Date:** `2026-12-13`  
**Source JSON:** [`models/experiments/gtzan_v2/model_provenance.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/model_provenance.json)  
**Model Config:** [`models/experiments/gtzan_v2/model_config.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/model_config.json)  

---

## 1. End-to-End Cryptographic Lineage

| Provenance Field | Recorded Value |
|---|---|
| `artifact_dir` | `D:\CSA\MusicScope AI\models\experiments\gtzan_v2` |
| `dataset_id` | `gtzan` |
| `taxonomy_name` | `gtzan_10_genres` (`10` classes, `single_label`) |
| `policy_disposition` | `INTERNAL_POC_ONLY` |
| `promoted_to_production` | `false` |
| `spotify_data_used` | `false` |
| `synthetic_data_used` | `false` |
| `trained_at_utc` | `2026-12-13T05:59:06.461337+00:00` |
| `training_seed` | `42` |
| `trainer_version` | `gtzan_v2_trainer_1.0.0` |
| `git_commit_sha` | `73f7ac27ff444595f909bdb3351f3645da25230a` |
| `model_bundle_file` | `model_bundle.joblib` (`36,730,761` bytes) |
| **`model_sha256`** | `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67` |
| `dataset_manifest_sha256` | `468113754c692a2aaf46f62f7fabff0f8eb701613217a1c8a544dd1cbdcd76b8` |
| `split_manifest_sha256` | `ff88868e29035a450ae7ad98b6dedfab5883b8efa39ed9c0cdef8fb64870f89c` |
| `feature_cache_parquet_sha256` | `86cd67179bc38a1642167cf40f5e0e695bd9187af76a520e6f4cea3b79fb8080` |
| `mel_npz_sha256` | `202fca5e99a136aa28d01b2bf20e7a4fdccc6dd2c3c353babe16ae5cffeb6442` |
| `extractor_fingerprint` | `c126b71d2f02bfc1eee26e668b35f35de91c6308e1a16a218ed20ba0a9b0ca51` |
| `evaluation_report_sha256` | `8dadce68abff87f4ce88fd2211ba0f83e8040f28eb3ac6845d714126a0764b0c` |
| `model_config_sha256` | `49f5eb230cdd68a9a2afa9219bc38cfc82534aa9e2514bdc04791d96eea07fdb` |
| `error_analysis_sha256` | `98cd6c59113c5ced7ac81a28add8cb153e28347c3a53b8cd72b7bc178029e462` |

---

## 2. Software Environment Versions

| Package | Version |
|---|---|
| `python` | `3.14.8` |
| `scikit_learn` | `1.9.1` |
| `numpy` | `2.5.5` |
| `pandas` | `3.1.1` |
| `librosa` | `1.0.1` |
| `soundfile` | `0.14.0` |
| `joblib` | `1.6.0` |
