# PHASE 1 — MULTI-SOURCE STORAGE, MEMORY & CLOUD BUDGET ESTIMATES

- **Host Disk Baseline `[VERIFIED]`:** Drive `D:` currently has **`42.17 GiB` free** (`162.35 GiB` used).
- **Existing Workspace Footprint (`D:\CSA\MusicScope AI`) `[VERIFIED]`:**
  - `data/`: **`4,226.62 MB`** (`~4.13 GiB`) total:
    - `data/backup/gtzan/`: `2,432.59 MB` (`genres.tar.gz` `1,226,192,050` B + `1,000` WAVs + `1,000` AppleDouble sidecars)
    - `data/backup/fma/`: `1,650.44 MB` (`fma_metadata.zip` `358,412,441` B + extracted CSVs including `features.csv` `951,117,185` B; `echonest.csv` deleted)
    - `data/raw/`: `76.82 MB` (MTG-Jamendo metadata + download manifests)
    - `data/backup/magnatagatune/`: `28.73 MB` (`annotations_final.csv` `21,517,373` B + `clip_info_final.csv` `8,608,397` B)
    - `data/manifests/`: `22.10 MB`
    - `data/processed/`: `13.02 MB` (GTZAN `features.parquet` `601,995` B + `mel_spectrograms.npz` `13,046,877` B + extraction status)
    - `data/metadata/`: `2.73 MB` | `data/synthetic/`: `0.18 MB` | `data/splits/`: `0.02 MB`
  - `.venv/`: `946.56 MB` | `dist/`: `19.69 MB` | `outputs/`: `0.63 MB` | `models/`: `0.06 MB`
- **OS Safety Headroom Rule:** Preserve at least **`10.0 GiB`** permanently free on `D:` for Windows paging/temp/Python wheel installs/Docker or pytest scratch, capping **maximum safe additional steady-state workspace growth at `~32.0 GiB`** (with sequential extract-then-delete discipline so peak staging never breaches free disk).

---

## 1. Empirical Feature Cache Scaling Model (`[VERIFIED]` on GTZAN; `[ESTIMATED]` Scaling)

Observed locally from `src/feature_extraction/pipeline.py` (`CACHE_SCHEMA_VERSION = "musicscope_fe_v2_65f_mel64"`) over `999` valid GTZAN 30s WAV files:
- **Tabular 65 Librosa Summary Features (`features.parquet`):** `601,995` B / `999` tracks ≈ **`603 B/track`** (`~0.59 KiB/track`).
- **Log-Mel Spectrogram Tensor (`mel_spectrograms.npz`, shape `[64, 128]`, dtype `float16`):** `13,046,877` B / `999` tracks ≈ **`13,060 B/track`** (`~12.75 KiB/track`; ~80% of raw `16,384` B float16 footprint after ZIP deflate).
- **Important Implication:** Because all MusicScope audio clips are normalized to `fixed_duration_sec = 30.0` (or shorter `10s–29s` fixed segments padded/summarized to `[64, 128]`), feature-cache disk footprint scales approximately linearly with track count — **1–2 orders of magnitude smaller than raw audio** — EXCEPT above ~25,000 tracks, single-file `mel_spectrograms.npz` exceeds Streamlit/desktop RAM tolerances when materialized in full and **must be sharded** (e.g., WebDataset tar / Parquet+float16 mmap shards / HDF5 chunked).

---

## 2. Source-by-Source Storage Breakdown (All 11 Investigated Sources + Baseline)

> Abbreviations: **DL** = verified HTTP/API archive bytes; **Peak** = transient space if downloaded archive + extraction temp + unpacked payload coexist simultaneously; **Steady** = unpacked audio/metadata after deleting compressed installer archives; **Cache Est.** = estimated MusicScope v2 `65f Parquet + 64×128 Mel` cache.

