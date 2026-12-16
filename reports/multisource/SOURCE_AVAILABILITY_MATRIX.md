# PHASE 1 — MULTI-SOURCE DATASET AVAILABILITY MATRIX

- **Verification Timestamp (UTC):** `2026-12-12T03:38:02Z` – `2026-12-12T03:40:48Z`
- **Verification Standard:** Homepage/documentation URLs alone were NOT treated as proof of downloadable audio. Every source was tested via live HTTP `HEAD`/`GET` metadata/API probes (`scratch/probe_sources.py`, `scratch/probe_details.py`, `scratch/probe_msd_mtt_fma.py`) without downloading multi-GB archives.
- **Evidence Epistemic Tags:**
  - **`[VERIFIED]`**: Observed directly via live HTTP/API response codes, exact byte headers (`Content-Length`), or locally verified SHA-256/manifest files in `D:\CSA\MusicScope AI`.
  - **`[DOCUMENTED]`**: Stated in official README, dataset card, official manual, or peer-reviewed primary paper without full archive extraction locally.
  - **`[UNVERIFIED]`**: Claims not directly testable locally (e.g., actual percentage of still-live YouTube IDs in AudioSet, speed/integrity of unfetched full audio archives like `fma_full.zip`, `openmic-2018-v1.0.0.tgz`, `DEAM_audio.zip`, `nsynth-train`, `FSD50K`, or behind-Cloudflare Discogs monthly archives).

---

## Status Summary Table (Enum: `AVAILABLE`, `PARTIALLY_AVAILABLE`, `METADATA_ONLY`, `FEATURES_ONLY`, `LINK_ONLY`, `LICENSE_REVIEW`, `BLOCKED`)

