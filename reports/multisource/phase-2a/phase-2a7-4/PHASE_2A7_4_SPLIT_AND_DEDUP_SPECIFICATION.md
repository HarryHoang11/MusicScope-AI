# Phase 2A.7.4 — Layered Duplicate Detection & Split Integrity Specification

**Phase Status:** DESIGN-ONLY SPECIFICATION  
**Existing Baselines Audited:** `src/validation/splits.py`, `src/data/adapters/base_adapter.py:100-222`, `src/classification/benchmark.py:217-255`  

---

## 1. Verified Failures in Existing Split & Duplicate Handling

1. **GTZAN Split-Before-Dedup Inversion (`src/data/adapters/gtzan_adapter.py:182`):** `GTZANAdapter` assigns `train/validation/test` across `999` decoded WAVs BEFORE deduplicating `14` exact-byte SHA-256 pairs (`28` files), placing **`7` byte-identical duplicate pairs across split boundaries** inside `data/processed/cache/gtzan/features.parquet` plus **`1` cross-label byte duplicate (`metal.00058` == `rock.00016`)**.
2. **Incomplete Pairwise Checks (`src/data/adapters/fma_adapter.py:219-223`):** `FMAAdapter.inspect_status()` checks only `train ∩ test` for artist overlap, ignoring `train ∩ validation`, `validation ∩ test`, and audio-hash duplicates.
3. **MTG Surface Discrepancy (`data/splits/split_audit.json` vs `mtg_adapter.py:153`):** MTG's `split_audit.json` carries `status: "PASS"` for track/artist IDs even though `audio_checksum_audit` recorded **`25` cross-split duplicate-SHA groups affecting `62` tracks** (`60` in genre split), and `MTGJamendoAdapter.inspect_status()` outputs `leakage_warnings=[]`.

---

## 2. Three-Layer Duplicate Detection Architecture

All duplicate detection runs **strictly BEFORE split assignment** (or before split freeze on upstream-split datasets like `FMA Small`), producing an immutable audit table preserved alongside eligible tracks.

### Layer 1: Exact File-Byte Duplicates (`audio_sha256`)
- **Hash input:** Raw decoded/stored audio file bytes (SHA-256 hex digest). *(Wait: `audio_sha256` captures file-level identical copies cleanly across copies, renames, or mislabeled duplicates.)*
- **Conflicting-Label Policy:** If `groupby("audio_sha256")["labels"].nunique() > 1` (e.g., GTZAN `metal.00058.wav` vs `rock.00016.wav`, hash `56e2b93b263a...`), **EXCLUDE EVERY MEMBER** of that hash group cleanly with `exclusion_reason = "CONFLICTING_LABEL_SHA"` (ambiguous ground truth cannot be adjudicated by tie-break).
- **Same-Label Canonical Representative Selection:** When all rows in an exact-SHA group carry identical normalized `labels` (and identical `dataset_id`):
  1. If upstream `split` exists (`fma_small` `set.split`): if all copies belong to the SAME split, keep lowest lexicographic `(split, track_id)` and mark siblings `EXACT_SHA_DUPLICATE` (`duplicate_of = canonical_track_id`). If copies span DIFFERENT official splits (`cross-split`), **EXCLUDE ALL** or assign group atomically ONLY if single split can preserve zero cross-split bleed without disturbing disjointness — conservative default: exclude excess copies when identical within one split, and reject/quarantine cross-split pairs (`CROSS_SPLIT_EXACT_DUPLICATE`) cleanly in audit log!
  2. If dataset has no pre-frozen split (`gtzan`): keep lowest lexicographic `track_id`, mark siblings `EXACT_SHA_DUPLICATE` (`duplicate_of`), and remove siblings BEFORE `SplitManager` runs (`GTZAN: 999 -> 997 -> 984` clean unique tracks).
- **Traceability Map:** Export `duplicate_mapping.csv` (`duplicate_track_id, canonical_track_id, audio_sha256, labels_match, exclusion_reason`).

