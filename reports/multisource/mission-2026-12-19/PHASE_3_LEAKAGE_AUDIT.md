# Phase 3 — Split Leakage Audit (`gtzan`)

**Date:** `2026-12-13`  
**Unit Test Verification:** [`tests/unit/test_multisource_splits_phase3.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_multisource_splits_phase3.py) -> **`4 passed in 3.14s`**

---

## 1. Mandatory Pairwise Disjointness Verification

| Partition Pair | `track_id` Overlap | `dataset_track_id` Overlap | `audio_sha256` Overlap | `artist_id` Overlap | Layer-2 Near-Dup Crossings |
|---|---:|---:|---:|---|---:|
| `train` vs `validation` | **`0`** | **`0`** | **`0`** | `NOT_APPLICABLE_MISSING_ARTIST_ID` | Reported in `near_duplicate_candidates.csv` |
| `train` vs `test` | **`0`** | **`0`** | **`0`** | `NOT_APPLICABLE_MISSING_ARTIST_ID` | Reported in `near_duplicate_candidates.csv` |
| `validation` vs `test` | **`0`** | **`0`** | **`0`** | `NOT_APPLICABLE_MISSING_ARTIST_ID` | Reported in `near_duplicate_candidates.csv` |

**Total Cross-Split Layer-2 Near-Duplicate Candidates (Cosine `>= 0.992`):** **`6`** (`4` high-confidence `>= 0.996`) out of `12` total pairs across `984` tracks — explicitly logged and preserved for transparent presentation disclosure rather than covert removal.

## 2. Explicit Methodological Limitation Disclosure

- Exact-byte leakage (`7` cross-split identical SHA-256 pairs previously found in pre-migration GTZAN cache) is **eliminated (`0` overlap)** because Layer-1 SHA deduplication executed strictly prior to splitting.
- Because GTZAN lacks upstream artist metadata, stratified splitting is track-level and **cannot claim artist-independent generalization** (Sturm, 2013 caveat remains visible in every manifest and benchmark report).
