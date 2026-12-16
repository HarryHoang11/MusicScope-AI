# MusicScope AI — Phase 9 Baseline & Artifact Verification Report

**Date:** `2026-12-13`  
**Audit Scope:** Independent read-only baseline & cryptographic provenance verification prior to live app QA  
**Status:** **`VERIFIED`**  

---

## 1. Git & Workspace Baseline Verified Live

| Item | Verified Value |
|---|---|
| Repository Root | `D:/CSA/MusicScope AI` |
| Active Branch | `phase-8-accuracy-reliability` |
| `HEAD` Commit | `73f7ac27ff444595f909bdb3351f3645da25230a` |
| Staged Index Changes | None (`0` files) |
| `git diff --check` | Exit `0` (`0` whitespace/conflict markers) |
| Secondary Worktrees | Untouched (`4e1c667` detached baseline, `eca86bd` `integration/pandas-3-compat`, `e57970c` `fix/pandas-3-compat`) |
| `models/trained/` Directory | Empty (`0` files; MTG-Jamendo production weights absent as documented) |

---

## 2. Protected Baseline Archives Re-Verified Unmodified

| Protected File | Byte Size | Observed SHA-256 | Match Expected |
|---|---:|---|---|
| [`dist/MusicScope_AI_Complete.zip`](file:///d:/CSA/MusicScope%20AI/dist/MusicScope_AI_Complete.zip) | `1,500,082` | `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` | **MATCH** |
| [`dist/MusicScope_AI_SHA256.txt`](file:///d:/CSA/MusicScope%20AI/dist/MusicScope_AI_SHA256.txt) | `94` | `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243` | **MATCH** |

---

## 3. Discovered `gtzan_v2` Model & Pipeline Artifact Lineage

Discovered independently via recursive provenance scan (`models/**/model_provenance.json`): [`models/experiments/gtzan_v2/model_provenance.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/model_provenance.json).

| Artifact / Field | Observed Path / Size | SHA-256 / Value Verified | Lineage Match |
|---|---|---|---|
| **Trained Bundle** | [`models/experiments/gtzan_v2/model_bundle.joblib`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/model_bundle.joblib) (`36,730,761` B) | `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67` | **EXACT MATCH** |
| **Evaluation Report** | [`models/experiments/gtzan_v2/evaluation_report.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/evaluation_report.json) (`84,245` B) | `8dadce68abff87f4ce88fd2211ba0f83e8040f28eb3ac6845d714126a0764b0c` | **EXACT MATCH** |
| **Model Config** | [`models/experiments/gtzan_v2/model_config.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/model_config.json) (`2,725` B) | `49f5eb230cdd68a9a2afa9219bc38cfc82534aa9e2514bdc04791d96eea07fdb` | **EXACT MATCH** |
| **Error Analysis** | [`models/experiments/gtzan_v2/error_analysis.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/error_analysis.json) (`9,266` B) | `98cd6c59113c5ced7ac81a28add8cb153e28347c3a53b8cd72b7bc178029e462` | **EXACT MATCH** |
| **Migration Manifest** | [`data/processed/migration/gtzan/migration_manifest.json`](file:///d:/CSA/MusicScope%20AI/data/processed/migration/gtzan/migration_manifest.json) | `468113754c692a2aaf46f62f7fabff0f8eb701613217a1c8a544dd1cbdcd76b8` | **EXACT MATCH** |
| **Split Manifest** | [`data/processed/splits/gtzan_v2/split_manifest.json`](file:///d:/CSA/MusicScope%20AI/data/processed/splits/gtzan_v2/split_manifest.json) | `ff88868e29035a450ae7ad98b6dedfab5883b8efa39ed9c0cdef8fb64870f89c` | **EXACT MATCH** |
| **Acoustic Feature Cache** | [`data/processed/cache_v2/gtzan/acoustic/features.parquet`](file:///d:/CSA/MusicScope%20AI/data/processed/cache_v2/gtzan/acoustic/features.parquet) | `86cd67179bc38a1642167cf40f5e0e695bd9187af76a520e6f4cea3b79fb8080` | **EXACT MATCH** |
| **Mel Spectrogram NPZ** | [`data/processed/cache_v2/gtzan/acoustic/mel_spectrograms.npz`](file:///d:/CSA/MusicScope%20AI/data/processed/cache_v2/gtzan/acoustic/mel_spectrograms.npz) | `202fca5e99a136aa28d01b2bf20e7a4fdccc6dd2c3c353babe16ae5cffeb6442` | **EXACT MATCH** |
| **Policy & Governance** | `policy_disposition = INTERNAL_POC_ONLY` | `promoted_to_production = False`, `synthetic_data_used = False` | **VERIFIED** |

*(Legacy `models/experiments/gtzan/` artifacts also remain untouched on disk for auditability.)*