| # | Dataset Source | Primary MIR / Metadata Role | Assigned Status | Live Audio Download Test | Auth / Gate | Storage (Compressed / Unpacked Est.) | Python 3.14 Windows |
|---|---|---|---|---|---|---|---|
| 0 | **MTG-Jamendo** *(Baseline in repo)* | Multi-label music tagging (genres, instruments, mood) | **`METADATA_ONLY`** *(Audio **`BLOCKED`**)* | CDN `HTTP 403`, GDrive `HTTP 404`, Zenodo metadata-only `[VERIFIED]` | Maintainer access required for `.tar` | Metadata ~`77 MB` local; full audio `508 GB` (`156 GB` low) | Compatible `[VERIFIED]` |
| 1 | **Free Music Archive (FMA)** | Genre classification (`small`/`medium`/`large`), representation | **`AVAILABLE`** *(Metadata local; audio downloadable)* | Switch CDN `HTTP 200` on all 5 zips (`small` `7.15 GiB` .. `full` `878.8 GiB`) `[VERIFIED]` | None | Meta `341.8 MiB` (`1.61 GiB` local); Small `7.15 GiB` .. Full `878.8 GiB` | Compatible (`pandas`, `soundfile`, `librosa`); exclude `echonest.csv` |
| 2 | **OpenMIC-2018** | Polyphonic multi-instrument recognition (sparse labels) | **`AVAILABLE`** *(Requires **`LICENSE_REVIEW`** for Spotify sponsorship)* | Zenodo API `1432913` `HTTP 200` (`openmic-2018-v1.0.0.tgz`, `2.44 GiB`) `[VERIFIED]` | None | `2.44 GiB` `.tgz` / `~3.2–3.5 GiB` unpacked | Compatible (`.ogg`, `.csv`, `.npz`, `.json`); custom adapter preferred over 2018 helper pkg |
| 3 | **DEAM** | Music emotion recognition (2 Hz dynamic & static Valence/Arousal) | **`AVAILABLE`** | `cvml.unige.ch` `HTTP 200` on audio (`1.25 GiB`), features (`573.7 MiB`), annotations (`4.52 MiB`), metadata `[VERIFIED]` | None | `~1.82 GiB` compressed / `~2.5–3.0 GiB` unpacked | Compatible (`.mp3`, `.zip`, `.csv`); custom SHA-256 verification required (no upstream checksums) |
| 4 | **MagnaTagATune** | Multi-label music tagging (`188` tags / `Top-50`) | **`AVAILABLE`** *(Slow ~`0.16–0.30 MB/s`; Meta local)* | `mirg.city.ac.uk` `HTTP 200` on CSVs & `mp3.zip.001..003` (`2.77 GiB`) `[VERIFIED]` | None | Meta `28.7 MB` local; Audio `2.77 GiB` compressed / `~3.0 GiB` unpacked | Multi-part `.zip.001..003` requires Python stream concatenation before `zipfile`; `16 kHz` upsampling caveat |
| 5 | **NSynth** | Monophonic isolated-note instrument family/source classification | **`AVAILABLE`** *(Active HTTP URL `download.magenta.tensorflow.org`; legacy GCS 404)* | `download.magenta.tensorflow.org` `HTTP 200` (`train` `22.18 GiB`, `valid` `1.00 GiB`, `test` `333.3 MiB`) `[VERIFIED]` | None | `jsonwav`: `23.51 GiB` compressed / `~73 GiB` unpacked; `tfrecord`: `~73.1 GiB` | JSONWAV 100% compatible (`tarfile`, `.wav`, JSON); avoid heavy `tfds` dependency; full unpack exceeds disk |
| 6 | **AudioSet** | Large-scale audio event recognition (527–632 ontology) | **`FEATURES_ONLY`** *(Audio **`LINK_ONLY`** via YouTube IDs)* | `features.tar.gz` (`2.41 GiB`) & CSVs `HTTP 200`; raw audio NOT hosted by Google `[VERIFIED]` | YouTube ToS / anti-bot gates for audio | CSVs `~99 MiB`; `features.tar.gz` `2.41 GiB` (~`4 GiB` unpacked TFRecords) | Parsing `.tfrecord` without `tensorflow` needs protobuf/CRC reader (or optional `tensorflow 2.22` wheel) |
| 7 | **Million Song Dataset (MSD)** | Track metadata & legacy features (`0` audio; **Spotify/Echo Nest origin**) | **`FEATURES_ONLY`** *(for 10k subset / summary H5; Full 280 GB S3 retired; **`LICENSE_REVIEW`** / Policy Blocked)* | `msd_summary_file.h5` (`301.5 MiB`), `track_metadata.db` (`711.6 MiB`), LabROSA `millionsongsubset.tar.gz` (`1.85 GiB`) `HTTP 200`; main subset URL `404`, `static.echonest.com` NXDOMAIN `[VERIFIED]` | None for LabROSA mirror; S3 EBS `snap-5178cf30` retired/paid EC2 | 10k subset `1.85 GiB` / `~2.8 GiB` unpacked; Full `~280 GB` | `h5py 3.16.0` & `tables 3.11.1` have `cp314-win_amd64` wheels `[VERIFIED]`, legacy HDF5 byte-string decoding needed |
| 8a | **Freesound API v2** | Live dynamic SFX/instrument/loop metadata & previews API | **`BLOCKED`** *(Unauthenticated HTTP 401; rate-limited)* | `/apiv2/search/text/` returned `HTTP 401 Unauthorized` `[VERIFIED]` | Account + API Key; **OAuth2** for originals | Dynamic on-demand; 60/min (2k/day), 30/min (500/day) downloads | Pure HTTPS JSON/audio (`requests`) + optional `freesound-python` `py3-none-any` |
| 8b | **FSD50K (Freesound Dataset 50k)** | Multi-label audio event recognition (`200` AudioSet classes) | **`AVAILABLE`** | Zenodo API `4060432` `HTTP 200` (`dev` + `eval` multi-part ZIPs totaling `~22.95 GiB`) `[VERIFIED]` | None | `22.95 GiB` compressed / `~34 GiB` unpacked (`~57 GiB` peak!) | Multi-part `.z01..z05` NOT readable directly by stdlib `zipfile`; clips `0.3s–30s` violate `min_duration=1.0s` |
| 9 | **Wikidata** | Knowledge graph metadata, entity IDs, genre/instrument ontology | **`METADATA_ONLY`** | `dumps.wikimedia.org` `latest-all.json.bz2` (`97.12 GiB`) / `.gz` (`146.84 GiB`) & `query.wikidata.org/sparql` `HTTP 200` `[VERIFIED]` | Custom `User-Agent` required; 60s SPARQL limit | `97.12 GiB` `.bz2` / `>1.5 TB` unpacked; SPARQL subset `<100 MB` | `ijson 3.6.0` (`cp314-win_amd64` wheel) & `SPARQLWrapper 2.0.0` compatible `[VERIFIED]` |
| 10 | **Discogs** | Music discography, release/master/artist/genre/style taxonomy | **`METADATA_ONLY`** *(Automated S3 **`BLOCKED`** / Dumps behind Cloudflare JS; API **`HTTP 401`**)* | `data.discogs.com` returned `200`, sub-listing `?prefix=data/2026/` returned Cloudflare `HTTP 403`; S3 `HTTP 403`; `api.discogs.com` `HTTP 401` `[VERIFIED]` | Manual browser Cloudflare verification for dumps; API Key/OAuth for API (`60 req/min`) | Monthly XML dumps `~10–15 GiB` gz / `~80–120 GiB` raw `[DOCUMENTED]` | `lxml 6.1.3` installed in `.venv` (`iterparse` ready); NO scraping allowed |
| 11 | **GTZAN** | Single-label 10-genre benchmark (`marsyas/gtzan` mirror) | **`AVAILABLE`** *(Legacy UVic timeout; HF mirror verified & local; **`LICENSE_REVIEW`** unclear copyright)* | `opihi.cs.uvic.ca` timed out; `huggingface.co/datasets/marsyas/gtzan` `HTTP 200` (`1,226,192,050` B) & unpacked locally `[VERIFIED]` | None on HF mirror | `1.14 GiB` `.tar.gz` / `~1.21 GiB` WAVs (`2.38 GiB` total in `data/backup/gtzan/`) | 100% compatible `[VERIFIED]`; filter `._*` AppleDouble sidecars + corrupt `jazz.00054.wav` |

