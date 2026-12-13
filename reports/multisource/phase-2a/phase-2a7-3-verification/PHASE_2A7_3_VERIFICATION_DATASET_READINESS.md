# Phase 2A.7.3 Verification — Dataset Readiness Assessment (GTZAN, FMA Small, MagnaTagATune)

**Audit Mode:** Strictly Read-Only Independent Verification (Zero downloads, zero external endpoint requests)  

---

## 1. Comparative Verification Matrix

| Verification Dimension | GTZAN (`gtzan`) | FMA Small (`fma_small`) | MagnaTagATune (`magnatagatune`) |
|---|---|---|---|
| **Local Metadata Availability** | Verified via folder structure (`10` genres) + `data/backup/gtzan/raw/genres.tar.gz` (`1,226,192,050` B, SHA-256 `b28cc067...`, MD5 `4c13f740...` matching expected) | Verified (`tracks.csv` `260,414,445` B + `fma_metadata.zip` `358,412,441` B, SHA-1 `f0df49ff...` matched official SHA-1) | Verified (`annotations_final.csv` `21,517,373` B, `99b94e95...`; `clip_info_final.csv` `8,608,397` B, `cb6108a1...`) |
| **Local Audio Availability** | **YES:** `1,000` `.wav` files discovered (`1,000` macOS `._*` AppleDouble sidecars excluded) | **NO (`0` `.mp3` files on disk)** (`fma_small.zip` ~7.15 GiB absent) | **NO (`0` `.mp3` files on disk)** (`mp3.zip.001..003` ~2.77 GiB absent) |
| **Safe On-Disk Audio Integrity** | Directly probed `1,000` WAVs via `soundfile.info` & SHA-256: **`999` PASS** (`22,050 Hz`, `29.932s–30.6489s`); **`1` FAIL** (`jazz/jazz.00054.wav`, `LibsndfileError(149)`) | **NOT VERIFIED** (audio absent locally) | **NOT VERIFIED** (audio absent locally) |
| **Label & Genre Mapping** | Single-label `gtzan_10_genres` (`100`/genre except `jazz=99`) | Single-label `fma_small_8_top_genres` (`1,000`/genre across `8` genres raw; `351–811` per genre post-ND filter) | Multi-label `magnatagatune_188_tags`: `25,863` clips -> `21,642` clean (`4,221` zero-tag excluded) |
| **Artist Identifiers & Grouping** | **ABSENT (`artist_id = ""`, `None`)** — artist-grouped split impossible | **PRESENT (`2,309` unique artists)** — official `set.split` verified **`0` overlap across all 3 split pairs** (`train/val/test`) | **PRESENT (`230` unique clean artists, `0` missing)** — `GroupShuffleSplit` achieves **`0` overlap across all 3 pairs**, correcting MIRG `45`-artist folder leak |
| **Duplicates & Leakage Risk** | **HIGH / VERIFIED DEFECTS:** `14` exact-SHA duplicate pairs (`28` files): `7` pairs cross adapter splits (`disco.00098/00099`, `hiphop.00076/00078`, `hiphop.00039/00045`, `metal.00044/00065`, `metal.00045/00066`, `pop.00054/00060`, `reggae.00081/00082`) & `1` cross-label conflict (`metal.00058` == `rock.00016`) + non-identical Sturm (2013) artist/segment repeats | Low ID leakage risk (`0` artist/track overlap both raw `8,000` and Non-ND `5,191`); audio-byte SHA duplicate check **unverified** until audio downloaded | Standard folder split leaks `45` artists (fixed in adapter); audio SHA duplicate check & closed-set `top_k` split survival **unverified** until audio downloaded |
| **Feature Compatibility (`librosa_v1_65f`)** | **EXACT MATCH:** Native `22,050 Hz` matches extractor `SAMPLE_RATE_HZ=22050`; cache populated (`(999, 85)` Parquet + `999` `(64,128)` Mel, `0` NaNs) | Compatible (`44.1 kHz -> 22.05 kHz` downsampling cleanly); zero cache on disk yet | **CAVEAT (`16 kHz` native):** Upsampling `16 kHz -> 22.05 kHz` leaves bins `8–11.025 kHz` empty; never mix/compare spectral features |
| **Adapter Completeness** | `GTZANAdapter` loads & discovers clean tracks, **but splits BEFORE SHA deduplication** | `FMAAdapter` parses splits & metadata cleanly, **but lacks ND license filter and full 3-pair overlap/SHA audit** | `MagnaTagATuneAdapter` implements tag thresholding & `GroupShuffleSplit`; **untested on real local MP3s** |
| **License & Redistribution Status** | **`RESEARCH_ONLY_UNCLEAR_COPYRIGHT` (NOT LICENSE-CLEARED / NON-REDISTRIBUTABLE)** | Metadata `CC BY 4.0`; track-level CC audit proved **`2,786` ND + `23` Art Libre/Unknown/Sampling+/Music Sharing (`2,809` excluded) vs `5,191` Non-ND CC/CC0/PD (`ELIGIBLE`)** | **`HOLD / CONFLICTS UNRESOLVED`** (research-only attribution vs local CC BY-NC-SA doc conflict & artist-count discrepancy) |
| **Supports Actual ML Training?** | **YES — ONLY as Internal Technical Pipeline POC** (with split dedup fix & mandatory non-artist-disjoint / copyright caveats) | **NOT YET ON DISK** (metadata ready; requires downloading ~7.15 GiB audio + adding ND license filter before real training) | **NO / HOLD** (audio missing + unresolved rights & bandwidth caveats) |

