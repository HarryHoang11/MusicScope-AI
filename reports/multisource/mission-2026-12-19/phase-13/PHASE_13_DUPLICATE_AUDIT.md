# PHASE 13 — CROSS-SOURCE DUPLICATE AUDIT REPORT

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Scope:** Full independent audit of all **`174`** Phase 12 cross-source overlap candidates PLUS an exhaustive all-to-all pairwise scan across **`89,472`** non-GTZAN records (`fma_small`, `magnatagatune`, `mtg_jamendo`).
- **Critical Scientific Rule:** **Normalized `(artist_name, track_title)` similarity and matching durations are NOT proof of audio identity.** Because `audio_sha256` is unavailable (`None`) on all `89,472` non-GTZAN records, **`0` pairs can be classified as `Confirmed duplicate`** until real audio files or verified acoustic/byte digests are acquired.

---

## 1. Executive Summary of Findings

| Scan Scope | Total Candidate Pairs | `Confirmed duplicate` | `Likely duplicate` | `Uncertain` | `Not duplicate` | Crosses Active Split | Crosses Upstream Split | Conflicting `license_status` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Phase 12 Reported Scan** (`unified_canonical.py`) | **`174`** (`171` FMA↔MTG + `3` FMA↔MTT) | `0` | **`156`** | **`10`** | **`8`** | `0` | **`100`** | **`28`** |
| **Phase 13 Exhaustive Cross-Source Scan** (`scan_all_pairwise_metadata_duplicates`) | **`224`** (`172` FMA↔MTG + `49` MTT↔MTG + `3` FMA↔MTT) | `0` | **`206`** | **`10`** | **`8`** | `0` | **`100`** | **`83`** |

### Why Phase 13 Found `+50` Missed Cross-Source Pairs (`174` → `224`)
Independent code inspection of `src/data/unified_canonical.py` identified two blindspots in Phase 12's overlap counter:
1. **`+1` Missed `fma_small <-> mtg_jamendo` Collision:** Phase 12 indexed `fma_small` using `title_index.setdefault(key, ...)`, which retained only the first `fma_small` record whenever an artist+title appeared twice in `fma_small`. Consequently, `fma_small::088854` (*Josh Woodward — Methylchloroisothiazolinone*, `239.0s`, upstream `train`) was dropped in favor of `fma_small::013325`, hiding its match with `mtg_jamendo::track_0078313` (`240.0s`, upstream `train`). True cartesian FMA↔MTG count is **`172`**, not `171`.
2. **`+49` Missed `mtg_jamendo <-> magnatagatune` Pairs:** Phase 12's `title_index` only indexed `fma_small`, leaving `mtg_jamendo` vs `magnatagatune` unchecked. Exhaustive pairwise matching surfaced **`9` unique `(artist, title)` keys** generating **`49` `(track, 29s clip)` pairs** — all tracks by **`Williamson`** (all located in `mtg_jamendo` upstream `test` split while paired `magnatagatune` clips sit in `RIGHTS_CONFLICT_HOLD`).
3. **Additional Intra-Source & `fma_full` Overlaps Recorded (Non-Destructive):**
   - Within `fma_small`: **`66`** duplicate `(artist, title)` keys (`79` excess rows; **`106`** intra-source pairs; examples include `The Sounds of Taraab`, `Michael Chapman`, `Josh Woodward`, and placeholder `"Title Unknown"` clusters).
   - Within `magnatagatune`: **`89,488`** intra-source `(artist, title)` pairs (expected because MagnaTagATune slices full recordings into multiple 29s segments).
   - Within `mtg_jamendo`: **`1,183`** intra-source `(artist, title)` pairs.
   - Beyond `fma_small`: `fma_full` (`106,574` tracks) shares **`1,534`** `(artist, title)` keys with `mtg_jamendo` and **`1`** with `magnatagatune`.

---

## 2. Complete Classification of the 174 Phase 12 Candidates