---

## Detailed Source Profiles (All 11 Investigated Sources)

### 1. Free Music Archive (FMA)
- **Official URLs:** Project/Code `https://github.com/mdeff/fma` (`HTTP 200`), Metadata & Audio CDN (`HTTP 200`):
  - `https://os.unil.cloud.switch.ch/fma/fma_metadata.zip` (`358,412,441` B, `Last-Modified: 2017-05-09`)
  - `https://os.unil.cloud.switch.ch/fma/fma_small.zip` (`7,679,594,875` B)
  - `https://os.unil.cloud.switch.ch/fma/fma_medium.zip` (`23,825,005,356` B)
  - `https://os.unil.cloud.switch.ch/fma/fma_large.zip` (`100,306,112,191` B)
  - `https://os.unil.cloud.switch.ch/fma/fma_full.zip` (`943,642,698,636` B)
- **Version & Release Date:** Paper `arXiv:1612.01840` (ISMIR 2017); archive release `May 2017` `[VERIFIED]`.
- **Separated Counts:**
  - Audio files: `8,000` (`small`), `25,000` (`medium`), `106,574` (`large` 30s & `full` untrimmed) `[DOCUMENTED]`. Local workspace: `0` audio MP3s extracted (`fma_small` `8,000` metadata rows verified locally) `[VERIFIED]`.
  - Metadata records: `106,574` tracks, `16,341` artists, `14,854` albums in `tracks.csv`/`raw_tracks.csv`; `163` genres (`161` leaf/dataset genres) in `genres.csv` `[DOCUMENTED]`.
  - Annotations: `genre_top` (single-label for balanced `small`/`medium`), hierarchical `genres` & `genres_all` (multi-label), track tags, license column `('track', 'license')`.
  - Precomputed features: `features.csv` (`951,117,185` B CSV on disk `[VERIFIED]`, Librosa summary stats across `106,574` tracks). Note `echonest.csv` (`13,129` tracks `[DOCUMENTED]`) is Spotify-owned and **already deleted locally** `[VERIFIED]`.