---

## 2. Detailed Dataset-Specific Audit Evidence

### 2.1 GTZAN (`gtzan`)
- **What actually works:** All `999` readable `.wav` files (`min_dur = 29.932s`, `max_dur = 30.6489s`, `100%` `22,050 Hz`), [failed_tracks.csv](file:///D:/CSA/MusicScope%20AI/data/processed/cache/gtzan/failed_tracks.csv) (`jazz.00054.wav`), [features.parquet](file:///D:/CSA/MusicScope%20AI/data/processed/cache/gtzan/features.parquet) (`5b0e6536...`), and `models/experiments/gtzan/` (`LinearSVC_Calibrated` `val_macro_f1 = 0.7268`, `test_macro_f1 = 0.6898`, `test_accuracy = 0.7047`) are verified real artifacts.
- **Why GTZAN is NOT legally cleared or artist-generalizable:**
  1. Missing formal open-source redistribution license (`RESEARCH_ONLY_UNCLEAR_COPYRIGHT`): MUST NOT be promoted into `models/trained/` as an open production asset or redistributed in release archives.
  2. Complete absence of `artist_id` + `14` exact-byte duplicate SHA-256 pairs (`7` crossing `GTZANAdapter` splits!) + non-identical same-artist/recording segments (Sturm 2013): even after `run_dataset_benchmark()` strips `15` rows (`999 -> 984`), unknown same-artist tracks remain across splits.

### 2.2 FMA Small (`fma_small`)
- **Verified metadata strength:** Read-only verification across all `8,000` `"small"` tracks confirmed `train=6,400`, `validation=800`, `test=800` with **`0` artist overlaps and `0` track overlaps across all 3 pairs (`train∩val`, `train∩test`, `val∩test`)**.
- **Newly quantified ND license constraint (`2,809` restricted / `5,191` Non-ND CC):**
  Applying MusicScope AI's own conservative Creative Commons policy (`src/ingestion/licenses.py` standard excluding `NoDerivatives`, `Art Libre`, unknown/custom licenses) yields **`5,191` Non-ND CC/CC0/Public Domain tracks** (`train=4,142`, `validation=579`, `test=470`) with **`0` train∩test artist overlap** and all `8` classes preserved:
  - `Electronic`: `647` train / `80` val / `84` test (`811`)
  - `Experimental`: `607` train / `82` val / `61` test (`750`)
  - `Folk`: `423` train / `54` val / `89` test (`566`)
  - `Hip-Hop`: `525` train / `93` val / `61` test (`679`)
  - `Instrumental`: **`662` train / `93` val / `19` test (`774`)** *(severe test-split skewness after ND exclusion!)*
  - `International`: `256` train / `46` val / `49` test (`351`)
  - `Pop`: `531` train / `78` val / `44` test (`653`)
  - `Rock`: `491` train / `53` val / `63` test (`607`)
- **Blocker:** `0` local `.mp3` files on disk (`fma_small.zip` missing) + `FMAAdapter` lacks this ND filter (`Phase 2B` work).

### 2.3 MagnaTagATune (`magnatagatune`)
- **Verified metadata:** `annotations_final.csv` & `clip_info_final.csv` checksums match expected MIRG SHA-256 digests (`25,863` rows total, `21,642` clean tagged rows across `188` tags and `230` artists, `0` cross-split overlaps under `GroupShuffleSplit`).
- **Blockers:** `0` local `.mp3` files on disk, `16,000 Hz` sample-rate mismatch against `22,050 Hz` extractor, `4,221` untagged clips, and unresolved rights / artist-count discrepancies (`HOLD`).
