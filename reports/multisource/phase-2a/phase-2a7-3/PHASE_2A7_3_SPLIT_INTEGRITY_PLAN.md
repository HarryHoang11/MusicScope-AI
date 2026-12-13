# Phase 2A.7.3 — Dataset Split Integrity & Leakage Elimination Plan

**Scope:** Design specification for Sections `16.6` (Rebuild Train/Validation/Test Splits), `16.1`/`16.9` (Leakage & Historical MTG Split Isolation)  
**Target Modules:** `src/validation/splits.py`, `src/data/adapters/base_adapter.py`, `src/data/adapters/{gtzan,fma,magnatagatune,mtg}_adapter.py`, `src/classification/{benchmark,multilabel}.py`  
**Mode:** Strictly Read-Only Planning Document (Zero split files or reports overwritten)  

---

## 1. Root-Cause Audit of Existing Split Integrity State

| Dataset | Observed Split Mechanism | Artist IDs | Observed Counts (`train / val / test`) | Verified Leakage & Integrity Findings |
|---|---|---|---|---|
| **MTG-Jamendo** (Historical baseline) | Upstream `split-0` TSVs (`train`, `validation`, `test`) + `audit_split_partitions()` | Yes (`3,565` unique) | Metadata catalog: `32,859 / 11,101 / 11,565` (`84` unassigned); Eligible+genre: `21,144 / 6,868 / 8,284` (`71` unassigned) | `data/splits/split_audit.json` reported `PASS` on track & artist IDs (`0` overlap), **YET `audio_checksum_audit` recorded `25` cross-split duplicate SHA-256 groups affecting `62` tracks** (`60` in genre split; excluded only by `src/ingestion/pilot.py`). `MTGJamendoAdapter.inspect_status()` currently emits `leakage_warnings=[]` instead of surfacing `split_audit.json`. |
| **GTZAN** (`gtzan`) | `GTZANAdapter.load_metadata()` calls `assign_artist_grouped_splits()` (`seed=42`, `70/15/15` stratified by `primary_label`) | **No** (`artist_id=""`, `None`) | Adapter & Cache: `699 / 150 / 150` (`999` decoded tracks)<br>Post-benchmark dedup: `688 / 147 / 149` (`984` tracks) | **Verified split-order bug:** `GTZANAdapter` splits BEFORE exact-byte deduplication! Direct inspection of `data/processed/cache/gtzan/features.parquet` proved **`14` duplicate-SHA pairs (`28` rows)**: **`7` pairs cross split boundaries** (`disco.00098/00099`, `hiphop.00076/00078`, `hiphop.00039/00045`, `metal.00044/00065`, `metal.00045/00066`, `pop.00054/00060`, `reggae.00081/00082`) plus **`1` cross-label conflict** (`metal.00058` == `rock.00016`). Additionally, Sturm (2013) documented non-identical same-artist/recording segments undetected by exact-byte SHA. |
| **FMA Small** (`fma_small`) | Upstream official `("set", "split")` (`training`/`validation`/`test`) inside `tracks.csv` | **Yes** (`2,309` unique across `8,000`) | All `8,000`: `6,400 / 800 / 800` | Read-only probe verified **`0` artist overlap and `0` track overlap across ALL THREE pairs (`train∩val`, `train∩test`, `val∩test`)**. **Gaps remaining:** (1) `FMAAdapter.inspect_status()` only checks `train∩test` (misses `train∩val` & `val∩test`); (2) post-ND-filter (`5,191` Non-ND tracks) split balance and cross-split audio SHA-256 uniqueness (`0` groups once audio exists) have NOT yet been audited. |
| **MagnaTagATune** (`magnatagatune`, HOLD) | `GroupShuffleSplit` inside `MagnaTagATuneAdapter.load_metadata()` (`70/15/15`, `seed=42`) | **Yes** (`230` clean artists, SHA-1 derived, `0` missing) | Clean (`21,642`): `15,886 / 2,646 / 3,110` | Read-only probe verified `0` artist/track overlaps across all 3 split pairs (resolving the `45`-artist leak in MIRG's `0-b/c/d-f` folder convention). Missing audio prevents SHA-256 audio duplicate check and closed-set `top_k` tag survival check per split. |

**Mandatory Isolation Rule (Section 16.6):** Never reuse MTG's `split-0` TSVs or `data/splits/split_audit.json` for `GTZAN`, `FMA Small`, or `MagnaTagATune`. Each dataset MUST maintain its own frozen, versioned split artifact (`data/splits/<dataset_id>_splits.parquet`) and audit manifest (`data/splits/<dataset_id>_split_audit.json`), leaving `data/splits/split_audit.json` intact as historical MTG evidence.

---

## 2. Dataset-Specific Splitting & Leakage-Prevention Design

### 2.1 Mandatory Execution Order (Strict Invariant Across All Datasets)
```text
[Step 1] Decode / Audio Integrity Filter (exclude FAIL_* / CORRUPT_AUDIO)
   │
   ▼
[Step 2] License & Eligibility Filter (exclude ND / Missing / Excluded)
   │
   ▼
[Step 3] Cross-Label Conflicting-Hash Removal + Exact-SHA Deduplication
   │     (Never split before deduplicating identical audio bytes!)
   ▼
[Step 4] Grouping Key Construction
   │     - Official artist-disjoint split (`FMA Small`: `set.split`)
   │     - Artist-grouped split (`MagnaTagATune`: `GroupShuffleSplit(artist_id)`)
   │     - Track-level stratified split (`GTZAN` only: mandatory `artist_disjoint_verified=False` flag + acoustic near-duplicate diagnostic!)
   ▼
[Step 5] Complete 6-Axis Leakage Audit (`audit_dataset_splits()`)
   │     Check ALL 3 split pairs (`train∩val`, `train∩test`, `val∩test`) on:
   │     (a) track_id, (b) artist_id (when available), (c) audio_sha256,
   │     (d) near-duplicate acoustic distance diagnostic, (e) min class support per split,
   │     (f) exact label proportions
   ▼
[Step 6] Persist Frozen Split Parquet + Signed `split_audit.json`
```

### 2.2 Detailed Rules by Dataset

#### A. `fma_small` (Target Production Replacement Split)
- **Source split:** Use FMA's official `set.split` (`6,400 / 800 / 800`), NEVER re-randomize via `StratifiedShuffleSplit` (which could break artist disjointness if misconfigured and would violate upstream benchmark reproducibility).
- **Post-ND-filter verification required upon Phase 2B audio acquisition:**
  1. Filter `2,809` restricted/ND tracks -> retain `5,191` Non-ND CC/CC0/PD tracks.
  2. Assert all `8` top genres remain represented in all three partitions (`train`, `validation`, `test`) with sufficient support (>= `20` tracks per class in val/test, or flag minority-class imbalance if any genre drops excessively under ND exclusions).
  3. Assert **`0` artist overlaps, `0` track overlaps across all 3 pairs (`train∩val`, `train∩test`, `val∩test`)**.
  4. Once `fma_small.zip` audio is unpacked, compute `audio_sha256` for every track and run cross-split duplicate-SHA-256 resolution BEFORE freezing `data/splits/fma_small_splits.parquet` (`conflicting_hash_rows_removed`, `cross_split_duplicate_hash_count == 0`).

#### B. `gtzan` (Internal POC Only — Mandatory Deduplication + Repeat Disclosure)
- **Fix pre-split deduplication bug in `GTZANAdapter` (`gtzan_adapter.py:182`):**
  1. Exclude corrupt `jazz/jazz.00054.wav` (`FAIL_SOUNDFILE_DECODE`).
  2. Require SHA-256 digests (`audio_validation_cache.json` or live stream hash) BEFORE split assignment.
  3. Exclude cross-label SHA pair (`metal.00058` & `rock.00016`) and deterministic duplicate siblings (keeping `1` canonical row per exact SHA -> **`984` clean tracks**).
  4. Group any known **artist/fault-filtered cluster IDs** if an explicit reproducible fault-filtered mapping table is reviewed and approved; otherwise assign deterministic `StratifiedShuffleSplit(seed=42, 70/15/15)` strictly over the **`984` deduplicated tracks**, guaranteeing `0` exact-SHA overlaps across splits.
  5. Record explicit **non-artist-disjoint flag (`artist_disjoint_verified: false`)** plus near-duplicate cosine similarity diagnostic (`cosine >= 0.999` across normalized 65D acoustic vectors across splits) in `gtzan_split_audit.json` so same-artist / Sturm (2013) segment repeats are surfaced transparently rather than hidden.
- **Note on non-SHA near-duplicates:** Even after exact-byte deduplication (`984` tracks), GTZAN contains identical recordings encoded with subtle trimming/phase differences or tracks by identical artists across genres/same genre (Sturm 2013). Any evaluation on GTZAN without verified artist grouping MUST carry the explicit caveat that reported accuracy/F1 estimates random-track performance rather than unseen-artist generalization.

#### C. `magnatagatune` (If Reactivated Later)
- Preserve `GroupShuffleSplit(groups=artist_id)` over post-dedup, non-empty-label tracks (`seed=42`, `70/15/15`), verifying `0` overlaps on `track_id`, `artist_id`, and `audio_sha256` across all 3 pairs AND auditing multi-label tag prevalence stability after `top_k` closed-set vocabulary filtering.

---

## 3. Mandatory `data/splits/<dataset_id>_split_audit.json` Schema

Every dataset split audit MUST persist:
- `dataset_id`, `source_dataset_version` (archive SHA-256/SHA-1), `input_manifest_sha256`
- `split_seed` (`42`), `split_algorithm` (e.g., `"official_fma_set_split_post_license_filter"` or `"stratified_post_sha_dedup_seed42"`), `grouping_strategy` (`"artist_id"`, `"official_split"`, or `"none_track_only_with_caveat"`)
- `artist_disjoint_verified`: boolean
- `partition_counts`: `{train, validation, test}` (`tracks`, `unique_tracks`, `unique_artists`, `label_counts`)
- `pair_overlap_audit`: `artist_overlap_counts`, `track_overlap_counts`, `audio_sha256_overlap_counts` explicitly for ALL 3 pairs (`train_validation`, `train_test`, `validation_test`)
- `deduplication_summary`: `conflicting_label_hashes_removed`, `exact_sha_duplicates_removed`, `excluded_track_ids`
- `near_duplicate_warning_pairs`: optional count/list of high-similarity cross-split pairs when `artist_id` is absent
- `audit_status`: `"PASS"` ONLY when all applicable ID, artist, and SHA-256 cross-split checks equal `0` AND every split has valid non-empty labels; otherwise `"FAIL"` (blocks model training).
