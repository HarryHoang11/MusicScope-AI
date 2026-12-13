# PHASE 12D & 12E — UNIFIED CANONICAL DATASET, DATA QUALITY & SPLIT INTEGRITY REPORT

- **Project:** MusicScope AI
- **Implementation Module:** [`src/data/unified_canonical.py`](file:///D:/CSA/MusicScope%20AI/src/data/unified_canonical.py)
- **Output Directory:** `data/processed/unified/`
- **Unified Schema Validator:** `validate_canonical_v2_dataframe(..., task_type="multi_label", validation_mode="catalog_audit", allow_internal_poc=True, allow_held_datasets=False, require_single_dataset=False)` -> **`valid = True`, `error_count = 0`**

---

## 1. Unified Multi-Source Canonical Dataset Breakdown (`90,472` Records)

| Dataset Source | Task / Taxonomy | Canonical Rows | Audio `PASS` | Audio `MISSING` | Corrupt / Dup Excluded | Active Split Ready? |
|---|---|---:|---:|---:|---:|:---:|
| **`mtg_jamendo`** | Multi-label (`mtg_jamendo_95_genres@cafd8e20c2`) | `55,609` | `0` | `55,609` | `0` (`394` empty genre flagged) | `No` (`unassigned_audio_missing`) |
| **`magnatagatune`** | Multi-label (`magnatagatune_188_tags@v1`) | `25,863` | `0` | `25,863` | `0` (`4,221` empty tag flagged) | `No` (`unassigned_audio_missing`, `HOLD`) |
| **`fma_small`** | Single-label (`fma_small_8_top_genres@v1`) | `8,000` | `0` | `8,000` | `0` (`5` missing lic, `17` cond) | `No` (`unassigned_audio_missing`) |
| **`gtzan`** | Single-label (`gtzan_10_genres@v1`) | `1,000` | `999` (`984` clean eligible) | `0` | `1` corrupt + `13` dup + `2` conflict | **POC only** (`688` train / `148` val / `148` test) |
| **Total Unified Corpus** | **Canonical Schema v2 (`31` columns)** | **`90,472`** | **`999`** (`984` `is_eligible=True`) | **`89,472`** | **`16`** (`3` quar + `13` dup + `1` audio err overlapping) | **`984` POC only / `0` multi-source** |

*(Note: Plus `106,574` full FMA metadata rows preserved cleanly in `data/processed/migration/fma/fma_full_metadata.parquet`, with `3,153` `raw_tracks`-only rows separated in `fma_raw_only_records.parquet`.)*

---

## 2. Unified Artifacts & SHA-256 Registry (`data/processed/unified/`)

| Artifact | Size (Bytes) | Verified SHA-256 | Purpose |
|---|---:|---|---|
| `canonical_dataset_v2.parquet` | `2,561,350` | `d7a3477c2ab619c63ea23fde1212cc078aa7db67c471d11649c82c0c8bef57ea` | Unified `90,472 × 31` Schema v2 catalog |
| `unified_split_assignments.parquet` | `671,471` | `5b2ca1ffde70145188b1782ad6cb70fb0cb7a6a83b5bc7522a492ed13be2f11f` | Decoupled split table + upstream audit column |
| `migration_quality_report.json` | `5,401` | `5c4cb060f8b412ff495e09e7ba7d6aa7dd78bad6c552af35fb56d74bb5324279` | Null matrix, license/validation breakdown & cross-source scan |
| `migration_reconciliation.json` | `9,022` | `b6f222349d6f48283ead69d00d81682028db165856366af6a11e9359fd5a4033` | End-to-end record accounting across all 4 sources + full FMA |
| `dataset_manifest.json` | `—` | Written atomically alongside artifacts | Master manifest (`production_approved=false`, `synthetic_data_included=false`) |

---

## 3. Data Quality, Provenance & Leakage Audit (`migration_quality_report.json`)

- **Duplicate Track IDs (`track_id`):** **`0`** across all `90,472` records (`<dataset_id>::<id>` namespace collision-free).
- **Eligible Audio SHA-256 Duplicates (`is_eligible=True`):** **`0`**.
- **Synthetic & Spotify Contamination:** **`0`** synthetic records (`assert_no_synthetic_records` enforced pre- & post-concat); **`0`** EchoNest / Spotify records.
- **Artist ID Integrity (No Fabrication Policy):**
  - `artist_id` nulls = `26,863` (`1,000` GTZAN upstream absent + `25,863` MagnaTagATune lacking numeric upstream ID — Magna artist display names preserved separately in `clip_metadata_audit.parquet` without inventing synthetic artist IDs).
  - `mtg_jamendo` (`3,565` distinct artists) & `fma_small` (`0` missing `artist_id`) preserve exact upstream IDs cleanly for future artist-grouped splitting once audio arrives.
- **Nulls & Label Audit:**
  - `primary_label` nulls = `4,615` (`4,221` untagged MagnaTagATune clips + `394` empty-genre MTG tracks), explicitly flagged `INVALID_LABELS` + `EMPTY_LABELS` (`schema_warning_count = 4,615`, `schema_error_count = 0`).
  - `duration_seconds` null = `1` (`gtzan::jazz.00054` corrupt WAV).
  - License distribution across unified `90,472`: `ELIGIBLE_NC_SA=27,445`, `RIGHTS_CONFLICT_HOLD=25,863`, `EXCLUDED_ND=21,649`, `ELIGIBLE_PERMISSIVE=14,407`, `RESEARCH_ONLY_UNCLEAR_COPYRIGHT=1,000`, `EXCLUDED_UNKNOWN_OR_OTHER=108`.
- **Cross-Source Overlap Discovery (Flag-Only, Non-Destructive):**
  - Exact normalized `(artist_name, track_title)` check identified **`174` real cross-source candidate pairs** across `fma_small`, `magnatagatune`, and `mtg_jamendo` (e.g., `brad sucks — never get out` in `fma::012521` & `magnatagatune::36480/36481/36483`; `l'onomatopeur — pour petite tete` in `fma::013571` & `mtg_jamendo::track_0006699`), logged explicitly in `migration_quality_report.json` to prevent future cross-dataset split leakage.
- **Split Integrity:** Only GTZAN holds active POC splits (`train=688`, `validation=148`, `test=148`, `artist_disjoint_verified=False` due to upstream `artist_id=None`, `6` Layer-2 cross-split pairs retained & disclosed). All `89,472` non-GTZAN records remain `unassigned_audio_missing`.
