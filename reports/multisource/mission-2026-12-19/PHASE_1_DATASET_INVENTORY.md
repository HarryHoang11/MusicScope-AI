# Phase 1 — Live Dataset Inventory & Integrity Audit

**Audit Date:** `2026-12-13`  
**Method:** Direct Python verification across disk trees, metadata archives, and full SoundFile + Librosa + SHA-256 audio decoding (`validate_audio_file()`).

---

## 1. Cross-Dataset Real Filesystem Inventory

| Dataset | Role / Prior Disposition | Metadata Status | Local Audio Files | Audio Decoded (`PASS` / Corrupt) | Unique Audio SHA-256 | Current Local Decision Basis |
|---|---|---|---:|---|---:|---|
| **GTZAN** | `INTERNAL_POC_ONLY` | Directory-based (`10` genres) | **`1,000` WAV** (+ `1,012` macOS sidecars excluded) | **`999` PASS** (`22,050 Hz` mono, `29.93s–30.65s`) / **`1` CORRUPT** (`genres/jazz/jazz.00054.wav`) | **`985`** (`14` duplicate pairs = `28` tracks: `13` same-genre pairs, `1` cross-label conflict) | **Usable (`984` clean unique tracks after dedup & conflict quarantine)** |
| **FMA Small** | `CONDITIONAL_RESEARCH_CANDIDATE` | Present (`fma_metadata.zip` `358,412,441` B, `tracks.csv` SHA-256 `f73260fd...`, `8,000` small rows, `2,309` artists) | **`0` MP3** (`fma_small.zip` absent) | Not executable (`0` local MP3s) | N/A (`0` audio bytes) | **METADATA_ONLY (Blocked for training until `fma_small.zip` acquired)** |
| **MagnaTagATune** | `HOLD` | Present (`annotations_final.csv` `25,863` rows / `21,642` tagged; `clip_info_final.csv` `270` raw artists / `230` tagged) | **`0` MP3** | Not executable (`0` local MP3s) | N/A (`0` audio bytes) | **HOLD (License & artist-count unresolved + zero audio)** |
| **MTG-Jamendo** | `HISTORICAL_REFERENCE_ONLY` | Present (`metadata_catalog.parquet` `55,609` rows, `3,565` artists, `36,664` eligible, `36,367` genre-tagged) | **`0` MP3** | Blocked (`audio_status=BLOCKED`) | N/A (`0` audio bytes) | **HISTORICAL_REFERENCE_ONLY (Preserve read-only)** |

---

## 2. Live GTZAN Re-Inventory Details (`data/backup/gtzan/genres/`)

- **Discovered Tree:** `2,012` filesystem entries inside `data/backup/gtzan/genres/`: `1,012` macOS sidecars/hidden files (`._*`, `.DS_Store`) cleanly ignored; **`1,000`** `.wav` audio candidates enumerated (`100` per genre across `10` classes). Note `raw/genres.tar.gz` is absent locally, while `archive_checksum_cache.json` records historical archive metadata (`SHA-256 b28cc067...`).
- **Corrupted File (`1`):** `genres/jazz/jazz.00054.wav` failed `FAIL_SOUNDFILE_DECODE` (`LibsndfileError`).
- **Exact Byte-SHA Duplicate Pairs (`14` pairs / `28` tracks, yielding `985` unique SHA-256 digests across `999` decoded WAVs):**
  - **Conflicting-Label Duplicate Pair (`1` pair = `2` tracks quarantined):** `56e2b93b263a...` (`metal.00058.wav` vs `rock.00016.wav`). Neither label can be proven authoritative; both tracks are quarantined (`CONFLICTING_LABEL_SHA`).
  - **Same-Genre Exact Duplicates (`13` pairs -> `13` canonical retained + `13` rejected `EXACT_SHA_DUPLICATE`):** `metal` (`7` pairs), `pop` (`2` pairs), `hiphop` (`2` pairs), `disco` (`1` pair), `reggae` (`1` pair).
- **Clean Eligible Population After Layer-1 Deduplication:** `1,000 - 1 (corrupt) - 2 (conflicting) - 13 (duplicate copies) = 984` tracks (`blues=100, classical=100, country=100, disco=99, hiphop=98, jazz=99, metal=92, pop=98, reggae=99, rock=99`).
- **Missing Metadata / Limitations:** Zero upstream `artist_id` and zero `album_id` (`artist_id=None`, `provenance_status="PARTIAL_MISSING_ARTIST_ID"`). Same-artist/near-duplicate recording overlap cannot be prevented by artist metadata (Sturm, 2013 caveat).