- **Checksums:** Official SHA-1 hashes published in `mdeff/fma` (`fma_metadata.zip`: `f0df49ffe5f2a6008d7dc83c6915b31835dfe733` `[VERIFIED locally]`; `fma_small.zip`: `ade154f733639d52e35e32f5593efe5be76c6d70`) + internal `checksums` SHA-1 manifests inside audio zips (`sha1sum -c checksums`).
- **Splits:** Official `('set', 'split')` (`training`/`validation`/`test`) artist-disjoint (`0` artist overlap verified locally for `fma_small` `[VERIFIED]`).
- **Quality Issues:** GitHub Issues `#41` / `#8`: corrupted/zero-length/short MP3 files (`099134`, `108925`/`108917`, `133297`, `001486`, etc. `[DOCUMENTED]`); `tracks.csv` requires 2-row MultiIndex parsing (`header=[0, 1]`).
- **Status:** **`AVAILABLE`**.

### 2. OpenMIC-2018
- **Official URLs:** Zenodo DOI `10.5281/zenodo.1432913` (`https://zenodo.org/api/records/1432913` `HTTP 200`), Download `https://zenodo.org/api/records/1432913/files/openmic-2018-v1.0.0.tgz/content` (`HTTP 200`), Code `https://github.com/cosmir/openmic-2018` (`HTTP 200`) `[VERIFIED]`.
- **Version & Release Date:** `v1.0.0`, published **`2018-09-23`** (Humphrey, Durand, & McFee, ISMIR 2018) `[VERIFIED]`.
- **Separated Counts:**
  - Audio files: `20,000` × `10s` `.ogg` excerpts (sampled from FMA CC tracks) `[DOCUMENTED]`; `0` local `[VERIFIED]`.
  - Metadata records: `openmic-2018-metadata.csv` covering `20,000` clips `[DOCUMENTED]`.
  - Annotations: `20` instrument classes; **sparse observation matrix** (`~41,000` crowd responses across clip-instrument pairs, NOT exhaustive `20,000 × 20` negative-complete labels) `[DOCUMENTED]`.
  - Precomputed features: `20,000` × `128-d` VGGish JSON feature files + `openmic-2018.npz` bundle `[DOCUMENTED]`.
- **Storage & Checksums:** `2,623,376,754` B (`2.44 GiB`) compressed `.tgz`, `~3.2–3.5 GiB` unpacked; Zenodo official `md5:e4ccf187e2bb5ab2e115416e8aafe7f4` `[VERIFIED]` + internal per-file `checksums` file `[DOCUMENTED]`.
- **License & Governance:** Zenodo license **`CC BY 4.0`** (`Spotify AB` & `NYU MARL`); README acknowledges Spotify sponsorship for annotation cost, while audio is FMA CC and embeddings are VGGish (`YouTube-8M` public model) `[VERIFIED]`. **Requires policy clearance (`LICENSE_REVIEW`)** regarding Spotify sponsorship clause even though 0 Spotify catalog/audio features are included.
- **Splits & Quality:** `partitions/train01.txt` & `test01.txt` (no pre-built validation set; requires artist-disjoint `val` split from `train01` + cross-check with FMA to prevent track overlap!); 10 known FMA audio corruption IDs & 3 manual annotation fixes noted in repo README `[DOCUMENTED]`.
- **Status:** **`AVAILABLE`** *(subject to **`LICENSE_REVIEW`** for Spotify sponsorship clearance)*.

### 3. DEAM (Database for Emotional Analysis in Music)
- **Official URLs:** `https://cvml.unige.ch/databases/DEAM/` (`HTTP 200`), `DEAM_audio.zip` (`1,343,203,527` B), `DEAM_Annotations.zip` (`4,735,283` B), `features.zip` (`601,522,797` B), `metadata.zip` (`344,760` B), `manual.pdf` (`118,251` B) — all `HTTP 200` `[VERIFIED]`.
- **Version & Release Date:** MediaEval Emotion in Music benchmark curation (`2016–2018` timestamps on CVML server; Aljanaki et al., *PLOS ONE* 2017) `[VERIFIED]`.
- **Separated Counts:**
  - Audio files: **`1,802`** `.mp3` files (`1,744` × `45s` excerpts + `58` full-length songs at `44.1 kHz`) `[DOCUMENTED]`; `0` local `[VERIFIED]`.
  - Metadata records: `1,802` track metadata entries (title, artist, genre tags, source archive: FMA/Jamendo/MedleyDB) `[DOCUMENTED]`.
  - Annotations: Static song-level Valence & Arousal means/STDs + dynamic 2 Hz time-series Valence & Arousal CSVs (`500 ms` steps from `t=15s` onward for 45s excerpts) `[DOCUMENTED]`.
  - Precomputed features: openSMILE acoustic descriptor CSVs per track (`500 ms` windows in `features.zip`) `[DOCUMENTED]`.