### Layer 2: Audio-Equivalent / Near-Duplicate Detection (Non-Silent Candidate Review)
- **Motivation:** Re-encoded bitrates, tiny header edits, silence trimming (`0.1s` offsets), or overlapping song excerpts (Sturm 2013 documented `~50+` GTZAN same-artist/recording repeats whose raw WAV bytes differ).
- **Method:** After extracting standardized features or chromaprint/perceptual hashes (within a pre-split diagnostic pass on `L2`-normalized MFCC + Chroma summary vectors or spectral frame cross-correlation):
  - Compute exact intra-dataset cosine similarity / distance candidate pairs exceeding strict threshold (`cosine >= 0.9985` or standardized Euclidean distance `<= 0.15`).
  - **CRITICAL POLICY:** Do **NOT** automatically delete Layer-2 candidates silently! Emit `near_duplicate_candidates.csv` with pairwise similarity scores, labels, and artist IDs (if any) for human review OR cluster-grouped split enforcement ONLY after owner threshold sign-off.
  - Record summary count (`near_duplicate_candidate_count`, `threshold_used`) directly inside every split audit report.

### Layer 3: Artist-Level Grouping (`artist_id`)
- **Rule for Datasets WITH Verified Artist Metadata (`fma_small`, `magnatagatune`, `mtg_jamendo`):**
  - Use `artist_id` as mandatory grouping key (`GroupShuffleSplit` for `magnatagatune`; verified upstream disjoint `set.split` for `fma_small`).
  - **Null `artist_id` guard:** Rows missing valid `artist_id` in an artist-grouped dataset MUST NOT silently mix with grouped rows or coalesce under `""` / `"unknown"` (treating all unknown artists as one mega-group or splitting blindly); flag as `MISSING_ARTIST_ID` or quarantine per dataset policy.
- **Rule for Datasets WITHOUT Artist Metadata (`gtzan`):**
  - Explicitly set `grouping_strategy = "none_stratified_track_only_after_sha_dedup"` and `artist_disjoint_verified = False`.
  - Never allow any code or report to claim "artist-independent generalization" for GTZAN.

---

## 3. Mandatory Three-Pair Split Verification & Audit Schema

Every split evaluation MUST verify ALL THREE unordered partition pairs:
1. **`train` vs `validation`**
2. **`train` vs `test`**
3. **`validation` vs `test`**

Checking ALL 5 Axes per pair (where applicable):
- `track_id` overlap (`== 0` mandatory)
- `dataset_track_id` overlap (`== 0` mandatory)
- `audio_sha256` overlap (`== 0` mandatory after Layer-1 dedup)
- `artist_id` overlap (`== 0` mandatory when `artist_id_available == True`; explicitly marked `"NOT_APPLICABLE_MISSING_ARTIST_ID"` rather than `0` when unavailable!)
- `near_duplicate_cross_split_candidates` (Layer-2 diagnostic count recorded explicitly; zero unreviewed threshold breaches permitted when configured strict)
- **Label Support & Split Completeness Check:** Single-label requires >= `2` samples per class in `train` and >= `1` in `validation` & `test` (post-ND filter: `FMA Small` `Instrumental` has `19` test tracks -> passes floor, skewness flagged); Multi-label requires non-empty `train/validation/test` post-`non_empty_mask` and >= `2` positive + >= `2` negative `train` samples per vocabulary tag (`benchmark.py:397-406`).

### Strict Split Report Status Semantics (`PASS` vs `PASS_WITH_CAVEATS` vs `FAIL`)
Never mark a split `"VERIFIED / PASS"` unconditionally if artist grouping could not run or near-duplicate checks were skipped:
- **`PASS_FULL_DISJOINT`:** Checks executed for `track_id`, `audio_sha256`, **and** `artist_id` across all 3 pairs with `0` overlaps AND Layer-2 scan completed.
- **`PASS_TRACK_ONLY_NO_ARTIST_ID`:** Required exclusively for `GTZAN` once Layer-1 `audio_sha256` overlap == `0` across all 3 pairs, explicitly flagging `artist_disjoint_verified: false` (`missing_identity_information`).
- **`FAIL` (Blocks Training):** Any exact-SHA overlap > `0`, track overlap > `0`, unexpected artist overlap > `0`, empty split partition, or unexecuted required check (`status = "INCOMPLETE"`).
