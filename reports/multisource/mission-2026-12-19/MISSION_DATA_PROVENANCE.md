# MusicScope AI — Mission Data Provenance Ledger

**Baseline Commit:** `phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`  
**Spotify Data Used:** `False`  
**Synthetic Mixing Prohibited:** `True`

---

## Verified Local Asset Snapshot (Phase 0 Start)

| Asset / Directory | Local Verified State (Phase 0) | Provenance & Policy Notes |
|---|---|---|
| `dist/MusicScope_AI_Complete.zip` | Present (`1,500,082` B), SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` | Immutable baseline snapshot. |
| `data/backup/gtzan/` | `2,016` files on disk (WAV audio + macOS `._*` sidecars + validation cache; full Phase 1 re-inventory pending) | `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`; no artist ID upstream; internal POC only. |
| `data/backup/fma/` | `12` metadata files (`fma_metadata.zip`, `tracks.csv`, etc.); zero audio archives/MP3s on disk | Audio absent (`fma_small.zip` not present locally). |
| `data/backup/magnatagatune/` | `2` CSV metadata files (`annotations_final.csv`, `clip_info_final.csv`); zero MP3s on disk | Formal Phase `2A` disposition: `HOLD`. |
| `data/raw/` & `data/metadata/metadata_catalog.parquet` | Historical MTG-Jamendo metadata (`55,609` rows); zero local audio MP3s (`audio_status=BLOCKED`) | Preserved read-only as `HISTORICAL_REFERENCE_ONLY`. |
| `data/synthetic/synthetic_audio_features.parquet` | Present (`184,665` B) | Demonstration-only synthetic table; strictly isolated from real ML evaluation. |

---

## Verified Phase 2–5 Migrated & Trained Artifacts

| Artifact Group | Path | Primary Hash / Fingerprint | Verified Counts & Policy |
|---|---|---|---|
| **GTZAN Canonical Migration** | [`data/processed/migration/gtzan/`](file:///d:/CSA/MusicScope%20AI/data/processed/migration/gtzan) | `dataset_manifest_sha256`: `468113754c692a2aaf46f62f7fabff0f8eb701613217a1c8a544dd1cbdcd76b8` | `1,000` WAVs -> `984` eligible / `13` rejected / `3` quarantined; `INTERNAL_POC_ONLY` |
| **FMA Small Meta Migration** | [`data/processed/migration/fma_small/`](file:///d:/CSA/MusicScope%20AI/data/processed/migration/fma_small) | `dataset_manifest_sha256`: `03797c435ed33844a2fb614c2f1ad9d5c6eaa39d1465ba7ff28cff914187aad6` | `8,000` tracks -> `5,188` verified CC / `2,812` excluded / `0` local audio |
| **GTZAN Split Manifest** | [`data/processed/splits/gtzan_v2/`](file:///d:/CSA/MusicScope%20AI/data/processed/splits/gtzan_v2) | `split_manifest_sha256`: `ff88868e29035a450ae7ad98b6dedfab5883b8efa39ed9c0cdef8fb64870f89c` | `688` train / `148` val / `148` test (`0` Layer-1 overlap, `PASS_TRACK_ONLY_NO_ARTIST_ID`) |
| **GTZAN Acoustic Cache v2** | [`data/processed/cache_v2/gtzan/acoustic/`](file:///d:/CSA/MusicScope%20AI/data/processed/cache_v2/gtzan/acoustic) | `extractor_fingerprint`: `c126b71d2f02bfc1eee26e668b35f35de91c6308e1a16a218ed20ba0a9b0ca51` | `984/984` extracted (`65` Librosa + `(64,128)` Mel `float16`), decoupled, zero NaNs |
| **GTZAN v2 Trained Model** | [`models/experiments/gtzan_v2/`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2) | `model_sha256`: `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67` | `HybridSoftVoting_257d` (`36,730,761` B), `promoted_to_production=false` |

---

## Final Phase 8 Integrity Check (Post-Suite)

- [`dist/MusicScope_AI_Complete.zip`](file:///d:/CSA/MusicScope%20AI/dist/MusicScope_AI_Complete.zip): **`1,500,082`** bytes · SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` (**UNCHANGED**)
- [`dist/MusicScope_AI_SHA256.txt`](file:///d:/CSA/MusicScope%20AI/dist/MusicScope_AI_SHA256.txt): **`94`** bytes · SHA-256 `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243` (**UNCHANGED**)