- **Storage & Checksums:** `~1.82 GiB` total compressed (`~2.5–3.0 GiB` unpacked); **no official SHA-256/MD5 manifest published** on `cvml.unige.ch` `[VERIFIED]`.
- **License:** Creative Commons Non-Commercial (`CC BY-NC` / academic non-commercial research with attribution) `[DOCUMENTED]`.
- **Splits & Quality:** MediaEval 2014 dev (`744`) / eval (`1,000`) & 2015 full-song eval (`58`); raw web-browser crowdsourced reaction timings suffered client clock drift so creators resampled annotations to 2 Hz; **shares source songs with Jamendo & FMA** (high risk of cross-dataset duplication!).
- **Status:** **`AVAILABLE`**.

### 4. MagnaTagATune
- **Official URLs:** Homepage `https://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset` (`HTTP 200`); `annotations_final.csv` (`21,517,373` B), `clip_info_final.csv` (`8,608,397` B), `mp3.zip.001` (`1,100,000,000` B), `mp3.zip.002` (`1,100,000,000` B), `mp3.zip.003` (`772,769,864` B) — all `HTTP 200` `[VERIFIED]`. Note `tagatune.org` is defunct.
- **Version & Release Date:** Law et al., **ISMIR 2009**; MIRG mirror files `2015-02-03` `[VERIFIED]`.
- **Separated Counts:**
  - Audio files: `25,863` ~29s mono MP3 clips (`16 kHz, 32 kbps`) `[DOCUMENTED]`; `0` audio files locally `[VERIFIED]`.
  - Metadata records: `25,863` clips across `230` artists (`clip_info_final.csv` verified locally `[VERIFIED]`).
  - Annotations: `188` binary tag columns (`21,642` tagged clips, `4,221` clips with `0` positive tags `[VERIFIED locally]`; standard MIR benchmark uses Top-50 tags).
  - Precomputed features: Optional Echo Nest API 1.0 features on MIRG page (**MUST NOT be downloaded/used** due to Spotify ban).
- **Checksums & License:** No upstream hash file on MIRG (`datasets_registry.yaml` records verified CSV SHA-256s); `CC BY-NC-SA 3.0` / academic Magnatune research only `[DOCUMENTED]`.
- **Splits & Quality:** Standard folder split `0-b/c/d-f` **leaks `45` artists** (`[VERIFIED locally]` via `magnatagatune_adapter.py`); server bandwidth throttled to `~0.16–0.30 MB/s`; `16 kHz` native sample rate requires resampling caution under MusicScope's `22,050 Hz` config; multi-part `.zip.001..003` needs binary join on Windows.
- **Status:** **`AVAILABLE`** *(Metadata already local; audio `2.77 GiB` slow-throttled)*.