- **Unique Artists Involved:** **`39`**
- **Top Overlapping Artists (within the 174 set):** `Podington Bear` (`32`), `Kellee Maize` (`31`), `Josh Woodward` (`13` Phase 12 / `14` exhaustive), `et_` (`13`), `Jahzzar` (`13`), `Scott Holmes` (`12`), `A Ninja Slob Drew Me` (`6`), `Pianochocolate` (`6`), `Psychadelik Pedestrian` (`5`), `Movie Theater` (`5`), `Brad Sucks` (`3`), `The Golden Dawn` (`3`), `DJ Spooky` (`3`).

### 2.1 `Confirmed duplicate` (`0 / 174`, `0 / 224`)
Zero pairs qualify as `Confirmed duplicate` because all `89,472` non-GTZAN records have `audio_sha256 = None`.

### 2.2 `Likely duplicate` (`156 / 174`, `206 / 224`)
Comprises two sub-groups:
1. **`153` `fma_small <-> mtg_jamendo` full-track duration matches (`|dur_a - dur_b| <= 3.0s`)** (plus `fma_small::088854` -> `154` exhaustive). Representative multi-artist examples:

| `track_id_a` | `track_id_b` | Artist / Title | Dur A / B (`s`) | Upstream Split A / B | Crossing? | License A vs B |
|---|---|---|---:|---|:---:|---|
| `fma_small::122635` | `mtg_jamendo::track_1094433` | A Ninja Slob Drew Me — *Eden Bloom* | `197.0` / `196.9` | `train` / `train` | No | `ELIGIBLE_NC_SA` / `ELIGIBLE_NC_SA` |
| `fma_small::143532` | `mtg_jamendo::track_1379225` | beat.dowsing — *Dodo* | `236.0` / `236.5` | `train` / `validation` | **YES** | `ELIGIBLE_NC_SA` / `ELIGIBLE_NC_SA` |
| `fma_small::137151` | `mtg_jamendo::track_1346563` | Cloudjumper — *Awakening* | `251.0` / `251.7` | `train` / `validation` | **YES** | `ELIGIBLE_NC_SA` / `ELIGIBLE_NC_SA` |
| `fma_small::033020` | `mtg_jamendo::track_0358430` | Dublin Duck Dispensary — *Whistling/Cartoons* | `214.0` / `215.0` | `train` / `validation` | **YES** | **`EXCLUDED_ND` vs `ELIGIBLE_PERMISSIVE`** |
| `fma_small::064590` | `mtg_jamendo::track_0908245` | Frank Guerrero y su grupo aché — *Vamos a tocar sonero* | `220.0` / `220.0` | `validation` / `validation` | No | **`EXCLUDED_ND` vs `ELIGIBLE_NC_SA`** |
| `fma_small::062751` | `mtg_jamendo::track_0918870` | Jahzzar — *Birthday Cake* | `311.0` / `311.1` | `train` / `test` | **YES** | `ELIGIBLE_PERMISSIVE` / `ELIGIBLE_PERMISSIVE` |
| `fma_small::075746` | `mtg_jamendo::track_1138772` | Kellee Maize — *Age of Feminine* | `265.0` / `265.4` | `validation` / `train` | **YES** | `ELIGIBLE_PERMISSIVE` / `ELIGIBLE_NC_SA` |
| `fma_small::013571` | `mtg_jamendo::track_0006699` | L'Onomatopeur — *Pour Petite Tete* | `318.0` / `319.9` | `train` / `validation` | **YES** | `EXCLUDED_ND` / `EXCLUDED_ND` |
| `fma_small::013556` | `mtg_jamendo::track_0043886` | STEEP — *Let Me Go* | `128.0` / `129.5` | `validation` / `test` | **YES** | `ELIGIBLE_PERMISSIVE` / `ELIGIBLE_PERMISSIVE` |

2. **`3` `fma_small <-> magnatagatune` segment matches (`29.0s` Magna clips from a `122.0s` FMA track):**

