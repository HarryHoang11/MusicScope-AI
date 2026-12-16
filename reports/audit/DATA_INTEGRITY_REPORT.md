# MusicScope AI — Data Integrity, Provenance & Privacy Audit Report

**Audit Date:** 2026-12-14  
**Verified Against:** Parquet/CSV/JSON artifacts, SHA-256 digests, `src/config.py`, `src/data/`, `src/services/`

---

## 1. Non-Negotiable Data Constraints Verification

| Dataset / Tier | Expected Constraint | Independently Observed State | Verdict |
|---|---|---|---|
| **MTG-Jamendo** (Tier 1) | Metadata verified (`55,609` tracks), audio `BLOCKED`, `0` local MP3, zero fabricated audio | `canonical_dataset_v2.parquet`: `55,609` MTG rows; `inspect_platform_status()`: `audio_status="BLOCKED"`, `local_audio_files_count=0`, `trained_model_available=False`, `eligible_license_count=36,728` | **PASS** (minor UI/config hardcoding `ISS-005`) |
| **FMA Small / Full** (Tier 1) | Precomputed `518` features only; `0` local verified MP3s; no audio training claim | `canonical_dataset_v2.parquet`: `8,000` `fma_small` rows; `fma_small/precomputed_features.parquet`: `(8000, 520)` (`track_id`, `fma_track_id`, `518` features); `0` local MP3s | **PASS** |
| **MagnaTagATune** (Tier 1) | `RIGHTS_CONFLICT_HOLD`; held from training/redistribution | `canonical_dataset_v2.parquet`: `25,863` rows, all mapped `license_status="RIGHTS_CONFLICT_HOLD"`; zero ML training artifacts | **PASS** |
| **GTZAN Schema v2** (Tier 2) | `INTERNAL_POC_ONLY`; `984` clean unique (`688/148/148`); corrupt/conflicting quarantined; never promoted to production | `cache_v2/gtzan/acoustic/features.parquet`: `(984, 77)` (`65F + 12 metadata/fingerprint cols`), `0` NaN/Inf across numeric columns; `split_assignments.parquet`: `train=688, validation=148, test=148`; `evaluation_report.json`: `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` / `INTERNAL_POC_ONLY` | **PASS** (UI display bug `ISS-003`, `ISS-004`; Git packaging split `ISS-008`) |
| **Synthetic Demo** (Tier 3) | `240` tracks + 440Hz demo tone; isolated via `assert_no_synthetic_records` | `canonical_dataset_v2.parquet`: `0` synthetic rows; `benchmark.py:194` & `gtzan_v2_trainer.py:128,140,142` enforce `assert_no_synthetic_records` & disallow synthetic mixing | **PASS** |
| **Zero Spotify Policy** | `spotify_allowed=False`, `0` Spotify API/feature columns anywhere | `music_similarity.py:74-77` & `dataset_builder.py` fail-closed on `"spotify"` substring; verified `0` Spotify credentials/features in repo | **PASS** |

---

## 2. Canonical Schema v2 & Split Integrity Check (Independently Executed)

Running read-only inspection directly on `data/processed/unified/canonical_dataset_v2.parquet`:
- **Shape:** `(90472, 31)` — exact match (`55,609` `mtg_jamendo` + `25,863` `magnatagatune` + `8,000` `fma_small` + `1,000` `gtzan` = `90,472`).
- **License Distribution (`license_status`):**
  - `ELIGIBLE_NC_SA`: `27,445`
  - `RIGHTS_CONFLICT_HOLD`: `25,863` (MagnaTagATune)
  - `EXCLUDED_ND`: `21,649`
  - `ELIGIBLE_PERMISSIVE`: `14,407`
  - `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`: `1,000` (GTZAN)
  - `EXCLUDED_UNKNOWN_OR_OTHER`: `108`
- **MTG `split-0` Audit (`data/splits/split_audit.json`):**
  - `artist_overlap_counts`: `{"train_validation": 0, "train_test": 0, "validation_test": 0}`
  - `track_overlap_counts`: `{"train_validation": 0, "train_test": 0, "validation_test": 0}`
  - Note: `audio_checksum_audit` flags `25` cross-split duplicate audio hashes (`62` tracks) transparently recorded in `split_audit.json` and filtered out during benchmark deduplication (`benchmark.py:217-237`).

