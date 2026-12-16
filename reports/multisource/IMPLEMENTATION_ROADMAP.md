# PHASE 1 — STAGED MULTI-SOURCE IMPLEMENTATION ROADMAP

- **Status:** Proposal awaiting explicit owner approval (**HARD STOP after Phase 0–1**). Zero application code, Git commits, downloads, or dataset deletions have been performed.

---

## Mandatory Owner Policy Decisions Before Phase 2

Before modifying code or downloading multi-source assets, the project owner must confirm four governance rulings:

1. **Deployment Scope (`Academic-Only` vs. `Commercial-Ready Subset`):**
   - *Context:* `DEAM`, `MagnaTagATune`, `MTG-Jamendo`, and `GTZAN` forbid commercial use (`NC` or unclear copyright); ONLY `NSynth (CC BY 4.0)`, `Wikidata (CC0)`, `AudioSet CSV/VGGish (CC BY 4.0)`, and filtered `CC0/CC BY` subsets of `FMA` and `FSD50K` allow commercial deployment.
2. **Spotify Financial Sponsorship Ruling for `OpenMIC-2018` (`LICENSE_REVIEW`):**
   - *Context:* OpenMIC-2018 audio is FMA Creative Commons, embeddings are Google VGGish, and Zenodo license is `CC BY 4.0`, **but** Spotify AB sponsored the 2018 annotation collection. Rule whether *"No Spotify"* bans financial annotation sponsorship (`BLOCK OpenMIC`) or bans only Spotify catalog/API/Echo Nest audio descriptors (`APPROVE OpenMIC with attribution`).
3. **Legacy Echo Nest Exemption Status for `Million Song Dataset` (`BLOCKED / LICENSE_REVIEW`):**
   - *Recommendation:* Keep **MSD EXCLUDED / BLOCKED** — zero audio files, core acoustic tables originate from The Echo Nest (acquired by Spotify), and full 280 GB archive is retired/oversized.
4. **Git Hygiene for Local Tracked Data in `73f7ac2` & PR #5 Sequencing:**
   - *Context:* Keep PR #5 (`Pandas 3.0.6` fix on separate worktree) completely untouched until merged/resolved; separately approve fixing `.gitignore` and cleaning large binaries (`features.csv` 951 MB, GTZAN `.wav`/`.tar.gz`) in a future Phase 2 cleanup branch.

---

## Phased Delivery Schedule (Do Not Proceed Without Explicit Authorization)

### Phase 2A — Security, Leakage & Packaging Prerequisite Fixes (`STOP` Gate for Code Hygiene)
*Zero large downloads; fix verified defects found in Phase 0 BEFORE ingesting new datasets.*
- **Deliverables:**
  1. Repair `src/classification/benchmark.py:L345-348` (`max_genres` -> `top_k`, unpack 3-tuple `(Y, mlb, non_empty_mask)` from `multilabel.py`).
  2. Expand `FORBIDDEN_MODEL_COLUMNS` (`src/preprocessing/dataset_builder.py:L21-49`) + enforce positive acoustic feature allowlist (`FEATURE_COLUMNS_V2`).
  3. Harden `.gitignore` (`data/backup/**`, `data/processed/cache/**`, `models/experiments/**/model_bundle.joblib`, archives `*.zip`, `*.tar*`, `*.gz`, `*.tgz`, `*.z[0-9][0-9]`, audio `*.mp3`, `*.wav`, `*.ogg`, `*.h5`, `*.tfrecord`) and patch `scripts/package_release.py` so release zips cannot leak GTZAN audio, `.gz`/`.zip`, `.parquet`, `.npz`, or `.joblib`.
  4. Re-run existing regression tests (`pytest`, `compileall`, leakage checks).

### Phase 2B — Governance, Download Manager & Canonical Schema v2 Foundation
- **Deliverables:**
  1. `LicenseValidator` (`CC0/BY/BY-SA/BY-NC/ND/Sampling+` classifier, Spotify/Echo Nest hard guard, `attribution_requirements.json` emitter) applied inside `FMAAdapter` and all new adapters.
  2. Registry schema upgrade (`configs/datasets/datasets_registry.yaml` + non-breaking extension alongside `list_dataset_ids()` so `test_dataset_adapters.py:L163` keeps passing).
  3. Hardened `DownloadManager` (`Range` resume, `0.2 MB/s` throttle resilience, binary stream join for `.zip.001..003`, `>= peak + 10 GiB` disk preflight check, host allowlist, immutable local SHA-256 verification ledger).
  4. Parameterized `AudioValidator` (`ValidationProfile`: `._*` AppleDouble skip, configurable `min_duration_seconds`, explicit `native_sample_rate_hz` & Nyquist bandwidth tracking).
  5. Cross-source `DeduplicationEngine` + `Canonical Data Model v2` (`tracks_canonical.parquet` + task-isolated target tables) + `Dataset Split Manager` enforcing `cross_source_cluster_id` + `artist_uid`.