| # | Source / Tier | Compressed DL (`[VERIFIED]` unless noted) | Unpacked Audio/Data | Staging Peak Needed | Steady-State (No Archive) | MusicScope Cache Est. | Fits `42.17 GiB` Local Free? |
|---|---|---|---|---|---|---|---|
| 0 | **MTG-Jamendo** *(Baseline)* | Metadata `~77 MB` local; Full Audio `508 GB` (`156 GB` low `[DOCUMENTED]`) | Full `>500 GB` (`349` Pilot `~1.5–2 GB` est.) | `>500 GB` | Full **BLOCKED** | Full `~750 MB` (`55.6k` tracks) | **Meta: YES** (`77 MB`); **Full Audio: NO** |
| 1a | **FMA — Metadata Only** | `358,412,441` B (`341.8 MiB`) `[VERIFIED]` | `~1.31 GiB` (`1,650.44 MB` incl. zip local) | `~1.65 GiB` | `~1.31 GiB` *(already local)* | Upstream `features.csv` `951 MB` | **YES** *(already unpacked locally)* |
| 1b | **FMA — Small** (`8,000` × 30s MP3) | `7,679,594,875` B (`7.15 GiB`) `[VERIFIED]` | `~7.3 GiB` `[ESTIMATED]` | `~14.5 GiB` | `~7.3 GiB` | Parquet `4.6 MiB` + Mel `~100 MiB` | **YES** |
| 1c | **FMA — Medium** (`25,000` × 30s MP3) | `23,825,005,356` B (`22.19 GiB`) `[VERIFIED]` | `~22.2 GiB` `[ESTIMATED]` | **`~44.4 GiB`** | `~22.2 GiB` | Parquet `14.4 MiB` + Mel `~311 MiB` | **NO** *(peak `44.4 GiB > 42.17 GiB`; risky even sequentially)* |
| 1d | **FMA — Large / Full** (`106,574` tracks) | Large `93.42 GiB`; Full `878.84 GiB` `[VERIFIED]` | Large `~94 GiB`; Full `~880 GiB` | `187 GiB` / `1.76 TB` | `~94 GiB` / `~880 GiB` | Parquet `61 MiB` + Mel `~1.33 GiB` | **NO** *(requires cloud/NAS storage)* |
| 2 | **OpenMIC-2018** (`20,000` × 10s OGG + VGGish) | `2,623,376,754` B (`2.44 GiB`) `[VERIFIED]` | `~3.2–3.5 GiB` `[ESTIMATED]` | `~6.0 GiB` | `~3.5 GiB` *(incl. VGGish .npz/.json)* | Parquet `11.5 MiB` + Mel `~249 MiB` | **YES** *(pending Spotify-sponsorship policy review)* |
| 3 | **DEAM** (`1,802` MP3 + features + 2 Hz & static CSV) | `1,949,924,618` B (`1.82 GiB` total: audio `1.25 GiB` + features `573.7 MiB` + annot/meta `~5 MiB`) `[VERIFIED]` | `~2.5–3.0 GiB` `[ESTIMATED]` | `~4.8 GiB` | `~2.8 GiB` | Parquet `1.04 MiB` + Mel `~22.5 MiB` | **YES** *(smallest multi-modal emotion benchmark)* |
| 4 | **MagnaTagATune** (`25,863` × 29s MP3 + CSVs) | Audio `2,972,769,864` B (`2.77 GiB` across `.001..003`); CSVs `28.73 MB` local `[VERIFIED]` | `~3.0 GiB` `[ESTIMATED]` | **`~8.5 GiB`** *(if parts + joined zip + MP3 coexist)* / `~5.8 GiB` *(rolling delete)* | `~3.03 GiB` | Parquet `14.9 MiB` + Mel `~322 MiB` | **YES** *(requires rolling deletion during join/unzip)* |
| 5a | **NSynth — `valid + test` Only** (`16,774` WAV) | `1,418,268,555` B (`1.32 GiB`) `[VERIFIED]` | `~4.0 GiB` `[DOCUMENTED/EST]` | `~5.3 GiB` | `~4.0 GiB` *(~`220 MiB` if purging WAV after cache)* | Parquet `9.6 MiB` + Mel `~209 MiB` | **YES** |
| 5b | **NSynth — Full (`train+valid+test`, `305,979` WAV)** | `25,233,566,634` B (`23.50 GiB` jsonwav) `[VERIFIED]` | **`~73 GiB`** (`305k` small WAV+JSON `[DOCUMENTED]`) | **`~96.5 GiB`** | **`~73 GiB`** | Parquet `176 MiB` + Mel **`~3.81 GiB`** | **NO** *(Full unpack `73 GiB` exceeds `42.17 GiB` disk)* |
| 6 | **AudioSet — Features + CSVs + Ontology** | `2,693,047,552` B (`2.51 GiB`: `features.tar.gz` `2.41 GiB` + CSVs `99 MiB`) `[VERIFIED]` | `~4.1 GiB` (`12,228` TFRecords + CSVs `[ESTIMATED]`) | `~6.6 GiB` | `~4.1 GiB` *(CSVs only: `~105 MiB`)* | Uses precomputed 128-d VGGish; `0` Librosa Mel | **YES** *(Features+CSVs fit; Raw YouTube audio **`BLOCKED`**)* |
| 7a | **Million Song Dataset — 10k Subset / Summary** | `3,044,200,057` B (`2.84 GiB` combined `subset` `1.85 GiB` + `summary.h5` `301.5 MiB` + `track_metadata.db` `711.6 MiB`) `[VERIFIED]` | `~4.0 GiB` `[ESTIMATED]` | `~6.8 GiB` | `~4.0 GiB` *(summary+sqlite only: `~1.01 GiB`)* | `0` raw audio -> `0` Librosa cache | **Disk YES / POLICY BLOCKED** *(Echo Nest = Spotify)* |
| 7b | **Million Song Dataset — Full 1M Tracks** | Retired EBS `snap-5178cf30` (`280 GB` `[DOCUMENTED]`) | `~280 GB` `[DOCUMENTED]` | `>300 GB` | `~280 GB` | N/A | **NO** *(Unavailable + Oversized + Policy)* |
| 8a | **Freesound API v2** | On-demand JSON/audio previews | Bounded by quota (`500 dl/day`) | User-defined (`<500 MB`) | User-defined | Depends on clip count | **BLOCKED** *(HTTP 401 Auth + Non-Commercial)* |
| 8b | **FSD50K — Eval Only** (`10,231` WAV) | `6,265,943,762` B (`5.84 GiB`) `[VERIFIED]` | `~8.0 GiB` `[ESTIMATED]` | `~13.8 GiB` *(using `7z` direct multi-part extract)* | `~8.0 GiB` | Parquet `5.9 MiB` + Mel `~127 MiB` | **Marginal YES** *(Sequential, deletes `.z01/.zip` right after unpack)* |
| 8c | **FSD50K — Full (`dev + eval`, `51,197` WAV)** | `24,637,164,016` B (`22.95 GiB` across `.z01..05` + `.zip`) `[VERIFIED]` | `~34 GiB` `[DOCUMENTED]` | **`~57.0 GiB`** | `~34 GiB` | Parquet `29.4 MiB` + Mel `~638 MiB` | **NO** *(Peak `~57 GiB` > `42.17 GiB`; consumes `>80%` free space)* |
| 9 | **Wikidata (SPARQL Sub-Graph vs Full Dump)** | Full `.bz2` `97.12 GiB` / `.gz` `146.84 GiB` `[VERIFIED]`; SPARQL subset `<100 MB` | Full `>1.5 TB` `[DOCUMENTED]`; SPARQL `<100 MB` | SPARQL `<150 MB` | SPARQL `<100 MB` | N/A (`0` audio) | **SPARQL: YES (`<100 MB`)** / **Dump: NO (`>1.5 TB`)** |
| 10 | **Discogs Monthly Dumps** | `~10–15 GiB` gz/month `[DOCUMENTED; HTTP 403]` | `~80–120 GiB` raw XML `[DOCUMENTED]` | `~95–135 GiB` | `~80–120 GiB` | N/A (`0` audio) | **NO** *(Oversized unpacked XML + Cloudflare 403)* |
| 11 | **GTZAN** *(Baseline Local Backup)* | `1,226,192,050` B (`1.14 GiB`) `[VERIFIED]` | `~1.21 GiB` (`2,432.59 MB` total on disk incl. tar + sidecars) `[VERIFIED]` | `~2.4 GiB` | `~1.21 GiB` *(purge tar & `._*`)* | `13.02 MB` actual (`features.parquet` + `mel_spectrograms.npz`) `[VERIFIED]` | **ALREADY LOCAL** (`2.38 GiB` recoverable down to `1.2 GiB` by purging tar/appledouble) |

