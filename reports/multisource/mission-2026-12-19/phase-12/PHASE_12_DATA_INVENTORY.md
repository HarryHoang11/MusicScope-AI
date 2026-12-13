# PHASE 12A — REAL DATA INVENTORY & SOURCE AUDIT REPORT

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Audit Date:** `2026-12-13`
- **Git Preflight State:**
  - Active Branch: `phase-8-accuracy-reliability`
  - Template Expected Pre-Phase-11 Commit: `73f7ac27ff444595f909bdb3351f3645da25230a` (`update` by `HarryHoang11`, `Sat Dec 5 17:20:59 2026 +0700` — parent commit containing FMA metadata CSVs)
  - Actual Verified `HEAD`: `5f2dbd6f0534e3f2de04549f65d79ade57fbccb8` (`Continue` by `HarryHoang11`, `Sun Dec 13 18:25:49 2026 +0700`)
  - Protected Assets Verified Intact: `dist/MusicScope_AI_Complete.zip` (`1,500,082` B, SHA-256 `f8606672...`), `dist/MusicScope_AI_SHA256.txt` (`94` B, SHA-256 `9cfbbff...`), `models/experiments/gtzan_v2/model_bundle.joblib` (`36,730,761` B, SHA-256 `061eaff4...`)
  - Remote Check (`git ls-remote`): Offline/blocked by local Schannel untrusted root (`SEC_E_UNTRUSTED_ROOT`, `0x80090325`)
  - Disk Free Space on `D:`: `45,222,400,000` bytes (`~42.12 GiB`) free (`174,380,867,584` B used)

---

## 1. Local Directory Storage Footprint Summary (`data/`)

| Directory | Files Present | Total Size (`MB`) | Verified Local Audio Files? | Notes |
|---|---:|---:|:---:|---|
| `data/backup/` | `2,030` | `4,111.76` | **GTZAN only (`1,000` `.wav` + `genres.tar.gz`)** | Contains `gtzan/` (`2,432.39 MB`), `fma/` (`1,650.44 MB`), `magnatagatune/` (`28.73 MB`) |
| `data/raw/` | `34` | `76.82` | **No (`0` `.mp3`/`.wav`)** | Official MTG-Jamendo metadata TSVs (`cafd8e20c2`) + `raw/audio/.gitkeep` |
| `data/processed/` | `28` | `27.87` | N/A (caches/manifests) | GTZAN v1/v2 caches (`cache_v2`), GTZAN v2 splits/migration, prior `fma_small` audit |
| `data/manifests/` | `11` | `22.10` | No | License audit (`audio_licenses.csv` 16.2 MB), exclusions, dataset manifests |
| `data/metadata/` | `1` | `2.73` | No | `metadata_catalog.parquet` (`2,860,556` B, `55,609` MTG tracks) |
| `data/synthetic/` | `1` | `0.18` | No | `synthetic_audio_features.parquet` (`240` rows × `71` cols, strictly isolated) |
| `data/splits/` | `2` | `0.02` | No | `split_audit.json` + `.gitkeep` |
| `data/interim/` | `1` | `0.00` | No (`.gitkeep` only) | MTG Pilot `raw_30s_audio-10.tar` absent |
| `data/external/` | `—` | `—` | Directory does not exist | Checked cleanly |

Repo-wide search across `D:\CSA\MusicScope AI` (excluding `.venv` & `data/backup/gtzan`) confirmed **`0` other audio files** (`OTHER_AUDIO_IN_REPO = []`).

---

## 2. Dataset-by-Dataset Real Inventory

