# PHASE 13 — AUDIO ACQUISITION READINESS & EXECUTION PLAN

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Verified Local Disk Capacity on `D:`:** `45,163,180,032` bytes (**`~42.06 GiB` free**) / `174,440,087,552` bytes used *(minimum `10.0 GiB` OS/swap safety headroom required at every step)*
- **Current Acquisition State:** `0` non-GTZAN local audio files (`89,472` records have `audio_status="MISSING"`). Zero multi-GB archives were downloaded or extracted in Phase 13.

---

## 1. Storage & Bandwidth Feasibility Matrix

| Priority | Dataset | Archive(s) Needed | Official Download Size | Peak Staging Size (dl + extract) | Steady-State After Archive Cleanup | Verified Remaining Free Space on `D:` (`42.06 GiB` start) | Official Integrity Mechanism |
|---|---|---|---:|---:|---:|---:|---|
| **Step 1 (Primary Multi-Class Audio)** | **FMA Small** (`8,000` × 30s MP3, `8` balanced genres) | `fma_small.zip` (`https://os.unil.cloud.switch.ch/fma/fma_small.zip`) | **`~7.15 GiB`** (`~7.68 GB`) | **`~14.5 GiB`** | **`~7.30 GiB`** *(delete `.zip` after SHA-1 + unzip verify)* | **`~27.6 GiB`** peak / **`~34.76 GiB`** steady | Official SHA-1 **`ade154f733639d52e35e32f5593efe5be76c6d70`** (plus per-file `soundfile`/`audioread` decode audit) |
| **Step 2 (Secondary Multi-Label Audio)** | **MagnaTagATune** (`25,863` × 29s MP3, `188` tags; subject to rights review completion) | `mp3.zip.001`, `.002`, `.003` (`https://mirg.city.ac.uk/datasets/magnatagatune/`) | **`~2.77 GiB`** | **`~5.8 GiB`** | **`~3.03 GiB`** *(delete split zips + `mp3.zip` after unpack)* | **`~28.9 GiB`** peak after Step 1 / **`~31.7 GiB`** steady after Steps 1+2 | Per-part MD5/size check + zip CRC test + track ID / `clip_info_final.csv` path verification |
| **Hold / Conditional** | **MTG-Jamendo** (`55,609` tracks; `raw_30s_audio-10.tar` / partial Subset) | Official Jamendo download / `download.py --dataset raw_30s --type audio` | **`508 GB`** full *(prohibitive)* / selective shards | > `500 GiB` full | **Cannot fit full on `D:`** | **Blocks full acquisition** (`HTTP 403/404` on direct archive paths + `42.06 GiB` disk ceiling) | `sha256sum` against official MTG manifest `cafd8e20c2` |
| **Already Local** | **GTZAN** (`1,000` WAVs, `984` clean) | Already extracted + cached in `data/backup/gtzan/` & `cache_v2/` | N/A | N/A | **`2.43 GB`** (already counted in used space) | Baseline | Local SHA-256 cache (`46811375...`) |

---

## 2. Step-by-Step Execution Protocol (Sequential Acquisition, Zero Simultaneous Staging)

> **Owner Authorization Gate:** Multi-GB downloads (`> 1 GiB`) and license hold overrides (`MagnaTagATune`) require explicit owner confirmation before execution.

### Step 1 — Acquire & Verify FMA Small (`~7.15 GiB`)
1. Pre-flight free space check on `D:` (`>= 20 GiB` required before starting).
2. Download `fma_small.zip` to an untracked/gitignored scratch staging path (`data/backup/fma/raw/fma_small.zip`) with resumable HTTP transfer.
3. Verify SHA-1 digest equals official `ade154f733639d52e35e32f5593efe5be76c6d70`.
4. Extract to `data/backup/fma/fma_small/` preserving folder hierarchy (`000/000002.mp3` etc.); **immediately remove `fma_small.zip`** only after verifying extracted file count & SHA-1 to keep peak disk usage minimal (`~7.3 GiB` steady).
5. Run MusicScope audio decoder & checksum audit (`soundfile`/`librosa`), expecting the known `4` malformed/unreadable upstream FMA files (`099134`, `108925`, `133297`, `001486`) plus exclusions for `2,790` `EXCLUDED_ND` and `22` `EXCLUDED_UNKNOWN_OR_OTHER` tracks — yielding **`~5,184` clean, verified CC audio tracks** (computes genuine local `audio_sha256`!).
6. Re-run Phase 13 cross-source duplicate verification (`172` FMA↔MTG + `66` FMA internal collision keys) using real `audio_sha256` digests and rebuild decoupled `cache_v2/fma_small/acoustic/` (`257d` MusicScope extractor, NEVER mixed with `518d` precomputed CSV features).

### Step 2 — Acquire & Verify MagnaTagATune (`~2.77 GiB`) *(Pending Owner Rights Clearance for `RIGHTS_CONFLICT_HOLD`)*
1. Download `mp3.zip.001`, `.002`, `.003` sequentially (`~0.16–0.30 MB/s` upstream rate observed in prior audit -> budget ~2.5–5 hours with resume support).
2. Concatenate into temporary `mp3.zip`, test archive integrity (`unzip -t`), unpack into `data/backup/magnatagatune/mp3/`, and remove `.001..003` and `mp3.zip` once verified (`~3.03 GiB` steady).
3. Enforce folder/artist/recording grouping (avoiding the known `45`-artist leak if folders share artists, and blocking `4,221` untagged clips from supervised training).
4. Compute real `audio_sha256` digests and extract `257d` caches in `cache_v2/magnatagatune/acoustic/`.

### Step 3 — MTG-Jamendo Targeted / Pilot Resolution (Contingent)
1. Re-test official MTG-Jamendo distribution mirrors/torrents for subset shards (`raw_30s_audio` pilot subset within `<= 15 GiB` remaining budget) rather than the `508 GB` full corpus.
2. Only merge MTG-Jamendo into unified training splits via `propose_multisource_group_splits()` after real `audio_sha256` digests resolve all **`172` FMA↔MTG** and **`49` MTT↔MTG** duplicate pairs cleanly with conservative `strictest_license_status`.

### Step 4 — Pre-Training Verification Checklist After Audio Arrives
- Recompute unified Canonical Schema v2 with populated `audio_path`, `audio_sha256`, `audio_size_bytes`, `sample_rate`, `channels`, `audio_status`.
- Re-run `scan_all_pairwise_metadata_duplicates()` + exact `audio_sha256` dedup.
- Recompute connected-component leakage-safe splits (`0` cross-split SHAs, artists, or unresolved twins).
- Verify `evaluate_multisource_training_readiness()` transitions from `AUDIO_ACQUISITION_REQUIRED` before initiating any new model training.
