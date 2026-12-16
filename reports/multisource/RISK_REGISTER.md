# PHASE 1 — MULTI-SOURCE MIGRATION RISK REGISTER

- **Audit Scope:** Technical defects, legal/license compliance, scientific/data-leakage risks, storage/OS constraints, and Streamlit Cloud / test regressions audited across `D:\CSA\MusicScope AI` and all 11 external sources.

---

## Risk Matrix Summary

| ID | Category | Risk Title | Severity | Likelihood | Trigger / Evidence (`[VERIFIED]` / `[DOCUMENTED]`) |
|---|---|---|---|---|---|
| **R-01** | **Code Defect** | Multi-label benchmark crashes on argument & tuple-unpack mismatch | **CRITICAL** | **Confirmed (100%)** | `src/classification/benchmark.py:L345-348` vs `src/classification/multilabel.py:L41, L60-66` `[VERIFIED]` |
| **R-02** | **Leakage / ML** | `FORBIDDEN_MODEL_COLUMNS` omits 17 canonical & cache columns | **CRITICAL** | **High** | `src/preprocessing/dataset_builder.py:L21-49` vs `base_adapter.py` / `pipeline.py` `[VERIFIED]` |
| **R-03** | **Git / Repo** | Incomplete `.gitignore` leaks multi-hundred-MB datasets into Git history | **HIGH** | **Occurred** | `.gitignore:L13-34` missed `data/backup/`; commit `73f7ac2` tracked `951 MB` `features.csv` & GTZAN binaries `[VERIFIED]` |
| **R-04** | **Legal / Release** | `package_release.py` can bundle copyright-unclear GTZAN `.tar.gz`/`.wav` & caches | **CRITICAL** | **High** | `scripts/package_release.py:L40, L58` excludes `.tar`/`.mp3`, NOT `.gz`, `.zip`, `.parquet`, `.npz`, `.joblib`, or `data/backup/` `[VERIFIED]` |
| **R-05** | **Governance / Legal** | Spotify / Echo Nest & restrictive CC (`ND`, `NC`, `Sampling+`) contamination | **HIGH** | **High** | `OpenMIC` Spotify sponsorship, `MSD` Echo Nest descriptors, `MTT` Echo Nest add-on, `FMA`/`FSD50K` mixed per-track CC `[VERIFIED]` |
| **R-06** | **Leakage / ML** | Cross-dataset duplication (`DEAM` <-> `FMA`/`MTG`; `OpenMIC` <-> `FMA`) & leaky upstream splits | **HIGH** | **High** | `DEAM metadata.zip` uses FMA/Jamendo; `OpenMIC` from FMA; `MTT` `0-b/c/d-f` leaks `45` artists `[VERIFIED]` |
| **R-07** | **Audio / MIR Validity** | Uncontrolled `16 kHz` upsampling, sub-1s clips rejected, macOS `._*` sidecars, invalid tempo | **HIGH** | **High** | `MTT`/`NSynth` `16 kHz` (`8 kHz` Nyquist); `FSD50K` `0.3s` < `MIN_DURATION_SECONDS=1.0`; `1,000` `._*` in GTZAN `[VERIFIED]` |
| **R-08** | **ML Target Semantics** | Treating `OpenMIC-2018` sparse missing labels as hard negatives or merging incompatible taxonomies | **HIGH** | **High** | `OpenMIC` sparse matrix (~`41k` observations / `400k` cells); mixing `GTZAN`/`FMA`/`AudioSet` labels invalid `[DOCUMENTED]` |
| **R-09** | **Storage / Ops** | Local disk exhaustion (`42.17 GiB` free), Windows split-ZIP crashes, MIRG slow server throttling | **HIGH** | **High** | `FSD50K` `~57 GiB` peak, `NSynth` `~73 GiB`, `FMA Medium` `44.4 GiB` peak; `zipfile` fails `.z01`; MIRG `~0.16–0.30 MB/s` `[VERIFIED]` |
| **R-10** | **Availability / Supply** | Upstream URL rot, Cloudflare/YouTube blocks, and missing upstream checksum manifests | **MEDIUM** | **Confirmed** | Legacy GTZAN timeout, GCS NSynth `404`, MSD Echo Nest NXDOMAIN, Discogs Cloudflare `403`, Freesound `401`, no hash files on DEAM/NSynth/MTT `[VERIFIED]` |
| **R-11** | **UI / Cloud CI** | `1 GiB` Streamlit RAM OOM on monolithic `.npz` / `NAV_PAGES == 15` / dependency-sync CI failure | **HIGH** | **High** | `tests/unit/test_localization_vi.py:L23,57,75`; `test_cloud_deployment_readiness.py:L62-97`; `mel_spectrograms.npz` single-file load `[VERIFIED]` |
| **R-12** | **Scientific Ethics** | Conflating `DEAM` acoustic V/A emotion predictions with clinical mental-health inference or synthetic users | **MEDIUM** | **Medium** | `src/listener_analytics/privacy.py` & `docs/LISTENER_TRENDS_METHODOLOGY.md` `[VERIFIED]` |