| Attribute | GTZAN (`Backup Priority 2`) | FMA (`fma_small` + Full Metadata) | MagnaTagATune (`Backup Priority 1`) | MTG-Jamendo (`Primary`) |
|---|---|---|---|---|
| **Local Path** | `data/backup/gtzan/` | `data/backup/fma/` | `data/backup/magnatagatune/` | `data/raw/metadata/`, `data/metadata/` |
| **Total Files / Disk Size** | `1,004` real + `1,012` macOS `._*` sidecars (`2,432.39 MB`, incl. `1.226 GB` `genres.tar.gz`) | `12` real files, `0` sidecars (`1,650.44 MB`, incl. `358.41 MB` `fma_metadata.zip`) | `2` TSV files, `0` sidecars (`28.73 MB`) | `34` files (`76.82 MB`) + `metadata_catalog.parquet` (`2.73 MB`) |
| **Audio Readable / Corrupt** | **`999` readable** / **`1` corrupt** (`jazz.00054.wav`) / **`13` SHA duplicates** / **`2` label conflict** (`984` clean) | **`0` readable** / `0` corrupt (**`0` MP3 files on disk**; `fma_small.zip` absent; `fma_metadata.zip` verified CSVs only) | **`0` readable** / `0` corrupt (**`0` MP3 files on disk**) | **`0` readable** / `0` corrupt (`raw_30s_audio-10.tar` absent) |
| **Metadata Records** | `1,000` (`984` clean eligible) | `tracks.csv`: **`106,574`** (`8,000` `small` / `17,000` `medium` / `81,574` `large`); `raw_tracks.csv`: **`109,727`** (`106,574` × `518` precomputed features in `features.csv`, `0` NaN) | `annotations_final.csv`: **`25,863`** clips (`21,642` tagged / `4,221` untagged); `clip_info_final.csv`: **`31,382`** rows | **`55,609`** tracks (`36,664` CC Non-ND eligible w/ tags; `18,945` excluded; `349` Pilot candidates) |
| **License Evidence** | `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` (Tzanetakis ISMIR 2001, `INTERNAL_POC_ONLY`, no open redistribution license) | `TRACK_LEVEL_CC` + `CC BY 4.0` metadata (`114` distinct licenses in `tracks.csv`, `115` in `raw_tracks.csv`, `63` variants in `small`); `echonest.csv` banned (Spotify) | `RESEARCH_ONLY_ATTRIBUTION` (Magnatune / Law et al. ISMIR 2009; `HOLD` pending audio & rights clearance) | Track-level CC (`CC BY-NC-SA` `21,358`, `BY-NC-ND` `15,566`, `BY-SA` `9,918`, `BY-ND` `3,293`, `BY` `3,115`, `BY-NC` `2,273`, `Other` `86`) |
| **Artist ID Availability** | Unavailable upstream (`artist_id=None`, `artist_disjoint_verified=False`) | **Yes** (`0` missing `artist_id` in both `tracks.csv` `small` and `raw_tracks.csv`) | Partial (`270` artist name strings in `clip_info_final.csv`; **no numeric upstream `artist_id`**) | **Yes** (`3,565` distinct upstream `artist_id`, `0` missing in catalog) |
| **Track ID Availability** | Filename track IDs (`blues.00000` .. `rock.00099`) | Integer track IDs (`0` duplicate `track_id` in `tracks.csv`, `raw_tracks.csv`, `features.csv`) | `clip_id` integer IDs (`25,863` annotation rows) | `track_id` strings (`55,609` unique tracks) |
| **Genre / Tag Taxonomy** | `gtzan_10_genres` (single-label `10` classes) | `fma_small_8_top_genres` (balanced `8 × 1,000 = 8,000`) + full multi-genre tags (`genres.csv`) | `magnatagatune_188_tags` (`188` binary tag columns) | `mtg_jamendo_87_genres` / `95` tags (`394` tracks missing genre tag) |
| **Pre-Phase-12 Migration Status** | **Migrated & Verified (`INTERNAL_POC_ONLY`)** | Partial (`fma_small` 8,000 audited via non-chunked `tracks.csv` read; full `106,574` / `raw_tracks.csv` / `features.csv` unmigrated) | Adapter-only (**not yet migrated to Canonical Schema v2**) | Legacy Parquet (`data/metadata/metadata_catalog.parquet`, **not yet migrated to Canonical Schema v2**) |

---

## 3. FMA Metadata Checksums Verified (`data/backup/fma/metadata/fma_metadata/checksums`)

All `6` key inspected CSVs matched official upstream SHA-1 hashes **100% (`matches_checksums = True`)**:

| Filename | Size (Bytes) | Official SHA-1 Match | Verified SHA-256 |
|---|---:|:---:|---|
| `raw_tracks.csv` | `122,246,181` | `True` (`2d78c45e...`) | `b025dc407ed663c10a0e3fd03b7b98154674bab043dff3ed8883f255010f7147` |
| `tracks.csv` | `260,414,445` | `True` (`e65cfe18...`) | `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b` |
| `features.csv` | `951,117,185` | `True` (`b7f23390...`) | `a035d04941e15fc3240aadd6880c519471d218329bbfe0e82c17553ba50e9e16` |
| `genres.csv` | `3,922` | `True` (`d2f3a75b...`) | `cbd1d1b8f8922b2164f22ca0eacab23fe7107a283586026cf74dbc259b471da2` |
| `raw_artists.csv` | `14,044,281` | `True` (`4dc5d575...`) | `22d8d959729777cd6750975b9ea1494e65e59a8fcbde2ce1dcc94638e92dc8ad` |
| `raw_albums.csv` | `24,144,296` | `True` (`784833f7...`) | `39f2eb5ba6e5a829c33bffaa69854e39f4a20f950e94362d7e76b728f8ba5fbf` |

*(Spotify/EchoNest prohibition strictly preserved: `echonest.csv` and `raw_echonest.csv` remain excluded from active ingestion and modeling.)*
