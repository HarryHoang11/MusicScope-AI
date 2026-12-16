# PHASE 11C — INDEPENDENT SCIENTIFIC ACCEPTANCE REPORT

- **Project:** MusicScope AI
- **Audit Mode:** Independent Artifact & Metric Recomputation (`scratch/phase11_cd_audit.py`, exit code `0`)
- **Dataset Scope:** Multi-source governance with MTG-Jamendo metadata primary + GTZAN Schema v2 backup (`INTERNAL_POC_ONLY`)

---

## 1. Dataset Integrity, Reconciliation & Source Separation

### 1.1 Multi-Source Status Matrix (`backup_dataset_service.get_dataset_status_bundle`)

| Dataset | Priority / Role | Task / Taxonomy | Availability Status | Metadata Tracks | Verified Clean Audio | License / Disposition | Cross-Taxonomy Comparable |
|---|---|---|---|---:|---:|---|:---:|
| **MTG-Jamendo** | Primary (`0`) | Multi-label (`mtg_jamendo_87_genres`) | `METADATA_VERIFIED_AUDIO_BLOCKED` | `55,609` (`36,367` / `36,664` CC+tags) | `0` (`BLOCKED`) | `TRACK_LEVEL_CC` + `CC BY-NC-SA 4.0` metadata | `False` |
| **MagnaTagATune** | Backup Priority `1` | Multi-label (`magnatagatune_188_tags`) | `METADATA_VERIFIED_AUDIO_MISSING` | `25,863` (`21,642` tagged) | `0` (not downloaded / HOLD) | `RESEARCH_ONLY_ATTRIBUTION` | `False` |
| **GTZAN** | Backup Priority `2` | Single-label (`gtzan_10_genres`) | `VERIFIED_AUDIO_AND_METADATA` | `1,000` (`984` clean eligible) | `999` decoded / `984` eligible (`1` corrupt) | `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` (`INTERNAL_POC_ONLY`) | `False` |
| **FMA Small** | Backup Priority `3` | Single-label (`fma_small_8_top_genres`) | `METADATA_VERIFIED_AUDIO_MISSING` | `8,000` (`5,188` license-eligible metadata) | `0` (audio missing) | `TRACK_LEVEL_CC` (`CONDITIONAL_RESEARCH_CANDIDATE_METADATA_ONLY`) | `False` |

### 1.2 GTZAN Schema v2 Migration, Quarantine & Split Integrity

Verified directly from `data/processed/migration/gtzan/{migration_manifest.json,validation_summary.json,eligible_tracks.parquet,rejected_records.parquet,quarantined_records.parquet}` and `data/processed/splits/gtzan_v2/{split_manifest.json,split_assignments.parquet,near_duplicate_candidates.csv}`:

- **AppleDouble Sidecar Filtering:** `1,012` macOS `._*` sidecars ignored before enumeration; `0` sidecar paths present in `eligible_tracks.parquet`.
- **Exact Migration Reconciliation (`reconciles_exact = True`):**
  - `discovered = 1,000`, `parsed = 1,000`, `decoded_pass = 999`, `corrupt_failed = 1`
  - `eligible = 984` (`dataset_id = ['gtzan']`, `0` missing labels, `0` synthetic records)
  - `rejected = 13` (`EXACT_SHA_DUPLICATE`)
  - `quarantined = 3` (`2` conflicting-label byte-identical pair `metal.00058` / `rock.00016`, `1` corrupt `jazz.00054`)
- **Governance Gate (`validation_summary.json`):**
  - `default_production_compat_check['compatible_with_v2'] = False` (`LICENSE_POC_ONLY_NOT_PRODUCTION_ELIGIBLE`)
  - `eligible_poc_training_validation['valid'] = True` (`allow_internal_poc = True`, `984` records)
- **Decoupled Feature Cache v2 (`extraction_status.json`):**
  - Fingerprint `c126b71d2f02bfc1eee26e668b35f35de91c6308e1a16a218ed20ba0a9b0ca51`, `extracted_count = 984`, `failed_count = 0`, `unique_sha256_count = 984`, `decoupled_acoustic_only = True`, `mel_shape = [64, 128]`.
- **Leakage & Split Verification (`PASS_TRACK_ONLY_NO_ARTIST_ID`):**
  - Split sizes: `train = 688`, `validation = 148`, `test = 148` (sum = `984`).
  - `train vs val vs test` exact `track_id` overlap = `0`; exact `audio_sha256` overlap = `0`.
  - **Mandatory Limitation Preserved:** GTZAN lacks upstream `artist_id` (`artist_disjoint_verified = False`, Sturm 2013 caveat). Layer-2 acoustic similarity audit found `12` near-duplicate candidate pairs (`8` high confidence), including `6` cross-split candidate pairs (`4` high confidence), retained without silent deletion (`silent_deletions_performed = 0`) and explicitly disclosed in UI and reports.