### 5. NSynth
- **Official URLs:** Homepage `https://magenta.tensorflow.org/datasets/nsynth` (`HTTP 200`); **legacy `storage.googleapis.com/magentadata/...` returns `HTTP 404`**, **active official downloads are `http://download.magenta.tensorflow.org/datasets/nsynth/` (`HTTP 200`):** `nsynth-train.jsonwav.tar.gz` (`23,815,298,079` B ≈ `22.18 GiB`), `nsynth-valid.jsonwav.tar.gz` (`1,068,767,009` B ≈ `1.00 GiB`), `nsynth-test.jsonwav.tar.gz` (`349,501,546` B ≈ `333.3 MiB`), plus `.tfrecord` (`~73.1 GiB`) `[VERIFIED]`.
- **Version & Release Date:** `v1.0.0`, published **April 5, 2017** (Engel et al., ICML 2017) `[VERIFIED]`.
- **Separated Counts:** `305,979` 4-second single-note `16 kHz` WAV clips (`289,205` train / `12,678` valid / `4,096` test across `1,006` instruments `[DOCUMENTED]`; `0` local `[VERIFIED]`); JSON metadata & annotations for all `305,979` notes (`11` instrument families, `3` sources: acoustic/electronic/synthetic, MIDI pitch, velocity, 10 qualities); `0` precomputed Librosa features.
- **Checksums & License:** No SHA-256 text manifest published at URL; **`CC BY 4.0`** (Google LLC) `[DOCUMENTED]`.
- **Splits & Quality:** Instrument-disjoint splits; isolated sustained single notes (not songs -> tempo estimation unreliable, class balance across splits skewed); `~73 GiB` uncompressed `305k` small files exceeds local `42.17 GB` free space — only `valid + test` (`~1.33 GiB` tar.gz / `~4 GiB` unpacked) or streaming tar ingestion fits safely locally!
- **Status:** **`AVAILABLE`** *(Full train archive exceeds current `D:` free disk)*.

### 6. AudioSet
- **Official URLs:** `https://research.google.com/audioset/download.html` (`HTTP 200`), `https://raw.githubusercontent.com/audioset/ontology/master/ontology.json` (`342,780` B, `HTTP 200`), GCS CSVs `eval_segments.csv` (`1,143,389` B), `balanced_train_segments.csv` (`1,211,931` B), `unbalanced_train_segments.csv` (`101,468,408` B), and `features.tar.gz` (`2,588,881,044` B ≈ `2.41 GiB`) — all `HTTP 200` `[VERIFIED]`.
- **Version & Release Date:** `v1`, `Last-Modified: Sun, 05 Mar 2017` `[VERIFIED]`.
- **Separated Counts:**
  - Direct audio hosted: **`0`** (`LINK_ONLY` YouTube IDs `[VERIFIED]`).
  - Segment annotations: `2,085,544` 10s segment rows (`20,383` eval + `22,176` balanced_train + `2,042,985` unbalanced_train), `527` evaluated classes / `632` ontology entries `[DOCUMENTED]`.
  - Precomputed features: `12,228` TFRecord files of 1 Hz 128-d quantized VGGish features inside `2.41 GiB` `features.tar.gz` `[DOCUMENTED]`.
- **Checksums & License:** MD5 ETags on GCS objects; Annotations & TFRecord features **`CC BY 4.0`**, Ontology **`CC BY-SA 4.0`**, YouTube source audio bound to **YouTube Terms of Service** (scraping prohibited).
- **Quality & Windows/Py3.14:** Severe YouTube link rot over time (`[UNVERIFIED]` exact live %); label noise in `unbalanced_train`; quantized TFRecord features incompatible with Librosa `65f`; parsing TFRecords requires optional TF or pure-Python protobuf parser.
- **Status:** **`FEATURES_ONLY`** *(for direct download of 128-d VGGish features & CSV annotations; raw audio is **`LINK_ONLY`** / constrained by YouTube ToS)*.

