# Phase 2A.7.3 — Training Data Migration Plan (Metadata, Labels & Dataset Builder)

**Scope:** Design specification for Sections `16.3` (Metadata & Label Pipeline), `16.5` (Training Dataset Builder), and `16.9` (Historical MTG Evidence Preservation)  
**Mode:** Strictly Read-Only Planning Document (No code or data modified in Phase 2A.7.3)  

---

## 1. Canonical Metadata & Provenance Schema (`Canonical v2`)

Current `STANDARD_METADATA_COLUMNS` (`src/data/adapters/base_adapter.py:24-40`, 15 columns) leaves dataset version, eligibility decisions, exclusion reasons, and artist-disjointness metadata external to the normalized DataFrame. Before building training datasets from replacement sources, extend adapter/builder output while keeping all 15 existing columns intact (backward-compatible extension):

### 1.1 Required Canonical Core Columns (Existing 15)
| Column | Dtype | Nullable | Normalization Rule |
|---|---|---|---|
| `track_id` | `str` | No | Dataset-unique string ID (e.g., GTZAN `blues.00000`, FMA `track_000002` or `"2"`, Magna `str(clip_id)`, MTG `track_0000001`). Never blank or duplicated within dataset. |
| `dataset_id` | `str` | No | Lowercase registry key (`"gtzan"`, `"fma_small"`, `"magnatagatune"`, `"mtg_jamendo"`). |
| `artist_id` | `str` | No | Source ID (`MTG`, `FMA`), normalized SHA-1 hash (`Magna`: `mtt_art_<12hex>`), or empty `""` (`GTZAN`). Never silently fabricated for datasets lacking artist IDs. |
| `artist_name` | `str` | Yes (`""`) | UTF-8 stripped string (`""` if unknown). |
| `title` | `str` | Yes (`""`) | Original track title or `path.stem` (`GTZAN`). |
| `audio_path` | `str \| None` | Yes | Resolved local file path when verified present, else `None` (no synthetic audio substitution). |
| `duration_seconds` | `float64` | Yes (`NaN`) | Numeric duration in seconds. **Fix required:** `src/data/adapters/mtg_adapter.py:85` MUST read `work.get("duration_seconds")` rather than `work.get("duration")`. |
| `task_type` | `str` | No | Strictly `"single_label"` or `"multi_label"`. |
| `taxonomy_name` | `str` | No | Native taxonomy ID (`"gtzan_10_genres"`, `"fma_small_8_top_genres"`, `"magnatagatune_188_tags"`, `"mtg_jamendo_87_genres"`). |
| `target_labels` | `str` | No | Native pipe-delimited label string (`"rock\|pop"` for multi-label; single class token for single-label). |
| `primary_label` | `str` | No | First sorted/primary label (`single_label` == `target_labels`). |
| `split` | `str` | No | Strictly in `{"train", "validation", "test", "unassigned", "excluded"}`. Must come from reproducible post-dedup/post-license split artifacts, not ad-hoc runtime randomization. |
| `license_info` | `str` | No | Exact source license string/category preserved verbatim before policy mapping. |
| `is_corrupted` | `bool` | No | Explicit boolean (`True` only when SoundFile/Librosa decode fails; separated cleanly before `select_model_features()`). |
| `corruption_reason` | `str` | Yes (`""`) | Exact decoder error code/message (e.g., `FAIL_SOUNDFILE_DECODE`). |

