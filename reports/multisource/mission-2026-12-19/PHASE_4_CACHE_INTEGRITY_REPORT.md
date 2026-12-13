# Phase 4 — Cache Integrity, Atomicity & Invalidation Report

**Date:** `2026-12-13`

---

## 1. Artifact Checksums & Atomic Persistence

| Artifact (`data/processed/cache_v2/gtzan/acoustic/`) | Verification | SHA-256 Digest |
|---|---|---|
| `features.parquet` | Atomic `.tmp` -> `os.replace`, `984` rows | `86cd67179bc38a1642167cf40f5e0e695bd9187af76a520e6f4cea3b79fb8080` |
| `mel_spectrograms.npz` | Atomic `.tmp` -> `os.replace`, `984` `(64, 128)` `float16` arrays | `202fca5e99a136aa28d01b2bf20e7a4fdccc6dd2c3c353babe16ae5cffeb6442` |
| `failed_tracks.csv` | `0` failed tracks | Atomic CSV |
| `extraction_status.json` | Schema v3 + `extractor_fingerprint` | Atomic JSON |

## 2. Unit & Stale-Invalidation Tests Executed

- Command: `.venv\Scripts\python.exe -m pytest tests/unit/test_feature_cache_and_mel.py tests/unit/test_feature_cache_v2_phase4.py -ra`
- Exit Code: **`0`** (`2 passed in 14.86s`, `compileall` exit `0`)
- Verified:
  - `(audio_sha256, extractor_fingerprint)` achieves `100%` hit rate on identical parameters/audio bytes.
  - Modifying extractor parameters (e.g. `target_mel_frames=64`) alters `extractor_fingerprint` and invalidates stale entries (`0` stale reuse).
  - Pre-mission legacy cache under `data/processed/cache/gtzan/` preserved untouched.