### Phase 3 — Recommended Initial Dataset Ingestion (Tier 1 Local Footprint `<= 15 GiB` Steady-State)
*Sequential one-at-a-time pipeline (download -> checksum -> unpack -> validate -> delete archive):*
1. **Milestone 3.1 — DEAM (`~1.82 GiB` dl -> `~2.8 GiB` steady):** First new non-synthetic dataset (`1,802` songs, static & 2 Hz Valence/Arousal). Verify SHA-256 capture, cross-check Jamendo/FMA song overlap (`metadata.zip`), and isolate from synthetic listener records (`240`).
2. **Milestone 3.2 — FMA Small (`7.15 GiB` dl -> `~7.3 GiB` steady, delete zip):** Upgrade Single-Label Genre Classification (`8,000` tracks × `8` genres) using already-local artist-disjoint metadata + new per-track `LicenseValidator` filter.
3. **Milestone 3.3 — NSynth `valid + test` (`1.32 GiB` dl -> `~4.0 GiB` steady, or `~220 MiB` cache-only):** Permissive `CC BY 4.0` baseline for Monophonic Instrument Recognition (`16,774` clips, `11` families, `16 kHz` native SR, `tempo` disabled).
4. **Milestone 3.4 — MagnaTagATune Audio (`2.77 GiB` `.zip.001..003`, delete parts + combined zip after unpack -> `~3.0 GiB` steady):** Activate Multi-Label Tagging (`25,863` clips, custom artist-disjoint split replacing leaky `0-b/c/d-f`, strictly NO Echo Nest features).
5. *(Conditional Milestone 3.5 — Only if owner approves Spotify sponsorship)* **OpenMIC-2018 (`2.44 GiB` `.tgz`):** Polyphonic sparse-mask `(Y, obs_mask)` instrument adapter + FMA cross-deduplication.
6. **Lightweight Metadata Extension (`<100 MB`):** `WikidataSPARQLAdapter` (`CC0`) querying only verified artist/genre/instrument subgraphs matching active MusicScope entities (NO full 97 GiB bz2 dump).

### Phase 4 — Sharded Feature Cache & Task-Specific Feature Pipelines (`musicscope_fe_v3_sharded`)
- Refactor `src/feature_extraction/pipeline.py` so `>10k`-track Mel tensors write into chunked shards (`mel_shards/shard_*.npz` indexed by `features.parquet`) instead of a single monolithic `.npz`.
- Implement **2 Hz Windowed Acoustic Pipeline** specifically for DEAM dynamic emotion modeling (`t >= 15.0s` alignment with openSMILE validation check).
- Enforce strict sample-rate discipline (`16 kHz` native retained cleanly on `MagnaTagATune` & `NSynth`; never blindly blend `16 kHz` vs `44.1 kHz` spectral rolloffs).

### Phase 5 — Task-Isolated ML Training & Evaluation Benchmarks
*Strict separation — six isolated task evaluation reports, zero label merging:*
1. **Genre Benchmark:** `FMA Small` (vs `GTZAN` academic baseline) — Logistic Regression, Random Forest, optional XGBoost/CNN (`Macro-F1`).
2. **Multi-Label Tagging Benchmark:** `MagnaTagATune Top-50` — OneVsRest + `val`-tuned thresholds (`Macro ROC-AUC`, `PR-AUC`, `Micro/Macro-F1`).
3. **Instrument Recognition:** Separate `NSynth valid+test` (`11` family Accuracy/Macro-F1) vs gated `OpenMIC-2018` (`Masked PR-AUC` strictly masking unobserved labels).
4. **Music Emotion Regression (DEAM):** Separate Static Song V/A and Dynamic 2 Hz V/A (`Pearson r`, `R^2`, `RMSE`), cross-checked against DEAM's reference openSMILE baselines, strictly framed as descriptive acoustic emotion (never clinical mood diagnosis).
5. **Audio Event Proof-of-Concept (Optional Cloud/Phase 5B):** `AudioSet` precomputed 128-d VGGish TFRecords (`2.41 GiB`, zero YouTube downloads) and/or `FSD50K eval` (`CC0 + CC BY` subset, `lwlrap` / `mAP`).
6. **Per-Dataset Similarity & Wikidata KG Links:** Re-run `music_similarity.py` per aligned dataset (`fit_on_train_only=True`) and expose `"Acoustic Feature Similarity"` cleanly separated from `"Metadata Similarity"`.

### Phase 6 — Streamlit 15-Page UI & Export Integration (Vietnamese + Dark-Navy)
- Surface multi-source status, license compliance matrix, task selector tabs, Wikidata entity enrichment, and provenance citations strictly **inside existing `NAV_PAGES == 15` / `PAGE_TEXT == 15` routes** (`pages/01`, `02`, `03`, `06`, `07`, `13`, `14` & `dashboard/components/backup_datasets.py`).
- Preserve synthetic-listener isolation (`240` records clearly badged vs real acoustic datasets).
- Ensure Streamlit Cloud deploys with precomputed JSON reports & summary artifacts (`<50 MB` deployment footprint, `~1 GiB` RAM safe).

### Phase 7 — Final Cloud, Accessibility & Release Regression Gate
- Full pytest suite (unit + leakage + adapter + benchmark + multi-source integrity + Streamlit smoke + platform/security CI), `compileall`, `pip check`, release dry-run (`package_release.py`), and Linux / Python 3.12 compatibility validation.

---

## STOP GATE

**Execution stops here cleanly after Phase 0–1 deliverables.** Phase 2A MUST NOT start until the project owner reviews `reports/multisource/` and provides explicit approval + policy rulings on OpenMIC-2018, MSD, deployment commercial scope, and Git cleanup timing.
