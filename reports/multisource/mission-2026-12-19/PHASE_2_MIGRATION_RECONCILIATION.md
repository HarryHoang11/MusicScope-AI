# Phase 2 — Migration Reconciliation Report

**Execution Date:** `2026-12-13`  
**GTZAN Migration Output:** `data/processed/migration/gtzan/`  
**FMA Audit Output:** `data/processed/migration/fma_small/`

---

## 1. Exact GTZAN Record Reconciliation

| Stage | Count | Criterion / Code | Disposition |
|---|---:|---|---|
| Pre-enumeration sidecars ignored | `1,012` | `._*`, `.DS_Store` | Logged in `excluded_sidecars_log.json` |
| **Discovered audio candidates** | **`1,000`** | `.wav` files in `genres/<genre>/` | `100` per class × `10` classes |
| **Parsed into Schema v2 (`31` cols)** | **`1,000`** | `canonical_tracks.parquet` | Validated cleanly (`catalog_audit` `valid=True`, `0` errors) |
| Decoded `PASS` / Corrupt | `999` / `1` | `validate_audio_file()` | `genres/jazz/jazz.00054.wav` -> `FAIL_SOUNDFILE_DECODE` |
| **Eligible unique clean tracks** | **`984`** | `eligible_tracks.parquet` | Validated cleanly (`training`, `allow_internal_poc=True`, `984` unique SHA-256) |
| **Rejected (Redundant Duplicates)** | **`13`** | `EXACT_SHA_DUPLICATE` | `rejected_records.parquet` (sibling -> canonical ID mapped) |
| **Quarantined (Corrupt / Conflicting)** | **`3`** | `1` `CORRUPT_AUDIO` + `2` `CONFLICTING_LABEL_SHA` (`metal.00058`, `rock.00016`) | `quarantined_records.parquet` |
| **Reconciliation Check** | **`984 + 13 + 3 == 1,000`** | `reconciles_exact = True` | **ZERO silent drops** |

### GTZAN Eligible Class Distribution (`984` Tracks)
`blues: 100`, `classical: 100`, `country: 100`, `disco: 99`, `hiphop: 98`, `jazz: 99`, `metal: 92`, `pop: 98`, `reggae: 99`, `rock: 99`.

### Cryptographic Provenance Anchors (`GTZAN`)
- **`dataset_version` (`verified_local_tar_gz`):** `b28cc067ff6199bd826f5d1a6931458586d64acae7f44b2e882b7a97af057531`
- **`metadata_sha256` (inventory digest):** `4e49bf65b66263fc798e3d0114e9cb4933a8eed3edf26cf42ed3b65ffcb04d21`
- **`migration_manifest.json` SHA-256:** `468113754c692a2aaf46f62f7fabff0f8eb701613217a1c8a544dd1cbdcd76b8`

---

## 2. FMA Small Metadata-Only Audit Summary (`data/processed/migration/fma_small/`)

- **Discovered & Parsed:** `8,000` (`canonical_tracks.parquet`, `245,166` bytes, SHA-256 `03797c435ed33844a2fb614c2f1ad9d5c6eaa39d1465ba7ff28cff914187aad6`, `metadata_sha256` `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b`).
- **Verified CC/PD Metadata Candidates:** `5,188` (`3,814` `ELIGIBLE_NC_SA`, `1,374` `ELIGIBLE_PERMISSIVE`).
- **License-Excluded:** `2,812` (`2,790` `EXCLUDED_ND`, `22` `EXCLUDED_UNKNOWN_OR_OTHER`).
- **Eligible Audio-Backed Training Rows:** **`0`** (`0` local MP3s; `audio_status="MISSING"`).
