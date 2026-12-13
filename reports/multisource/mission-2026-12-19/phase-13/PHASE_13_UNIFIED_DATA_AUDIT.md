# PHASE 13 — UNIFIED CANONICAL DATASET AUDIT REPORT

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Audit Target:** `data/processed/unified/canonical_dataset_v2.parquet`
- **Verified File Metrics:** `2,561,350` bytes | SHA-256 `d7a3477c2ab619c63ea23fde1212cc078aa7db67c471d11649c82c0c8bef57ea`
- **Audit Mode:** Strictly Read-Only Independent Verification (recomputed directly from Parquet artifacts without altering Phase 12 outputs)

---

## 1. Schema, Record Count, and Primary Key Verification

| Audit Check | Expected / Claimed | Independently Recomputed | Status |
|---|---|---|---|
| Total Records | `90,472` | **`90,472`** | `VERIFIED` |
| Schema Width & Column Order | `31` `CANONICAL_SCHEMA_V2_COLUMNS` | Exact `31/31` match | `VERIFIED` |
| Unique `track_id` | `90,472` (`0` duplicates) | **`90,472`** (`0` duplicates) | `VERIFIED` |
| `validate_canonical_v2_dataframe(..., validation_mode="catalog_audit")` | `valid=True`, `err=0`, `warn=4,615` | `valid=True`, `err=0`, `warn=4,615` | `VERIFIED` |
| Synthetic Records (`assert_no_synthetic_records`) | `0` synthetic records/markers | **`0`** (`Assertion/RuntimeError` clean) | `VERIFIED` |
| Active Non-GTZAN Local Audio | `0` audio files verified | **`0`** (`89,472` `audio_status="MISSING"`) | `VERIFIED` |

Native single-dataset validation checks (`validate_canonical_v2_dataframe(..., require_single_dataset=True)`) were also executed independently for each constituent dataset:
- `gtzan` (`single_label`, `allow_internal_poc=True`): `valid=True`, `rows=1,000`, `eligible=984`, `err=0`, `warn=0`
- `fma_small` (`single_label`, `allow_internal_poc=False`): `valid=True`, `rows=8,000`, `eligible=0`, `err=0`, `warn=0`
- `magnatagatune` (`multi_label`, `allow_held_datasets=False`): `valid=True`, `rows=25,863`, `eligible=0`, `err=0`, `warn=4,221` (empty tags)
- `mtg_jamendo` (`multi_label`, `allow_internal_poc=False`): `valid=True`, `rows=55,609`, `eligible=0`, `err=0`, `warn=394` (empty genre tags)

---

## 2. Source Composition and Audio / Validation / Eligibility Matrix

| Source Dataset (`dataset_id`) | Rows | Share | `PASS` Audio | `FAIL_SOUNDFILE_DECODE` | `MISSING` Audio | `is_eligible=True` | `validation_status` Distribution | `provenance_status` |
|---|---:|---:|---:|---:|---:|---:|---|---|
| `mtg_jamendo` | `55,609` | `61.47%` | `0` | `0` | `55,609` | `0` | `PENDING_AUDIO_CHECK`: `55,215`; `INVALID_LABELS`: `394` | `PARTIAL_MISSING_AUDIO_HASH` (`55,609`) |
| `magnatagatune` | `25,863` | `28.59%` | `0` | `0` | `25,863` | `0` | `PENDING_AUDIO_CHECK`: `21,642`; `INVALID_LABELS`: `4,221` | `HOLD_UNVERIFIED` (`25,863`) |
| `fma_small` | `8,000` | `8.84%` | `0` | `0` | `8,000` | `0` | `PENDING_AUDIO_CHECK`: `8,000` | `PARTIAL_MISSING_AUDIO_HASH` (`8,000`) |
| `gtzan` | `1,000` | `1.11%` | `999` | `1` | `0` | **`984`** | `VALIDATED`: `997`; `INVALID_LABELS`: `2`; `INVALID_AUDIO`: `1` | `PARTIAL_MISSING_ARTIST_ID` (`1,000`) |
| **Unified Total** | **`90,472`** | **`100.00%`** | **`999`** | **`1`** | **`89,472`** | **`984`** | **`PENDING_AUDIO_CHECK`: `84,857`; `INVALID_LABELS`: `4,617`; `VALIDATED`: `997`; `INVALID_AUDIO`: `1`** | **`PARTIAL_MISSING_AUDIO_HASH`: `63,609`; `HOLD_UNVERIFIED`: `25,863`; `PARTIAL_MISSING_ARTIST_ID`: `1,000`** |

