# Phase 3 — Split Generation & Verification Report (`gtzan`)

**Seed:** `42` (`StratifiedShuffleSplit` on `primary_label`, post-Layer-1 dedup)  
**Split Status:** **`PASS_TRACK_ONLY_NO_ARTIST_ID`**  
**Split Manifest SHA-256:** `ff88868e29035a450ae7ad98b6dedfab5883b8efa39ed9c0cdef8fb64870f89c`

---

## 1. Partition Sizes & Per-Class Stratification (`984` Tracks)

| Class | Train (`70%`) | Validation (`15%`) | Test (`15%`) | Total Eligible |
|---|---:|---:|---:|---:|
| `blues` | 70 | 15 | 15 | 100 |
| `classical` | 70 | 15 | 15 | 100 |
| `country` | 70 | 15 | 15 | 100 |
| `disco` | 69 | 15 | 15 | 99 |
| `hiphop` | 69 | 14 | 15 | 98 |
| `jazz` | 69 | 15 | 15 | 99 |
| `metal` | 64 | 14 | 14 | 92 |
| `pop` | 69 | 15 | 14 | 98 |
| `reggae` | 69 | 15 | 15 | 99 |
| `rock` | 69 | 15 | 15 | 99 |
| **Total** | **`688`** | **`148`** | **`148`** | **`984`** |

## 2. Artifact Hashes (`data/processed/splits/gtzan_v2/`)

- `split_assignments.parquet`: `87,197` B (`fc261fede7993e63ae388c2a3983545c0c390783d15ac8d01af41516af271f41`)
- `split_assignments.csv`: `145,379` B (`bee04e9d364e24777ec6e876215f9031e15ecdeff4b73b2232199a4330333c9d`)
- `duplicate_mapping.csv`: `3,513` B (`bb45d319b6f7aa6c39477e1385c9844692cf1faf3d9b4a8145c360378c155904`)
- `near_duplicate_candidates.csv`: `1,121` B (`0ad3219d4f4b919e40b02b092a732deb9c389bf024a6f1ea89258e56db301195`)