---

## Detailed Risk Analysis & Mitigations

### R-01 — Multi-Label Benchmark Runtime Crash (`benchmark.py` vs `multilabel.py`) `[VERIFIED]`
- **Evidence:** `src/classification/benchmark.py:L345-348` passes `max_genres=top_k_tags` (`src/classification/multilabel.py:L41` defines `top_k`) and unpacks `y_train, label_names = encode_multilabel_targets(...)` (which returns a 3-tuple `(Y, mlb, non_empty_mask)` at `multilabel.py:L60, L66`).
- **Impact:** Any multi-label dataset (`MagnaTagATune`, `MTG-Jamendo`, `FSD50K`) immediately fails during `run_ml_benchmark()` execution unless bypassed or using another code path.
- **Mitigation:** Repair `benchmark.py:L345-348` to align parameter names (`top_k`), handle the 3-tuple return (`non_empty_mask` applied to `X_train`/`X_val`/`X_test`), and isolate dense vs masked multi-label paths cleanly behind unit/integration tests before Phase 3 multi-label runs.

### R-02 — Incomplete `FORBIDDEN_MODEL_COLUMNS` Allowlist/Blocklist `[VERIFIED]`
- **Evidence:** `src/preprocessing/dataset_builder.py:L21-49` omits 17 non-feature columns emitted by `STANDARD_METADATA_COLUMNS` (`base_adapter.py:L24-40`) and `extract_dataset_features()` (`pipeline.py:L226+`): `dataset_id`, `title`, `audio_path`, `audio_sha256`, `audio_size_bytes`, `native_sample_rate_hz`, `target_sample_rate_hz`, `task_type`, `taxonomy_name`, `target_labels`, `primary_label`, `license_info`, `is_corrupted`, `corruption_reason`, `cache_schema_version`, `tempo_reliable`, `tempo_stability_score`.
- **Impact:** Future numeric metadata (`audio_size_bytes`, `native_sample_rate_hz`, numeric flags) could leak recording identity, source dataset, or target encodings directly into ML models.
- **Mitigation:** Switch `dataset_builder.py` to a strict **positive allowlist of verified acoustic feature names (`FEATURE_COLUMNS_V2`)** PLUS an expanded `FORBIDDEN_MODEL_COLUMNS` regression check in `tests/leakage/test_split_leakage.py`.

### R-03 & R-04 — `.gitignore` Tracking Leak + `package_release.py` Archive Hazard `[VERIFIED]`
- **Evidence:**
  - `.gitignore:L13-34` uses shallow glob patterns (`data/processed/*.parquet`, `models/experiments/*.json`) and does NOT ignore `data/backup/`, `data/processed/cache/`, or nested `models/experiments/*/`. Consequently local commit `73f7ac2` tracked `features.csv` (`951,117,185` B) and GTZAN `.wav`/`.tar.gz` binaries.
  - `scripts/package_release.py:L40, L58` defines `EXCLUDED_EXTENSIONS = {".pyc", ".pyo", ".pyd", ".log", ".tar", ".mp3"}`, missing `.gz` (`genres.tar.gz`!), `.zip` (`fma_metadata.zip`), `.wav`, `.ogg`, `.parquet`, `.npz`, `.joblib`, and `EXCLUDED_REL_PREFIXES` omits `data/backup/`.
- **Impact:** Git pushes exceed GitHub's `100 MB` blob limit; running `package_release.py` risks redistributing copyright-unclear GTZAN audio & multi-GB datasets.
- **Mitigation:** Fix `.gitignore` and `package_release.py` extension/prefix allowlists in Phase 2A BEFORE pulling any new multi-source data; owner will separately decide how to clean `73f7ac2` Git tracking outside `D:\CSA\MusicScope AI`'s read-only audit scope.

### R-05 — Policy & License Compliance Failures (Spotify / Echo Nest / ND / NC / Sampling+) `[VERIFIED]`
- **Evidence:** Verified upstream metadata confirms: `OpenMIC-2018` received Spotify annotation sponsorship; `MSD` contains 2011 Echo Nest descriptors (company later acquired by Spotify); `MagnaTagATune` page hosts optional Echo Nest API 1.0 downloads; `FMA` & `FSD50K` mix permissive (`CC0`, `CC BY`) and restrictive (`CC BY-NC`, `CC BY-ND`, `CC Sampling+`) licenses per track/clip; `GTZAN` has no clear copyright license.
- **Impact:** Accidental policy violation or deployment of non-commercial/unclear-copyright assets in public/commercial environments.
- **Mitigation:** Mandatory `LicenseValidator` gate with explicit written owner policy rulings on (a) `OpenMIC-2018` sponsorship, (b) `MSD` pre-2014 Echo Nest ban confirmation (`RECOMMENDED: keep BLOCKED`), and (c) strict per-track CC filtering (`exclude BY-ND, BY-NC-ND, Sampling+`).