Notes on GTZAN's `16` excluded records:
- `13` excluded with `EXACT_SHA_DUPLICATE`
- `2` quarantined with `CONFLICTING_LABEL_SHA` (`metal.00058` / `rock.00016` — `INVALID_LABELS`)
- `1` quarantined with `CORRUPT_AUDIO` (`jazz.00054` — `FAIL_SOUNDFILE_DECODE`, `INVALID_AUDIO`)

---

## 3. Exact Null-Value Matrix (All 31 Canonical Columns)

The following `10` columns contain non-zero nulls across the `90,472` records (`21` remaining columns have **`0`** nulls):

| Column | Null Count | Non-Null Count | Root Cause Reconciliation |
|---|---:|---:|---|
| `artist_id` | `26,863` | `63,609` | `25,863` `magnatagatune` (upstream lacks numeric `artist_id`) + `1,000` `gtzan` (unavailable upstream) |
| `album_id` | `26,863` | `63,609` | `25,863` `magnatagatune` + `1,000` `gtzan` |
| `audio_path` | `89,472` | `1,000` | Audio unavailable locally for `fma_small` (`8,000`), `magnatagatune` (`25,863`), `mtg_jamendo` (`55,609`) |
| `audio_sha256` | `89,472` | `1,000` | Hash cannot be computed without local audio binaries |
| `audio_size_bytes` | `89,472` | `1,000` | File size unavailable without local audio binaries |
| `duration_seconds` | `1` | `90,471` | GTZAN `jazz.00054.wav` failed `soundfile` decode (`FAIL_SOUNDFILE_DECODE`) |
| `sample_rate` | `89,473` | `999` | `89,472` missing audio + `1` corrupt `jazz.00054.wav` |
| `channels` | `89,473` | `999` | `89,472` missing audio + `1` corrupt `jazz.00054.wav` |
| `primary_label` | `4,615` | `85,857` | `4,221` untagged MagnaTagATune clips + `394` MTG-Jamendo tracks without genre tag |
| `exclusion_reason` | `984` | `89,488` | Only the `984` clean eligible GTZAN tracks have `exclusion_reason=None` |

Zero-null columns (`21`): `track_id`, `dataset_id`, `dataset_track_id`, `audio_status`, `labels`, `label_source`, `taxonomy_version`, `label_mapping_version`, `source_dataset`, `dataset_version`, `source_record_id`, `metadata_sha256`, `license_id`, `license_status`, `attribution_required`, `commercial_use_allowed`, `derivatives_allowed`, `redistribution_allowed`, `is_eligible`, `validation_status`, `provenance_status`.

---

## 4. License Classification & Exclusion Breakdown Across Unified Dataset

| `license_status` | Total Rows | `fma_small` | `mtg_jamendo` | `magnatagatune` | `gtzan` |
|---|---:|---:|---:|---:|---:|
| `ELIGIBLE_NC_SA` | `27,445` | `3,814` | `23,631` | `0` | `0` |
| `RIGHTS_CONFLICT_HOLD` | `25,863` | `0` | `0` | `25,863` | `0` |
| `EXCLUDED_ND` | `21,649` | `2,790` | `18,859` | `0` | `0` |
| `ELIGIBLE_PERMISSIVE` | `14,407` | `1,374` | `13,033` | `0` | `0` |
| `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` | `1,000` | `0` | `0` | `0` | `1,000` |
| `EXCLUDED_UNKNOWN_OR_OTHER` | `108` | `22` | `86` | `0` | `0` |
| **Total** | **`90,472`** | **`8,000`** | **`55,609`** | **`25,863`** | **`1,000`** |

---

## 5. Audit Conclusion

`data/processed/unified/canonical_dataset_v2.parquet` faithfully consolidates all **`90,472`** ingested records across the 4 datasets into Canonical Schema v2 with **`0`** schema errors, **`0`** duplicate `track_id` entries, **`0`** synthetic records, and clean preservation of missing fields without fabrication. However, **`89,472` (`98.89%`)** records remain in `PENDING_AUDIO_CHECK` / `INVALID_LABELS` state due to `audio_status="MISSING"`, leaving GTZAN (`984` `INTERNAL_POC_ONLY` tracks) as the sole source with verified local audio.