| `track_id_a` | `track_id_b` | Artist — Title | Dur A / B (`s`) | Upstream Split A | License Status Conflict |
|---|---|---|---:|---|---|
| `fma_small::012521` | `magnatagatune::36480` | Brad Sucks — *Never Get Out* | `122.0` / `29.0` | `test` | `ELIGIBLE_NC_SA` vs `RIGHTS_CONFLICT_HOLD` |
| `fma_small::012521` | `magnatagatune::36481` | Brad Sucks — *Never Get Out* | `122.0` / `29.0` | `test` | `ELIGIBLE_NC_SA` vs `RIGHTS_CONFLICT_HOLD` |
| `fma_small::012521` | `magnatagatune::36483` | Brad Sucks — *Never Get Out* | `122.0` / `29.0` | `test` | `ELIGIBLE_NC_SA` vs `RIGHTS_CONFLICT_HOLD` |

*(Plus all **`49`** exhaustive-scan `mtg_jamendo <-> magnatagatune` pairs involving **`Williamson`**, where `29.0s` clips match `223.8s–508.8s` Jamendo `test` tracks.)*

### 2.3 All `10` `Uncertain` Pairs (`3.2s – 15.0s` Duration Offset)

| # | `track_id_a` | `track_id_b` | Artist — Title | Dur A / B (`s`) | Diff (`s`) | Upstream Split A / B | Crossing? |
|---:|---|---|---|---:|---:|---|:---:|
| 1 | `fma_small::013562` | `mtg_jamendo::track_0012822` | Maniax Memori — *It's Not Jazzz* | `221.0` / `224.2` | `3.2` | `train` / `train` | No |
| 2 | `fma_small::088863` | `mtg_jamendo::track_0078314` | Josh Woodward — *Gallows Hill* | `252.0` / `267.0` | `15.0` | `train` / `train` | No |
| 3 | `fma_small::022093` | `mtg_jamendo::track_0450544` | Josh Woodward — *I'm Not Dreaming* | `287.0` / `291.9` | `4.9` | `train` / `train` | No |
| 4 | `fma_small::075412` | `mtg_jamendo::track_0868271` | Kellee Maize — *Healing Tones* | `100.0` / `109.5` | `9.5` | `validation` / `train` | **YES** |
| 5 | `fma_small::075399` | `mtg_jamendo::track_0868293` | Kellee Maize — *Eleven 11* | `224.0` / `238.2` | `14.2` | `validation` / `train` | **YES** |
| 6 | `fma_small::056802` | `mtg_jamendo::track_1110021` | Podington Bear — *Falcon Hood* | `331.0` / `326.2` | `4.8` | `train` / `validation` | **YES** |
| 7 | `fma_small::081660` | `mtg_jamendo::track_1110721` | Podington Bear — *Swollen Cloud* | `215.0` / `202.5` | `12.5` | `train` / `validation` | **YES** |
| 8 | `fma_small::056805` | `mtg_jamendo::track_1111952` | Podington Bear — *Origami* | `201.0` / `196.0` | `5.0` | `train` / `validation` | **YES** |
| 9 | `fma_small::081782` | `mtg_jamendo::track_1111986` | Podington Bear — *Love Sprouts* | `250.0` / `254.4` | `4.4` | `train` / `validation` | **YES** |
| 10 | `fma_small::055711` | `mtg_jamendo::track_1286243` | et_ — *Tarmac* | `229.0` / `221.9` | `7.1` | `train` / `train` | No |

### 2.4 All `8` `Not duplicate` Pairs (`19.5s – 310.8s` Major Duration Mismatch)

| # | `track_id_a` | `track_id_b` | Artist — Title | Dur A / B (`s`) | Diff (`s`) | Upstream Split A / B | Crossing? |
|---:|---|---|---|---:|---:|---|:---:|
| 1 | `fma_small::092546` | `mtg_jamendo::track_1017998` | Aerologic — *Electronaut* | `361.0` / `391.2` | `30.2` | `train` / `train` | No |
| 2 | `fma_small::075749` | `mtg_jamendo::track_1138769` | Kellee Maize — *Raja* | `203.0` / `179.4` | `23.6` | `validation` / `train` | **YES** |
| 3 | `fma_small::075754` | `mtg_jamendo::track_1138771` | Kellee Maize — *Struggle* | `274.0` / `252.0` | `22.0` | `validation` / `train` | **YES** |
| 4 | `fma_small::075751` | `mtg_jamendo::track_1138773` | Kellee Maize — *Hawk* | `66.0` / `359.4` | `293.4` | `validation` / `train` | **YES** |
| 5 | `fma_small::075748` | `mtg_jamendo::track_1138775` | Kellee Maize — *Yesterday* | `179.0` / `202.9` | `23.9` | `validation` / `train` | **YES** |
| 6 | `fma_small::075752` | `mtg_jamendo::track_1138777` | Kellee Maize — *Internal Trouble* | `359.0` / `48.2` | `310.8` | `validation` / `train` | **YES** |
| 7 | `fma_small::075750` | `mtg_jamendo::track_1138779` | Kellee Maize — *Please Remember* | `252.0` / `66.0` | `186.0` | `validation` / `train` | **YES** |
| 8 | `fma_small::055717` | `mtg_jamendo::track_1286240` | et_ — *The Agency Of Missing Hearts* | `241.0` / `221.5` | `19.5` | `train` / `train` | No |