---

## 3. Recommended Local Storage Tiers vs. `42.17 GiB` Free Space

To maintain stability under Windows/Python 3.14, **never stage more than one multi-GB download at a time**: download -> verify checksum -> extract -> extract/validate features -> archive/purge raw installer zip/tar.

1. **Tier 1A — Lean Multi-Task Local Validation Budget (Safe Immediate Footprint: `~10.5 GiB` new steady-state; `~31.7 GiB` OS free remaining):**
   - `DEAM` (Emotion 2 Hz & static V/A): `~2.8 GiB` steady (`4.8 GiB` peak).
   - `FMA Small` (Balanced 8-genre benchmark): `~7.3 GiB` steady (`14.5 GiB` peak during unzip, drops back `7.15 GiB` once zip deleted).
   - `Wikidata SPARQL music ontology` + `AudioSet CSVs/Ontology`: `~0.2 GiB`.
   - `GTZAN` + `FMA Metadata` + `MagnaTagATune Metadata`: already counted in baseline `4.13 GiB` (plus purging redundant local `genres.tar.gz` and `fma_metadata.zip` *if owner approves later* frees `1.5 GiB`, though untouched during read-only Phases 0–1).
2. **Tier 1B — Extended Local Research Budget (`~17.5 GiB` new steady-state if OpenMIC policy cleared; `~24.5 GiB` OS free remaining):**
   - Tier 1A (`~10.5 GiB`) + `MagnaTagATune Audio` (`~3.0 GiB` steady, `~5.8 GiB` sequential peak) + `NSynth valid+test` (`~4.0 GiB` steady, `~5.3 GiB` peak) OR `OpenMIC-2018` (`~3.5 GiB` steady, `~6.0 GiB` peak if Spotify-sponsorship approved).
