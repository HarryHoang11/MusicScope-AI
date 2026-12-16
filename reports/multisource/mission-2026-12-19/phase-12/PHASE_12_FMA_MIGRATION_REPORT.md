# PHASE 12B — FMA CHUNKED METADATA MIGRATION REPORT

- **Project:** MusicScope AI
- **Implementation Module:** [`src/data/fma_migration.py`](file:///D:/CSA/MusicScope%20AI/src/data/fma_migration.py) (`migrate_fma_metadata_chunked_v2`)
- **Source Directory:** `data/backup/fma/metadata/fma_metadata/` (source CSVs read-only and preserved untouched)
- **Chunked Execution Telemetry (`task-4981`):** `30.27 s` end-to-end (`tracks_chunksize=20000`, `features_chunksize=5000`)

---

## 1. Source Integrity Verification (Size, SHA-1, SHA-256, Format)

Every inspected file matched upstream `checksums` SHA-1 **100%**, UTF-8 encoded, comma-delimited (`,`):

| File | Size (Bytes) | Official SHA-1 Match | Verified SHA-256 | Ingestion Role |
|---|---:|:---:|---|---|
| `raw_tracks.csv` | `122,246,181` | **True** | `b025dc407ed663c10a0e3fd03b7b98154674bab043dff3ed8883f255010f7147` | Streamed (`20k` chunks) for `license_parent_id`, URLs, raw-only exclusion |
| `tracks.csv` | `260,414,445` | **True** | `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b` | Streamed (`20k` chunks, MultiIndex header) for canonical & full FMA parquet |
| `features.csv` | `951,117,185` | **True** | `a035d04941e15fc3240aadd6880c519471d218329bbfe0e82c17553ba50e9e16` | Streamed (`5k` chunks) -> validated all `106,574 × 518`; exported `fma_small` subset |
| `genres.csv` | `3,922` | **True** | `cbd1d1b8f8922b2164f22ca0eacab23fe7107a283586026cf74dbc259b471da2` | Taxonomy hierarchy cross-check (`genre_id -> top_level`) |
| `raw_artists.csv` | `14,044,281` | **True** | `22d8d959729777cd6750975b9ea1494e65e59a8fcbde2ce1dcc94638e92dc8ad` | Integrity-verified auxiliary archive |
| `raw_albums.csv` | `24,144,296` | **True** | `39f2eb5ba6e5a829c33bffaa69854e39f4a20f950e94362d7e76b728f8ba5fbf` | Integrity-verified auxiliary archive |
| `echonest.csv` / `raw_echonest.csv` | — | Ignored | **EXPLICITLY EXCLUDED** | `PROHIBITED_SPOTIFY_DERIVED_POLICY` |

---

## 2. Chunked Reconciliation, Anomalies & Deduplication

- **`raw_tracks.csv`:** `109,727` rows read, `109,727` unique `track_id`s (`0` duplicate IDs, `0` missing `artist_id`).
- **`tracks.csv`:** `106,574` rows read (`large=81,574`, `medium=17,000`, `small=8,000`), `106,574` unique `track_id`s (`0` duplicates).
- **Raw vs Curated Delta:** **`3,153`** `track_id`s present in `raw_tracks.csv` but absent from curated `tracks.csv` exported separately to `fma_raw_only_records.parquet` (`117,092` B).
- **Quality & Consistency Audit (`fma_quality_anomalies.parquet`):**
  - `artist_id` mismatches (`raw_tracks` vs `tracks`): **`0`**
  - Invalid durations (`<= 0` or NaN): **`16`** (all in `large`, `0` in `small`; set to `None` cleanly with `INVALID_DURATION` flag, never fabricated)
  - Missing licenses: **`87`** (`5` in `small`, `19` in `medium`, `63` in `large`)
  - Missing `genre_top`: **`56,976`** (in `medium`/`large`; **`0`** in `fma_small`)
  - Conflicting genre labels (`genre_top` top-level ID missing from `genres_all`): **`0`**
- **Precomputed Feature Stream (`features.csv`):** `106,574` rows × `518` cols validated (`0` duplicates, `0` NaN cells, `100%` match with `tracks.csv`, `8,000/8,000` match with `fma_small`), while keeping `audio_available = False` (`AUDIO_NOT_AVAILABLE`).

---

## 3. FMA License Classification Summary (`fma_license_breakdown.csv`)

| Policy Bucket | Schema v2 `license_status` | Full FMA (`106,574`) | FMA Small (`8,000`) | Audio Redistributable? |
|---|---|---:|---:|:---:|
| `non_commercial_only` | `ELIGIBLE_NC_SA` | `51,825` | `3,814` | No (`AUDIO_NOT_AVAILABLE`, non-commercial) |
| `no_derivatives` | `EXCLUDED_ND` | `42,849` | `2,790` | No (`EXCLUDED_ND`) |
| `clearly_eligible` | `ELIGIBLE_PERMISSIVE` | `11,154` | `1,374` | Pending local audio & attribution (`AUDIO_NOT_AVAILABLE`) |
| `unknown` | `EXCLUDED_UNKNOWN_OR_OTHER` | `610` | `0` | No |
| `missing` | `EXCLUDED_UNKNOWN_OR_OTHER` | `87` | `5` | No |
| `conditionally_eligible` | `EXCLUDED_UNKNOWN_OR_OTHER` | `49` | `17` | No (`Art Libre`, `Sampling Plus`, etc.) |
| **Audio-Verified Eligible (`is_eligible=True`)** | **All** | **`0`** | **`0`** | **`AUDIO_NOT_AVAILABLE` locally** |

---

## 4. Persisted Parquet / Manifest Artifacts

| Output Artifact | Size (Bytes) | Verified SHA-256 | Notes |
|---|---:|---|---|
| `data/processed/migration/fma/fma_full_metadata.parquet` | `5,165,532` | `6c62c5289ede857cdb18a3a896ae741d27f90f03ace6a069d107c74b6f89165f` | `106,574` mapped tracks (~`4.93 MB`) |
| `data/processed/migration/fma/fma_raw_only_records.parquet` | `117,092` | `ed0d1f2943b218f9399d28dd3cebfebc97707e319b3fbe6fbb4a4e9e000b66e4` | `3,153` excluded raw-only records |
| `data/processed/migration/fma/fma_quality_anomalies.parquet` | `3,480` | `1fa2ba9ff8f1edd19177fc51bbe5d19eca85ed64b92f632732f9e4ec1bb4b396` | `103` explicit anomaly records (`87` missing lic + `16` bad dur) |
| `data/processed/migration/fma_small/canonical_tracks.parquet` | `245,166` | `03797c435ed33844a2fb614c2f1ad9d5c6eaa39d1465ba7ff28cff914187aad6` | `8,000` Canonical Schema v2 records (`valid=True`, `0` errors) |
| `data/processed/migration/fma_small/precomputed_features.parquet` | `21,708,559` | `d516d0de8d34512b0e6eb5d68f09bc5784287e8b56cc8da87c2c30458f4c8391` | `8,000 × 520` (`float32`, `audio_verified=False`) |