> **Forensic Observation on Rows 2–7 (`Kellee Maize`):** Notice that `fma_small` durations (`179s` *Yesterday*, `203s` *Raja*, `252s` *Please Remember*, `359s` *Internal Trouble*, `66s` *Hawk*) closely resemble shifted/permuted durations of the adjacent tracks on the same MTG-Jamendo release (`179.4s` *Raja*, `202.9s` *Yesterday*, `252.0s` *Struggle*, `359.4s` *Hawk*, `66.0s` *Please Remember*). This strongly suggests an upstream album tracklist/ID shift or alternate edit rather than unrelated songs — underscoring why **acoustic fingerprints or audio SHA-256 verification** is essential once audio arrives.

---

## 3. Split Boundary Crossings and License Conflicts Across Linked Twins

### 3.1 Upstream Split Boundary Crossings (`100` out of `171` FMA↔MTG pairs)
In `unified_split_assignments.parquet`, all non-GTZAN records sit safely in `unassigned_audio_missing` (`0` active crossings). However, comparing upstream official splits reveals **`100` split crossings** (`88` `Likely duplicate`, `6` `Uncertain`, `6` `Not duplicate`):
- `fma_small:train` vs `mtg_jamendo:validation`: **`45`** pairs
- `fma_small:validation` vs `mtg_jamendo:train`: **`32`** pairs
- `fma_small:train` vs `mtg_jamendo:test`: **`17`** pairs
- `fma_small:test` vs `mtg_jamendo:train`: **`4`** pairs
- `fma_small:validation` vs `mtg_jamendo:test`: **`2`** pairs

**Implication:** Directly merging FMA Small and MTG-Jamendo using their published upstream splits would inject **`94` likely/uncertain duplicate pairs** (`19` crossing directly into/out of `test`!) across train/val/test boundaries.

### 3.2 License Conflicts Across Linked Twins (`83 / 224` Pairs)
Naively retaining both entries across repositories without propagating the **strictest license constraint** creates compliance hazards:
- **`12` `Likely duplicate` FMA↔MTG pairs disagree on No-Derivatives (`EXCLUDED_ND`)**: `8` (`FMA ELIGIBLE_PERMISSIVE` vs `MTG EXCLUDED_ND`), `2` (`FMA ELIGIBLE_NC_SA` vs `MTG EXCLUDED_ND`), `1` (`FMA EXCLUDED_ND` vs `MTG ELIGIBLE_PERMISSIVE`), `1` (`FMA EXCLUDED_ND` vs `MTG ELIGIBLE_NC_SA`).
- **`52` `Likely duplicate` pairs link an `ELIGIBLE_*` FMA/MTG track to `magnatagatune RIGHTS_CONFLICT_HOLD`** (`3` FMA↔MTT, `49` MTG↔MTT).
- **`13` `Likely duplicate` FMA↔MTG pairs disagree on `NC/SA` (`ELIGIBLE_PERMISSIVE` vs `ELIGIBLE_NC_SA`)** (`12` + `1`), plus `6` `Not duplicate` pairs.
- No automatic deletions were performed; `src/validation/phase13_scientific_audit.py` now classifies every pair cleanly, tracks `audio_identity_proven=False`, and computes conservative `strictest_license_status`.