3. **Cloud / External NAS Tier ONLY (Do NOT pull onto local `D:`):**
   - `NSynth train` (`~73 GiB` unpacked), `FSD50K Full` (`~57 GiB` peak), `FMA Medium/Large/Full` (`44–880 GiB`), `MTG-Jamendo Full Audio` (`508 GB`), `Wikidata JSON Dump` (`>1.5 TB`), `Discogs XML Dump` (`>80–120 GiB`), `MSD Full` (`280 GB`).

---

## 4. Git & Streamlit Community Cloud Footprint Limits `[VERIFIED]`

- **GitHub Hard Limits:** `100 MB` max single blob (`50 MB` warning); `data/backup/fma/metadata/fma_metadata/features.csv` is **`951,117,185` B (~`907 MiB`)** and was tracked in local commit `73f7ac2`! Multi-source datasets **MUST NEVER be committed to Git**; `.gitignore` must exclude `data/backup/**`, `data/processed/cache/**`, `models/experiments/**`, `*.tar`, `*.tar.gz`, `*.tgz`, `*.zip`, `*.z[0-9][0-9]`, `*.mp3`, `*.wav`, `*.ogg`, `*.tfrecord`, `*.h5`.
- **Streamlit Community Cloud Container Profile:** Typical free/community container runtime allocates **`~1 GiB` RAM and ephemeral workspace disk**; loading a full `features.csv` (`951 MB` CSV -> `~2+ GiB` Pandas RAM) or huge dense `mel_spectrograms.npz` in-process causes **immediate OOM crash**. Production UI deployments MUST read **pre-aggregated JSON/summary reports + compact manifest metadata + small sampled/synthetic demo caches (`< 50 MB` total bundle)** (`package_release.py` fix required so `.gz`, `.zip`, `.parquet`, `.npz`, `.joblib` are strictly excluded from release bundles).