### R-06 — Cross-Source Identity Overlap & Upstream Split Leakage `[VERIFIED]`
- **Evidence:** `DEAM` curates excerpts from `MTG-Jamendo`, `FMA`, and `MedleyDB`; `OpenMIC-2018` slices `10s` clips directly from `FMA`; `MagnaTagATune` standard folder split `0-b/c/d-f` leaks `45` artists across splits (`magnatagatune_adapter.py`); `GTZAN` has `0` `artist_id` fields and `14` byte-duplicate WAV pairs (`1` cross-genre `metal.00058 == rock.00016`).
- **Impact:** Inflated evaluation metrics when testing cross-corpus models or trusting default `MTT`/`GTZAN` partitions.
- **Mitigation:** Build `DeduplicationEngine` with exact SHA-256 + metadata crosswalk (`cross_source_cluster_id`) and enforce artist-disjoint `SplitManager` with explicit `NO_ARTIST_METADATA_CAUTION` badge on GTZAN.

### R-07 — Sample-Rate Nyquist Artifacts, Clip Duration Mismatch & Sidecar Pollution `[VERIFIED]`
- **Evidence:** `MagnaTagATune` and `NSynth` are native `16 kHz` (`Nyquist = 8 kHz`), while `FMA`, `DEAM`, `OpenMIC`, `FSD50K` are `44.1 kHz` (`Nyquist = 22.05 kHz`); `FSD50K` clips span `0.3s–30s` (rejected by `MIN_DURATION_SECONDS = 1.0` in `src/audio/validator.py`); `GTZAN` contains `1,000` macOS `._*` AppleDouble files.
- **Impact:** Models trained across mixed sample rates can cheat by classifying Nyquist bandwidth cutoffs instead of musical timbre; valid short FSD50K sound events fail validation; tempo features misbehave on `4s` notes (`NSynth`).
- **Mitigation:** Pre-filter `._*` hidden sidecars, introduce task-specific `ValidationProfile` (`min_duration_sec=0.2` for events), preserve `native_sample_rate_hz`, disable `tempo` cleanly on sustained-note/short clips, and never compare cross-corpus spectral rolloff without unifying low-pass bandwidth (`16 kHz`).

### R-08 — Target Semantic Corruption (`OpenMIC` Sparse Mask & Taxonomy Merging) `[DOCUMENTED]`
- **Evidence:** `OpenMIC-2018` provides partial positive/negative crowd labels (`~41,000` observations across `400,000` pairs) where unobserved entries are NOT negatives; audio event ontologies (`AudioSet`/`FSD50K` 200–527 classes) and emotion regression (`DEAM` V/A) are mathematically incompatible with single-label genres (`GTZAN`/`FMA`).
- **Impact:** Merging labels or treating missing masks as zeros produces scientifically invalid benchmarks.
- **Mitigation:** Keep all 6 ML task pipelines isolated; enforce `(Y, obs_mask)` masked losses (`loss * obs_mask`) exclusively for OpenMIC if approved.

### R-09 & R-10 — Storage Overflow, Windows Split-ZIP Failures, Throttling & Link Rot `[VERIFIED]`
- **Evidence:** Only `42.17 GiB` free on `D:`. `NSynth Full` (`~73 GiB` unpack), `FSD50K Full` (`~57 GiB` peak), `FMA Medium+` (`44–880 GiB`), `Wikidata Dump` (`>1.5 TB`), `Discogs XML` (`>80–120 GiB`) exceed local disk. Python stdlib `zipfile` fails on `.z01..z05` (`FSD50K`); `mirg.city.ac.uk` streams at `0.16–0.30 MB/s`; legacy GTZAN/NSynth/MSD URLs time out or `404`; Discogs returns Cloudflare `403`. No SHA-256 manifest files ship on DEAM/NSynth/MTT HTTP directories.
- **Mitigation:** Enforce Tier 1 local storage discipline (`DEAM` + `FMA Small` + `NSynth valid+test` + optional `MagnaTagATune`), require `>= 10 GiB` OS buffer, implement resumable HTTP download + `7z` split-ZIP support + local immutable SHA-256 capture on first verified download.

### R-11 & R-12 — Streamlit CI Contracts, Container OOM & Ethical Disclosure `[VERIFIED]`
- **Evidence:** `tests/unit/test_localization_vi.py` strictly asserts `NAV_PAGES == 15` and `PAGE_TEXT == 15`; `test_cloud_deployment_readiness.py` + `test_platform_security_phase8_3.py` enforce `requirements.txt == pyproject.toml` dependency alignment and XSS/upload guards; Streamlit Cloud containers run near `~1 GiB` RAM; `DEAM` models music emotion, NOT clinical listener diagnostics.
- **Mitigation:** Embed multi-source views cleanly inside the existing 15 routes, keep optional heavy ML libraries (`torch`, `tensorflow`, `h5py`) offline/lazy-imported, shard `Mel` caches, deploy summary-only reports to Streamlit Cloud, and preserve strict Vietnamese ethical disclaimers on emotion analytics.
