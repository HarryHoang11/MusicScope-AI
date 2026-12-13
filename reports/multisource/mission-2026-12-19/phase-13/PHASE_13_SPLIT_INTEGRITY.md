# PHASE 13 — SPLIT INTEGRITY & LEAKAGE AUDIT REPORT

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Target Artifact:** `data/processed/unified/unified_split_assignments.parquet` (`671,471` bytes, SHA-256 `5b2ca1ffde70145188b1782ad6cb70fb0cb7a6a83b5bc7522a492ed13be2f11f`)
- **Audit Scope:** Independent check of active split disjointness, SHA-256 overlap, artist-disjointness upstream vs active, cross-source leakage risks, and design of a non-destructive multi-source split architecture.

---

## 1. Active `unified_split_assignments.parquet` Audit

| Dataset (`dataset_id`) | `train` | `validation` | `test` | `excluded_rejected` | `excluded_quarantined` | `unassigned_audio_missing` | Total Rows | Active `artist_disjoint_verified` |
|---|---:|---:|---:|---:|---:|---:|---:|:---:|
| `gtzan` | `688` | `148` | `148` | `13` | `3` | `0` | **`1,000`** | `False` *(upstream missing `artist_id`)* |
| `fma_small` | `0` | `0` | `0` | `0` | `0` | `8,000` | **`8,000`** | N/A (`MISSING` audio) |
| `magnatagatune` | `0` | `0` | `0` | `0` | `0` | `25,863` | **`25,863`** | N/A (`MISSING` audio) |
| `mtg_jamendo` | `0` | `0` | `0` | `0` | `0` | `55,609` | **`55,609`** | N/A (`MISSING` audio) |
| **Total** | **`688`** | **`148`** | **`148`** | **`13`** | **`3`** | **`89,472`** | **`90,472`** | **Mixed (`False` on GTZAN POC)** |

Verified invariants on `unified_split_assignments.parquet`:
- Unique `track_id` count: **`90,472`** (`0` records assigned to more than one split).
- Pairwise `verify_pairwise_split_integrity()` on active GTZAN (`984` eligible): **`PASS_TRACK_ONLY_NO_ARTIST_ID`**, `0` `track_id` overlaps, `0` `dataset_track_id` overlaps, **`0` `audio_sha256` overlaps** across `(train, validation)`, `(train, test)`, and `(validation, test)`.
- No confirmed or unresolved active multi-source duplicate crosses active `train/val/test` because all non-GTZAN records remain in `unassigned_audio_missing`.

---

## 2. Upstream Official Split Leakage Audit (Before Combining Sources)

### 2.1 Intra-Dataset Artist Disjointness (Official Splits Preserved)
| Dataset Scope | Assigned Rows | Unassigned | Unique Artists (`train` / `val` / `test`) | Internal Artist Overlap (`tr∩va` / `tr∩te` / `va∩te`) | Finding |
|---|---:|---:|---|---:|---|
| **`fma_small`** (`8,000`) | `8,000` (`6,400` / `800` / `800`) | `0` | `2,309` (`1,888` / `219` / `202`) | **`0` / `0` / `0`** | Upstream artist-disjoint |
| **`fma_full`** (`106,574`) | `106,574` | `0` | `16,341` (`14,015` / `1,121` / `1,205`) | **`0` / `0` / `0`** | Upstream artist-disjoint |
| **`mtg_jamendo` `split-0`** (`55,609`) | `55,525` (`32,859` / `11,101` / `11,565`) | `84` (`27` artists) | `3,565` (`2,139` / `713` / `713`) | **`0` / `0` / `0`** | Upstream artist-disjoint |
| **`magnatagatune`** (`25,863`) | `0` (upstream `none`) | `25,863` | `0` numeric `artist_id` (`270` names in `clip_info_final.csv`) | N/A | Requires name/folder-group splitting (`45`-artist leak documented if naive) |
| **`gtzan`** (`1,000`) | `0` upstream | `984` split locally | `0` (`artist_id=None`) | Unverifiable (`artist_disjoint_verified=False`) | Sturm (2013) same-artist caveat disclosed |

### 2.2 Cross-Source Leakage Triggered If Upstream Splits Were Merged Naively
- Combining FMA Small + MTG-Jamendo upstream splits crosses **`94` high-risk (`88` `Likely duplicate` + `6` `Uncertain`) pairs** (`100` total including `6` `Not duplicate`):
  - `45` pairs cross `fma_small:train <-> mtg_jamendo:validation`
  - `32` pairs cross `fma_small:validation <-> mtg_jamendo:train`
  - `17` pairs cross `fma_small:train <-> mtg_jamendo:test`
  - `4` pairs cross `fma_small:test <-> mtg_jamendo:train`
  - `2` pairs cross `fma_small:validation <-> mtg_jamendo:test`
- Additional cross-artist identity risk: **`66`** internal `(artist, title)` collisions within `fma_small` and **`49`** `mtg_jamendo <-> magnatagatune` pairs (all `Williamson` in MTG `test` vs unsplit Magna clips) plus **`1,534`** `(artist, title)` keys shared between `fma_full` and `mtg_jamendo`.
- **Verdict on Multi-Source Upstream Splits:** **Upstream dataset splits MUST NOT be concatenated directly.**

---

## 3. Proposed Multi-Source Leakage-Safe Split Design (Non-Destructive)

Implemented as a non-destructive validator/planner in [`src/validation/phase13_scientific_audit.py`](file:///d:/CSA/MusicScope%20AI/src/validation/phase13_scientific_audit.py) (`propose_multisource_group_splits`), preserving existing `unified_split_assignments.parquet` untouched until audio acquisition:

1. **Three-Layer Audio & License Gate First:** Admit only records with `audio_status="PASS"`, valid 64-hex `audio_sha256`, valid task label(s), and non-ND / non-HOLD conservative `strictest_license_status`.
2. **Union-Find Connected-Component Graph (`_UnionFind`):** Merge records into indivisible components whenever ANY edge exists:
   - **Edge Type A — Exact `audio_sha256` match** (global across all datasets).
   - **Edge Type B — Upstream `artist_id` / normalized `artist_name` identity** (never fabricates numeric IDs; explicitly tracks missing-artist gaps).
   - **Edge Type C — Cross-Source / Intra-Source Metadata & Acoustic Duplicate Candidates** classified as `Confirmed duplicate`, `Likely duplicate`, or conservatively `Uncertain`.
3. **Component-Level Stratified / Balanced Allocation:** Assign entire connected components deterministically (`seed=42`) to `train` / `validation` / `test` (`70 / 15 / 15`), asserting **`0` post-split boundary crossings** across SHAs, verified `artist_id`s, and duplicate edges.
4. **Honest Provenance Disjointness Flagging:** Emit `artist_disjoint_verified=True` ONLY when every record in the training subset carries a verified non-null `artist_id` AND post-split artist intersection equals `0`; keep `False` whenever GTZAN or unverified clip artist names are included.
