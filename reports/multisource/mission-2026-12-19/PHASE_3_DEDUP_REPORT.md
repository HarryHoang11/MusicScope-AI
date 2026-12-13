# Phase 3 — Three-Layer Deduplication Report (`gtzan`)

**Date:** `2026-12-13`  
**Split Artifacts Dir:** `data/processed/splits/gtzan_v2/`  
**Module:** [`src/validation/multisource_splits.py`](file:///d:/CSA/MusicScope%20AI/src/validation/multisource_splits.py)

---

## 1. Three-Layer Audit Outcomes

| Layer | Rule & Scope | Observed Live Outcome on GTZAN (`1,000` Discovered -> `984` Clean) | Policy Action |
|---|---|---|---|
| **Layer 1: Exact File-Byte SHA-256** | Group raw `audio_sha256` BEFORE split generation; quarantine cross-label ties, reject duplicate copies deterministically | `985` unique SHA-256 digests across `999` decoded PASS files (`1` corrupt excluded prior): **`1` cross-label conflict pair (`2` tracks: `metal.00058` == `rock.00016`) + `13` same-genre duplicate copies** removed prior to splitting | **`0` residual SHA duplicates** across all `984` split tracks (`duplicate_mapping.csv`) |
| **Layer 2: Non-Destructive Acoustic Near-Duplicate Scan** | Standardized 15s mono `MFCC(13) + Spectral Centroid + RMS` cosine similarity (`>= 0.992`; high-confidence `>= 0.996`) | **`12` candidate pairs** (`8` high-confidence `>= 0.996`); **`6` pairs (`4` high-confidence) cross split boundaries** | **Logged transparently in `near_duplicate_candidates.csv`; `0` silent deletions** |
| **Layer 3: Artist Grouping Metadata** | Group splits by `artist_id` whenever upstream artist identifiers exist | `artist_id` is **100% null** (`None`) in GTZAN (`provenance_status="PARTIAL_MISSING_ARTIST_ID"`) | Documented `grouping_strategy="none_stratified_track_only_after_sha_dedup"`, `artist_disjoint_verified=False` |