---

## 2. Independent Held-Out Test Metric Recomputation (`HybridSoftVoting_257d`)

Bundle loaded directly from `models/experiments/gtzan_v2/model_bundle.joblib` (`sha256 = 061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67`, matching `model_provenance.json` and `evaluation_report.json` = `True`), evaluated independently against the `148` held-out test records aligned by `track_id`:

| Metric | Reported (`evaluation_report.json`) | Independently Recomputed (`sklearn`) | Match Status |
|---|---:|---:|:---:|
| Test Correct / Total | `114 / 148` | `114 / 148` (`cm_diag_sum=114`, `cm_sum=148`) | **EXACT MATCH** |
| Test Accuracy | `0.770270` | `0.770270` | **EXACT MATCH** |
| Balanced Accuracy | `0.770476` | `0.770476` | **EXACT MATCH** |
| Macro-F1 | `0.765959` | `0.765959` | **EXACT MATCH** |
| Weighted-F1 | `0.765908` | `0.765908` | **EXACT MATCH** |
| Macro OVR mAP | `0.826502` | `0.826502` | **EXACT MATCH** |
| Confusion Matrix (`10x10`) | `10x10` stored in JSON | Alphabetical 10 classes (`blues..rock`), `cm_matches_eval_json = True` | **EXACT MATCH** |
| Test Row Supports (`blues..rock`) | `15,15,15,15,15,15,14,14,15,15` | `[15, 15, 15, 15, 15, 15, 14, 14, 15, 15]` | **EXACT MATCH** |

### Validation, Cross-Validation, CIs & Baselines Recorded in `evaluation_report.json`

- **Validation Selection Split (`HybridSoftVoting_257d`):** Accuracy `0.777027`, Macro-F1 `0.777186`, Balanced Acc `0.777619`, Weighted-F1 `0.776142`, mAP `0.859962`.
- **Train+Validation 5-Fold Stratified CV (`n=836`, zero test leakage):** CV Accuracy `0.7740 ± 0.0444`, CV Macro-F1 `0.7745 ± 0.0445`.
- **Bootstrap 95% CIs (`n_bootstrap=1000`, `test`, `n=148`):** Accuracy `[0.7027, 0.8378]` (median `0.7703`); Macro-F1 `[0.6905, 0.8275]` (median `0.7606`).
- **Baseline Deltas on Held-Out Test (`n=148`):**
  - vs `Dummy Prior`: `+0.6689` Accuracy, `+0.7476` Macro-F1
  - vs `LogisticRegression (65F)`: `+0.0743` Accuracy, `+0.0705` Macro-F1
  - vs `LinearSVC (65F)`: `+0.0878` Accuracy, `+0.0899` Macro-F1

### Per-Class Held-Out Test Performance & Primary Error Modes

- **Strongest classes:** `classical` (`F1=0.9677`, `AP=1.0000`), `jazz` (`F1=0.9655`, `AP=0.9791`), `metal` (`F1=0.8966`, `AP=0.9565`), `reggae` (`F1=0.8485`, `AP=0.9231`).
- **Weakest / Most Confused Classes (`34` misclassified / `148`, `22.97%` error):** `disco` (`F1=0.6154`, `Recall=0.5333`), `rock` (`F1=0.6154`, `Recall=0.5333`), `pop` (`F1=0.6429`). Top confusion pairs (`error_analysis.json`): `country -> blues (3)`, `disco -> hiphop (3)`, `rock -> blues (3)`, plus `2` errors each for `blues -> country`, `hiphop -> pop`, `hiphop -> reggae`, `pop -> country`, `rock -> disco`.

---

## 3. Scientific Acceptance Verdict

- **Status:** **`PASS_WITH_DISCLOSED_LIMITATIONS`**
- **Verified Proven:** All GTZAN Schema v2 counts, SHA-256 hashes, leakage controls, held-out test metrics, confusion matrix alignment, and separation from MTG-Jamendo, FMA, MagnaTagATune, and synthetic UI previews are independently verified.
- **Disclosed Constraints Preserved:** Production promotion remains `False` (`INTERNAL_POC_ONLY`), `artist_disjoint_verified=False`, and cross-taxonomy numerical comparisons remain disabled (`False`).