### 7. Million Song Dataset (MSD)
- **Official URLs:** `http://millionsongdataset.com/` (`HTTP 200`). Live `HTTP 200` endpoints verified: `AdditionalFiles/msd_summary_file.h5` (`316,104,481` B), `AdditionalFiles/track_metadata.db` (`746,180,608` B), text indices (`unique_tracks.txt` `84.0 MB`, etc.), and `http://labrosa.ee.columbia.edu/~dpwe/tmp/millionsongsubset.tar.gz` (`1,981,914,968` B ≈ `1.85 GiB`). **Dead/Blocked:** `millionsongdataset.com/sites/default/files/millionsongsubset.tar.gz` (`HTTP 404`), `static.echonest.com` (DNS fail), `ee.columbia.edu/~thierry/*.db` (`HTTP 403`), AWS EBS snapshot (`snap-5178cf30` retired/EC2-paid), `archive.org` mirror hit SSL chain error on Windows client `[VERIFIED]`.
- **Version & Release Date:** `2011` (Bertin-Mahieux et al., ISMIR 2011; `Last-Modified: Jan 2011`) `[VERIFIED]`.
- **Separated Counts:** **`0` audio files** `[DOCUMENTED]`; `1,000,000` track metadata/Echo Nest records (`~280 GB` full), `10,000` in subset (`1.85 GiB` tar.gz), `~48.37M` Taste Profile triplets (`1.02M` users), Last.fm tag dataset `[DOCUMENTED]`.
- **License & Governance Blocker:** Academic research only (Last.fm & musiXmatch components strictly non-commercial `[DOCUMENTED]`). **Core audio descriptors (`segments_timbre`, `segments_pitches`, `song_hotttnesss`) originate from The Echo Nest (acquired by Spotify AB in 2014)** — triggers MusicScope's explicit No-Spotify/Echo-Nest prohibition (`LICENSE_REVIEW` / `BLOCKED` by project policy unless waived for pre-acquisition 2011 features).
- **Windows & Python 3.14:** `h5py 3.16.0` & `tables 3.11.1` wheels exist for `cp314-win_amd64` `[VERIFIED via PyPI]`, legacy HDF5 byte strings require `decode("utf-8")` fixes, full `280 GB` impossible locally.
- **Status:** **`FEATURES_ONLY`** *(for 10k subset/summary H5; **`LICENSE_REVIEW`** for Echo Nest/Spotify provenance; full 280 GB effectively **`PARTIALLY_AVAILABLE`** / **`LINK_ONLY`**)*.

### 8. Freesound (Live API v2 & Static Dataset FSD50K)
- **8a. Freesound Live API v2 (`https://freesound.org/apiv2/`):**
  - Unauthenticated API probe returned **`HTTP 401 Unauthorized`**; docs page `https://freesound.org/docs/api/` returned `HTTP 200` (`Last-Modified: Fri, 11 Dec 2026`) `[VERIFIED]`.
  - Requires account + API Key (search/metadata/LQ preview) + OAuth2 (original WAV/AIFF/FLAC download); rate-limited (`60/min`, `2,000/day`; strict download `30/min`, `500/day`); **API free for non-commercial use only** `[DOCUMENTED]`.
  - Status: **`BLOCKED`** (requires user registration/OAuth2 + non-commercial API restriction).
- **8b. FSD50K (Freesound Dataset 50k, Zenodo `10.5281/zenodo.4060432`):**
  - Release **`v1.0`**, **`2020-10-02`** `[VERIFIED]`.
  - Zenodo API `HTTP 200` without auth `[VERIFIED]`: `51,197` PCM `44.1 kHz` mono WAV clips (`0.3s–30s`, `108.3h`; `40,966` dev + `10,231` eval across `200` AudioSet classes `[DOCUMENTED]`).
  - Compressed archives total `24,637,164,016` B (`22.95 GiB` across multi-part ZIPs `dev_audio.zip/.z01..z05`, `eval_audio.zip/.z01`, `ground_truth.zip`, `metadata.zip`, `doc.zip` `[VERIFIED]`) + `~34 GiB` uncompressed (`~57 GiB` combined peak > `42.17 GiB` local free disk!).
  - Official MD5 checksums per Zenodo archive `[VERIFIED]`.
  - License: Metadata/annotations `CC BY 4.0`; clips retain per-clip `CC0`, `CC BY`, `CC BY-NC`, **`CC Sampling+`** `[DOCUMENTED]` (requires per-clip license filter!).
  - Windows/Py3.14: Multi-part `.z01..z05` cannot unpack with Python `zipfile` directly; `<1.0s` clips break `MIN_DURATION_SECONDS = 1.0`.
  - Status: **`AVAILABLE`** *(for FSD50K bulk download; local full extraction constrained by `42.17 GB` free disk)*.