---

## 3. Protected SHA-256 Verification

All baseline assets verified cleanly during this audit via `hashlib.sha256`:
1. `dist/MusicScope_AI_Complete.zip`: `1,500,082` bytes — `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` (MATCH)
2. `dist/MusicScope_AI_SHA256.txt`: `94` bytes — `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243` (MATCH)
3. `models/experiments/gtzan_v2/model_bundle.joblib`: `36,730,761` bytes — `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67` (PRESENT & VERIFIED)
4. `models/experiments/gtzan_v2/evaluation_report.json`: `84,245` bytes — `8dadce68abff87f4ce88fd2211ba0f83e8040f28eb3ac6845d714126a0764b0c` (PRESENT & VERIFIED)
5. `data/processed/unified/canonical_dataset_v2.parquet`: `2,561,350` bytes — `d7a3477c2ab619c63ea23fde1212cc078aa7db67c471d11649c82c0c8bef57ea` (PRESENT & TRACKED)
6. `data/processed/cache_v2/gtzan/acoustic/features.parquet`: `589,446` bytes — `86cd67179bc38a1642167cf40f5e0e695bd9187af76a520e6f4cea3b79fb8080` (PRESENT & TRACKED)

---

## 4. Verified Data Integrity & Packaging Defects

1. **`ISS-003` — Page 03 Contradiction (`failed_count=0` vs `3` Quarantined Rows):**
   - `backup_datasets.py:329` reads `failed_count` (`0`) from `cache_v2/gtzan/acoustic/extraction_status.json` (which only processed the 984 clean eligible tracks), while `load_failed_tracks_log("gtzan")` (`backup_dataset_service.py:357-370`) merges `quarantined_records.csv` containing `jazz.00054` (`FAIL_SOUNDFILE_DECODE`) plus `metal.00058` and `rock.00016` (audio decoded `PASS`, quarantined due to `CONFLICTING_LABEL_SHA`). Presenting `0` in the KPI card directly above a 3-row table labeled `failed_tracks.csv — 3 bản nhạc` confuses users and auditors.
2. **`ISS-004` — Sanitized Path Fragment Leak & Unlocalized Caveats on Page 01:**
   - `data/manifests/gtzan_manifest.json:34` stores `"Error opening 'D:\\\\\\\\CSA\\\\\\\\MusicScope AI\\\\\\\\data\\\\\\\\backup\\\\\\\\gtzan\\\\\\\\genres\\\\\\\\jazz\\\\\\\\jazz.00054.wav': "`. In `backup_dataset_service.py:25, 87-88, 189`, `_WIN_PREFIX_RE` fails to strip multi-escaped backslashes or leaves raw slashes after `.replace("\\", "/")`, emitting `///data////backup////gtzan////genres////jazz////jazz.00054.wav` directly onto Page 01 (`backup_datasets.py:167-182`), alongside raw English notes and `leakage_warnings`.
3. **`ISS-005` — Hardcoded MTG Manifest Fallback Counts:**
   - `src/config.py:107-108` hardcodes `lic_total = 55701; lic_eligible = 36728` whenever `audio_licenses.csv` exists, and `L133` hardcodes `metadata_tracks_count=55609`. If `audio_licenses.csv` or the canonical parquet changes, `PlatformStatus` returns stale hardcoded constants rather than real row counts.
4. **`ISS-008` — Legacy vs Schema v2 Artifact Git Tracking Asymmetry:**
   - `git ls-files` proves legacy `models/experiments/gtzan/model_bundle.joblib` and `data/processed/cache/gtzan/` are tracked in Git, whereas canonical `models/experiments/gtzan_v2/` is `.gitignore`d (`models/experiments/*/`). Consequently, Streamlit Community Cloud deploys the legacy v1 files unused at runtime while omitting the canonical v2 model (`36.73 MB`), causing `MODEL_NOT_PACKAGED` on Page 10.