### 1.2 Mandatory Provenance, License & Split Governance Extensions (`+7 Columns`)
| Column | Dtype | Purpose |
|---|---|---|
| `source_version` | `str` | Archive/metadata immutable identifier (e.g., FMA `fma_metadata.zip` SHA-1 + `fma_small.zip` SHA-1; GTZAN `genres.tar.gz` SHA-256 `b28cc067...`; MTG `cafd8e20c2...`). |
| `license_status` | `str` | Normalized policy enum: `ELIGIBLE_CC`, `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, `EXCLUDED_ND`, `EXCLUDED_MISSING_OR_OTHER`, `HOLD_RIGHTS_CONFLICT`. |
| `eligibility_decision` | `str` | `"ELIGIBLE"`, `"POC_INTERNAL_ONLY"`, `"EXCLUDED"`, `"HOLD"`. Production model training MUST permit only `"ELIGIBLE"` (or explicit `allow_poc_internal=True` for `POC_INTERNAL_ONLY` into `models/experiments/`). |
| `exclusion_reason` | `str` | Empty when included; exact coded reason (`CORRUPT_AUDIO`, `ND_LICENSE`, `EMPTY_LABELS`, `DUPLICATE_AUDIO_SHA256`, `CONFLICTING_LABEL_SHA256`, `MISSING_AUDIO`, `MISSING_OFFICIAL_SPLIT`) — ensures zero silent drops. |
| `artist_id_available` | `bool` | Explicit flag (`False` for `gtzan`, `True` for `fma_small`, `magnatagatune`, `mtg_jamendo`). |
| `audio_sha256` | `str` | Empty if audio missing; 64-hex SHA-256 once audio file validated. Preserved for cross-split deduplication. |
| `is_synthetic` | `bool` | Strictly `False` on all adapter/real builders (synthetic isolation invariant). |

---

## 2. Dataset-Specific Conversion & License Mapping Specifications

### 2.1 `fma_small` (Recommended Production-Grade Replacement Target Once Audio Acquired)
- **Source columns:** MultiIndex header `[("set","subset"), ("set","split"), ("track","genre_top"), ("artist","id"), ("artist","name"), ("track","title"), ("track","duration"), ("track","license")]` from `data/backup/fma/metadata/fma_metadata/tracks.csv` (`260.4 MB`). Do **NOT** read `features.csv` or `echonest.csv` (forbidden Spotify-derived Echo Nest features + external pre-extracted matrix incompatible with MusicScope's Librosa pipeline).
- **Zero-silent-drop record accounting (`8,000` subset `"small"` rows):**
  1. Subset filter `("set", "subset") == "small"` -> `8,000` rows recorded in builder ledger.
  2. Official split mapping `{"training": "train", "validation": "validation", "test": "test"}` -> `6,400 / 800 / 800`; any unmapped value flagged `MISSING_OFFICIAL_SPLIT`.
  3. Non-empty `("track", "genre_top")` check -> `8` native balanced genres (`Electronic`, `Experimental`, `Folk`, `Hip-Hop`, `Instrumental`, `International`, `Pop`, `Rock`). Empty labels excluded with `EMPTY_LABELS`.
  4. **NEW Mandatory Per-Track License Gate (closing current `FMAAdapter` defect):**
     Audit on local `tracks.csv` showed raw license values span 63 distinct strings. Map deterministically using regex/rule parity with `src/ingestion/licenses.py`:
     - **Allow (`ELIGIBLE_CC` -> `ELIGIBLE`, `n = 5,191` observed):** CC0 / Public Domain (`112`), `CC BY` (`895`), `CC BY-SA` (`369`), `CC BY-NC` / `CC BY-NC-SA` (`3,815`, excluding `Noncommercial Sampling Plus`). Attribution metadata (`artist_name`, `title`, `license_info`) preserved verbatim.
     - **Exclude (`EXCLUDED_ND`, `n = 2,786` observed):** all `NoDerivatives` / `No Derivative Works` / `NoDerivs` variants (`2,738` NC-ND + `48` ND).
     - **Exclude (`EXCLUDED_MISSING_OR_OTHER`, `n = 23` observed):** `Art Libre` (`6`), `CC-Unknown` (`5`), `Noncommercial Sampling Plus` (`8`), `Sampling Plus` (`3`), `Music Sharing` (`1`).
  5. **Audio validation & SHA-256 duplicate pass (once `fma_small.zip` exists):** decode validation per `audio/validator.py`, mark failures `CORRUPT_AUDIO`, mark cross-split / within-dataset duplicate SHA-256 bytes `DUPLICATE_AUDIO_SHA256` / `CONFLICTING_LABEL_SHA256`.
  6. Preserve raw `tracks.csv` column snapshot inside audit ledger and emit `data/manifests/fma_small_audit_exclusions.csv`.

### 2.2 `gtzan` (Internal Technical POC Candidate — Non-Redistributable)
- **Source mapping:** Directory enumeration `genres/<genre>/*.wav` (filtering `._*` AppleDouble sidecars such as `data/backup/gtzan/._genres` and hidden dot files); `1,000` candidates discovered.
- **Type & missing-value handling:** `artist_id = ""`, `artist_id_available = False`, `duration_seconds` sourced strictly from SoundFile `audio_validation_cache.json` / extraction validation (missing duration recorded as `NaN` rather than silently defaulting to `30.0` if unverified!), `license_status = "RESEARCH_ONLY_UNCLEAR_COPYRIGHT"`, `eligibility_decision = "POC_INTERNAL_ONLY"`.
- **Mandatory Exclusion Ledger (all 16 tracks currently dropped invisibly or lazily):**
  - `1` corrupt file: `jazz/jazz.00054.wav` -> `excluded` with `CORRUPT_AUDIO` (`FAIL_SOUNDFILE_DECODE`).
  - `2` conflicting-label exact-SHA duplicate files: `metal.00058.wav` & `rock.00016.wav` (`sha256: 56e2b93b263a...`) -> BOTH rows explicitly logged as `CONFLICTING_LABEL_SHA256` and excluded (`n_usable = 997`).
  - `13` same-label exact-SHA duplicate files (1 each from 13 remaining duplicate SHA pairs) -> deterministic tie-break (keep lowest lexicographic `track_id`, mark sibling `DUPLICATE_AUDIO_SHA256`), yielding `984` clean unique tracks BEFORE split assignment.
- **Label & Taxonomy Preservation:** `gtzan_10_genres` (`blues`, `classical`, `country`, `disco`, `hiphop`, `jazz`, `metal`, `pop`, `reggae`, `rock`). Do NOT map onto MTG or FMA genre names.

### 2.3 `magnatagatune` (HOLD — Design Ready Once Rights & Audio Close)
- **Source columns:** `annotations_final.csv` (`25,863` clips × `188` tags) joined left on `clip_id` with `clip_info_final.csv` (`artist`, `title`, `segmentStart`, `segmentEnd`, `url`), deduplicating `clip_info_final.csv` by `clip_id`.
- **Missing & zero-tag records:** `4,221` clips carry zero positive annotations (`target_labels == ""`) -> MUST be exported into exclusion audit with `EMPTY_LABELS` (`clean_only=True` keeps `21,642` usable rows). `artist_id` derived deterministically via SHA-1 of lowercase collapsed whitespace (`mtt_art_<12hex>`), verifying `0` missing artists across clean rows.

---

## 3. Unified Training Dataset Builder Architecture (`src/preprocessing/training_dataset_builder.py`)

Design a new clean builder interface that orchestrates Adapter + License Filter + Audio/Cache Validation + Deduplication + Split Audit without mutating existing MTG `build_verified_metadata_catalog()` or synthetic demo generators:

```text
Adapter.load_metadata(clean_only=False)
   │  (preserves all 15 standard cols + native labels + exclusion ledger)
   ▼
[1. Policy & License Gate]
   ├── require_eligible_license=True  ──► blocks POC_INTERNAL_ONLY (GTZAN) & HOLD (Magna) & ND tracks
   └── allow_poc_internal=True      ──► permits GTZAN strictly with non-redistributable warning
   │
   ▼
[2. Audio & Decode Validation Gate]
   ├── Reject if audio_available == False (NO silent fallback to synthetic!)
   └── Exclude missing / FAIL_SOUNDFILE_DECODE / FAIL_LIBROSA_DECODE / FAIL_TRUNCATED rows -> exclusion log
   │
   ▼
[3. Exact-SHA Deduplication & Conflict Gate]  (BEFORE split assignment!)
   ├── Group by audio_sha256: if target_labels.nunique() > 1 -> exclude ALL conflicting rows
   └── Keep canonical first sorted track_id per duplicate hash -> log duplicates as excluded
   │
   ▼
[4. Reproducible Split Assignment / Verification]
   ├── Use dataset's pre-computed post-dedup split manifest (`data/splits/<dataset_id>_splits.parquet`)
   ├── Verify zero track / artist / SHA-256 cross-split overlaps
   └── Persist `data/splits/<dataset_id>_split_audit.json`
   │
   ▼
[5. Canonical Feature + Label Alignment & Firewall]
   ├── Inner join on `(track_id, audio_sha256)` with validated feature cache (`data/processed/cache/<dataset_id>/`)
   ├── Pass features strictly through `select_model_features(..., allowed_features=FEATURE_NAMES)`
   └── Output versioned `training_manifest.json` + `exclusions_audit.csv` + aligned `(X_df, meta_df, mel_paths)`
```

### Mandatory Safety & Isolation Invariants
1. **Zero silent fallback to synthetic data:** If no verified real dataset meets gates (e.g., audio files absent on disk or license policy blocks execution), `build_training_dataset()` MUST raise an explicit typed block error (`TrainingDataUnavailableError`), never silently returning `data/synthetic/synthetic_audio_features.parquet`.
2. **Legacy MTG isolation:** Existing `data/metadata/metadata_catalog.parquet` (`55,609` MTG rows) and `build_verified_metadata_catalog()` remain untouched for MTG Metadata Explorer (Pages `01`–`02`) and historical provenance audits.
3. **Multi-label compatibility bridge:** Training consumers (`multilabel.py` and `benchmark.py`) standardize on canonical `"target_labels"` (`|`-delimited) and `"dataset_id"`, deprecating reliance on MTG-specific `"genre_tags"` while preserving backward support via explicit schema normalization helper.

---

## 4. Artifact Storage & Origin Separation (Section 16.9)

| Artifact Origin Category | Directory Namespace | Policy & Mutation Rules |
|---|---|---|
| **1. Historical MTG Research Artifacts** | `data/raw/`, `data/metadata/metadata_catalog.parquet`, `data/splits/split_audit.json`, `data/manifests/{audio_licenses,exclusions,pilot_*}.csv`, `data/manifests/mtg_jamendo_manifest.json`, `outputs/{charts,tables,reports}/*`, `outputs/exports/research_provenance.json` | **READ-ONLY / PRESERVE.** Must carry explicit `"origin_classification": "HISTORICAL_MTG_RESEARCH"`. Never overwritten during replacement-dataset runs. |
| **2. Replacement Dataset Staging & Splits** | `data/backup/<dataset_id>/`, `data/processed/cache/<dataset_id>/`, `data/splits/<dataset_id>_splits.parquet`, `data/manifests/<dataset_id>_training_manifest.json` | **ISOLATED PER `dataset_id`.** Tagged `"origin_classification": "VERIFIED_REAL_<DATASET_ID>"` with archive & CSV source digests. |
| **3. Synthetic Demonstration Artifacts** | `data/synthetic/synthetic_audio_features.parquet`, `outputs/exports/synthetic_*`, temporary UI preview CSVs | **ISOLATED.** Tagged `"is_synthetic": true`, `"origin_classification": "SYNTHETIC_DEMO_ONLY"`. Blocked from `models/trained/` and `models/experiments/`. |
| **4. Experiment & Model Artifacts** | `models/experiments/<dataset_id>/` (POC / research-only such as GTZAN)<br>`models/trained/<dataset_id>/` (production-cleared datasets only) | **`models/trained/` blocked** unless `eligibility_decision == "ELIGIBLE"`, `audio_status == "VERIFIED"`, zero cross-split leakage, and owner approval. |