### 9. Wikidata
- **Official URLs:** SPARQL Endpoint `https://query.wikidata.org/sparql` (`HTTP 200` on live test query), Entities Dumps `https://dumps.wikimedia.org/wikidatawiki/entities/latest-all.json.bz2` (`104,284,183,510` B ≈ `97.12 GiB`) & `.gz` (`157,672,051,701` B ≈ `146.84 GiB`, `Last-Modified: 2026-12-08`) `[VERIFIED]`.
- **Counts:** Full general knowledge graph (0 audio files, 0 acoustic features; millions of cross-linked music entities/IDs) `[DOCUMENTED]`.
- **License & Commercial:** **`CC0 1.0 Universal` (Public Domain)** — commercial OK `[DOCUMENTED]`.
- **Windows & Python 3.14:** Full `.json.bz2` unpacks to `>1.5 TB` (impractical locally); SPARQL API + targeted music entity sub-graphs work natively via `requests` / `SPARQLWrapper 2.0.0` (`py3-none-any`) / streaming `ijson 3.6.0` (`cp314-win_amd64`) with strict Wikimedia `User-Agent` & 60s query timeout `[VERIFIED]`.
- **Status:** **`METADATA_ONLY`**.

### 10. Discogs
- **Official URLs:** `https://data.discogs.com/` (`HTTP 200`, Cloudflare JS challenge `/cdn-cgi/challenge-platform/` blocks prefix `?prefix=data/2026/` with `HTTP 403`), legacy AWS S3 `https://discogs-data-dumps.s3.us-west-2.amazonaws.com/` (`HTTP 403`), REST API `https://api.discogs.com/` (`HTTP 401` unauthenticated on `/releases/249504`) `[VERIFIED]`.
- **Version & Counts:** Monthly `YYYYMM01` XML snapshots (`2008`–`2026`; artists, labels, masters, releases — millions of records, **`0` audio files**, **`0` features**) `[DOCUMENTED]`.
- **Storage & Checksums:** `~10–15 GiB` gzipped XML/month, `>80–120 GiB` unpacked (`[DOCUMENTED]`, unverified file byte sizes due to Cloudflare `403`); monthly SHA-256 files inside portal directory.
- **License & Auth:** Monthly data dumps **`CC0 1.0`**; live API subject to Discogs Developer ToS (`60 req/min` authenticated, `25 req/min` unauthenticated, requires account/API token; commercial dump use allowed under CC0).
- **Status:** **`METADATA_ONLY`** *(Automated bulk fetch currently **`BLOCKED`** by Cloudflare JS protection on `data.discogs.com` + `HTTP 401` on REST API; requires manual download or API registration)*.

### 11. GTZAN
- **Official URLs:** Legacy `http://opihi.cs.uvic.ca/sound/genres.tar.gz` (**timed out / unreachable** `[VERIFIED]`); Verified active mirror `https://huggingface.co/datasets/marsyas/gtzan/resolve/main/data/genres.tar.gz` (`HTTP 200`, `1,226,192,050` B ≈ `1.14 GiB`, ETag `900ade7929618e8a0fafb2f639f0ed1620cdf475c5fea56f874a69d900b3c5df`) `[VERIFIED]`.
- **Version & Release Date:** Tzanetakis & Cook (**2000–2001**, IEEE TSAP 2002); already downloaded, unpacked, feature-extracted (`999/1000`), and benchmarked (`984` deduplicated tracks) locally in `D:\CSA\MusicScope AI` `[VERIFIED]`.
- **Separated Counts:** `1,000` `.wav` files (`999` valid + `1` corrupt `jazz/jazz.00054.wav`; `14` byte-duplicate pairs), `0` external artist/title metadata records, `10` balanced genres (`100` each), `65` Librosa features + `64×128` Mel cache locally `[VERIFIED]`.
- **License:** **`RESEARCH_ONLY_UNCLEAR_COPYRIGHT` (`LICENSE_REVIEW`)** — **NO formal open-source license**; legacy personal CD/radio rips `[DOCUMENTED]`. Strictly academic non-commercial benchmarking; zero redistribution.
- **Quality Issues:** Sturm (2013) faults (corrupt `jazz.00054.wav`, 14 exact duplicates including cross-label `metal.00058 == rock.00016`, missing `artist_id`, 1,000 macOS `._*` AppleDouble sidecars `[VERIFIED locally]`).
- **Status:** **`AVAILABLE`** *(via HF mirror & already local; flagged **`LICENSE_REVIEW`** for commercial/redistribution prohibition)*.
