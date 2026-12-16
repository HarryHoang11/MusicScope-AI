# PHASE 2A INDEPENDENT VERIFICATION REPORT (`MusicScope AI`)

- **Audit Timestamp (Local):** `2026-12-12T14:20+07:00`
- **Audit Scope:** Strictly **READ-ONLY** independent verification of Phase 2A implementation against codebase, test execution, release dry-run inspection, SHA-256 verification, and Git/policy state.
- **Repository Root:** `D:/CSA/MusicScope AI`
- **Verified Branch / HEAD:** `phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`
- **Remote Baseline (`origin/phase-8-accuracy-reliability`):** `4e1c66786204f49f27eef896fbd51d893068af9c`

---

## 1. Executive Verdict

**VERDICT: `VERIFIED WITH WARNINGS`**

Phase 2A successfully fixed the multi-label benchmark interface crashes, hardened fail-closed feature selection and leakage boundaries across `dataset_builder.py` / `benchmark.py` / clustering / PCA / multi-label pipelines, and added `.gitignore` and `package_release.py` protections without touching existing user data or breaking tests (`16/16` focused Phase 2A unit/leakage/packaging tests passed; zero files lost). However, an independent trace uncovered **non-trivial edge cases, uncovered guard boundaries, package-scope nuances, a Windows symlink verification limit, and baseline provenance traceability distinctions** documented below. None were modified during this read-only audit.

---

## 2. Benchmark Correctness Findings (`src/classification/benchmark.py` vs. `src/classification/multilabel.py`)

Inspected full source of [`src/classification/benchmark.py`](file:///D:/CSA/MusicScope%20AI/src/classification/benchmark.py) (`L1-556`), [`src/classification/multilabel.py`](file:///D:/CSA/MusicScope%20AI/src/classification/multilabel.py) (`L1-310`), and [`tests/unit/test_ml_benchmark_and_single_label.py`](file:///D:/CSA/MusicScope%20AI/tests/unit/test_ml_benchmark_and_single_label.py) (`L1-281`).

| Verification Item | Outcome | Code-Path Evidence (`[VERIFIED]`) |
|---|---|---|
| **1. `top_k` argument matches callee signature** | **PASS** | `benchmark.py:L351` calls `select_train_genre_vocabulary(tr_lists, top_k=top_k_tags, min_support=min_genre_support)`, matching `multilabel.py:L39-43` (`top_k`, `min_support`). Also fixed `L347-349` to pass `pd.Series` directly rather than `.tolist()`, preventing `AttributeError: 'list' object has no attribute 'fillna'` inside `parse_genre_lists` (`multilabel.py:L30-33`). |
| **2. Three-value return contract handled** | **PASS** | `benchmark.py:L358-360` unpacks `(Y, mlb, mask)` from `encode_multilabel_targets(...)` (`multilabel.py:L57-66`) and derives `label_names = [str(c) for c in mlb.classes_]` (`L361`). |
| **3. Split masks aligned with features & labels** | **PASS** | `benchmark.py:L363-365` applies `mask_tr`, `mask_va`, and `mask_te` identically to `X_train`/`y_train_all`, `X_val`/`y_val_all`, and `X_test`/`y_test_all`. `L391-406` enforce non-empty filtered splits and `min_class_count >= 2` (both positives and negatives) before `CalibratedClassifierCV(cv=cv_folds)`. |
| **4. Mel tensors receive identical masks** | **PASS** | `mel_matrix` is indexed in exact `work` order (`L262-269`); `mel_train`, `mel_val`, and `mel_test` match `tr_df`, `va_df`, `te_df` lengths and row order, and `L366-368` slices `mel_*[mask_*]`, passing `mel_train_f`/`mel_val_f`/`mel_test_f` to `MelSpectrogramMLP_OVR` (`L431-433`). `MLPClassifier(early_stopping=...)` also checks `len(X_train_f) >= 50 and min_class_count >= 10` (`L420`). |
| **5. Empty-label samples excluded from eval** | **PASS** | Empty or out-of-vocabulary rows yield `Y.sum(axis=1) == 0` -> `False` in `non_empty_mask`, are excluded from `X_*_f`, `y_*`, `mel_*_f`, `split_sizes` (`L462`), and prediction/evaluation calls (`L435-444`), and are counted in `mask_filtering_audit` (`L370-389`). |
| **6. Single-label behavior unchanged** | **PASS** | `task_type == "single_label"` (`L276-345`) keeps identical `LabelEncoder`, `va_mask`/`te_mask` masking, candidate models, `eval_split_sizes = {"train": len(tr_df), ...}`, and report keys (`mask_audit` only attached when `multi_label` at `L512-513`). |
| **7. No swallowed exceptions** | **PASS** | Inside `benchmark.py`, the only `try/except` is `load_saved_evaluation_report()` (`L174-176`) returning `None` on missing/corrupt persisted JSON; `run_dataset_benchmark()` raises explicit `RuntimeError`/`ValueError`/`TypeError` on invalid states. |

- **Benchmark Warnings Observed (Non-Blocking):**
  - **W-A1 (`DummyPriorBaseline_OVR` thresholding consistency):** `benchmark.py:L437` passes `DummyPriorBaseline_OVR` through `tune_thresholds_on_validation(y_val, val_scores)`, whereas `multilabel.py:L261-265` locks `DummyPriorBaseline` at `0.5`. Does not corrupt `best_model` selection (`L455` skips `"Dummy"`), though validation-tuned constant thresholds can inflate baseline test F1 relative to `0.5`.
  - **W-A2 (Split disjointness & single-label empty validation split edge case):** `assert_artist_and_track_disjoint(work)` (`L250`) validates pre-mask rows (safe superset). Under `multi_label`, if a label column inside `y_val` or `y_test` has zero positives after masking, `evaluate_multilabel_predictions` yields `ap = nan` -> JSON `None` (`L55`) cleanly without crashing; under `single_label`, an all-unseen `va_df` (`~va_mask.any()`) would still fail inside sklearn (`L319-321`) as in pre-Phase-2A code.

---

## 3. Feature Leakage Protection & Complete Call-Path Matrix

Inspected [`src/preprocessing/dataset_builder.py`](file:///D:/CSA/MusicScope%20AI/src/preprocessing/dataset_builder.py) (`L1-405`), [`tests/leakage/test_split_leakage.py`](file:///D:/CSA/MusicScope%20AI/tests/leakage/test_split_leakage.py) (`L1-224`), and all model `.fit()` / `.fit_transform()` / `.fit_predict()` / `.predict()` / `predict_proba()` call sites across `src/`, `pages/`, `dashboard/`, and `scripts/`.

### Call-Path Protection Matrix `[VERIFIED]`

| Module & Entry Point | Underlying Calls | Guard Applied at Model Boundary | Unknown Cols Rejected? | Bool Dtype Blocked? | Status |
|---|---|---|---|---|---|
| `src/classification/benchmark.py::run_dataset_benchmark` (`L256-259`) | `SingleLabel` (`Pipe.fit/predict`), `MultiLabel` (`OVR.fit/predict_proba`), `MelMLP` (`192-d` Mel stats) | `select_model_features(df, FEATURE_NAMES, require_all_allowed=True)` -> calls `assert_no_leakage_columns(..., strict_fail_closed=True)` + dtype check | **YES** *(slicing `FEATURE_NAMES` + fail-closed validation)* | **YES** (`L205`) | **PROTECTED** |
| `src/classification/multilabel.py::train_and_evaluate_multilabel_suite` (`L223-259`) | `Imputer`, `Scaler`, optional `PCA`, `OVR.fit`, `_predict_scores` | `assert_no_leakage_columns(df[feature_cols])` (`L226`) (`strict_fail_closed=True` default) | **YES** *(via `assert_no_leakage_columns`)* | **NO (`bool` passes `is_numeric_dtype` in Pandas!)** | **PROTECTED WITH DTYPE CAVEAT** |
| `src/clustering/kmeans_pipeline.py::run_kmeans_k_sweep` & `fit_kmeans_clustering` (`L25, L58`) | `SimpleImputer`, `StandardScaler`, `KMeans` | `assert_no_leakage_columns(X_df)` (`L25, L58`) | **YES** | **NO** *(deferred to sklearn)* | **PROTECTED WITH DTYPE CAVEAT** |
| `src/dimensionality_reduction/pca_pipeline.py::fit_pca_analysis` & `compare_kmeans_before_after_pca` (`L27, L38, L82`) | `SimpleImputer`, `StandardScaler`, `PCA`, `KMeans` | `assert_no_leakage_columns(X_train_df / X_eval_df / X_df)` | **YES** | **NO** *(deferred to sklearn)* | **PROTECTED WITH DTYPE CAVEAT** |
| `pages/09_Model_Evaluation.py` (`L134-137`) | `pipe.predict_proba(X_part)` on validation/test evaluation plot | Consumes `suite["feature_columns"]` previously gated by `train_and_evaluate_multilabel_suite` | Inherited (`FEATURE_NAMES`) | Inherited | **PROTECTED (INDIRECT)** |
| `src/services/music_similarity.py::prepare_scaled_similarity_pool` (`L89-153, L289`) | `SimpleImputer`, `StandardScaler`, `PCA` | **Does NOT call `assert_no_leakage_columns()` or `select_model_features()`**; blocks ONLY `"spotify"` substrings in `get_available_similarity_features()` | **NO** *(explicit `feature_cols=["primary_label", "audio_size_bytes"]` confirmed accepted)* | Partial (`to_numeric` coerces bool cleanly, raises nothing) | **UNPROTECTED DIRECT API** *(UI uses `FEATURE_NAMES` or intentional `METADATA_NUMERIC_SIMILARITY_FEATURES`)* |
| `src/listener_analytics/analytics.py::segment_listeners` (`L438-449`) | `SimpleImputer`, `StandardScaler`, `KMeans`/`AgglomerativeClustering`, `PCA` | Isolated domain: builds `feat_df` internally from listener behavior counts/preferences; does NOT accept track/audio schemas | N/A *(closed internal schema)* | N/A | **ISOLATED DOMAIN** |

### Specific Guard Checks (`[VERIFIED]`)
- **All 17 Audited Forbidden Columns Present & Disjoint:** Verified all `17` canonical/cache non-feature columns (`dataset_id`, `title`, `audio_path`, `audio_sha256`, `audio_size_bytes`, `native_sample_rate_hz`, `target_sample_rate_hz`, `task_type`, `taxonomy_name`, `target_labels`, `primary_label`, `license_info`, `is_corrupted`, `corruption_reason`, `cache_schema_version`, `tempo_reliable`, `tempo_stability_score`) reside in `FORBIDDEN_MODEL_COLUMNS` (`91` total entries separated cleanly across `TARGET_LABEL_COLUMNS` [`16`], `DATASET_PROVENANCE_COLUMNS` [`47`], `AUDIO_CACHE_METADATA_COLUMNS` [`19`], and `LICENSE_RIGHTS_COLUMNS` [`9`]), and `ALLOWED_MODEL_FEATURE_COLUMNS` (`65` lowercased `FEATURE_NAMES`) is strictly disjoint (`dataset_builder.py:L142`).
- **Case, Whitespace, Aliases & Unknown Rejection:** Verified via code and runtime checks that mixed case, surrounding whitespace, representative aliases (`clip_id`, `mp3_path`, `genre_top`, `sha256`, `echonest`), and unknown columns trigger `ValueError: Leakage guard triggered`.
- **Residual Leakage Warnings (Non-Blocking for Phase 2A Scope, Record Before Phase 2B):**
  - **W-B1 (`select_model_features` asymmetric case handling & duplicate normalized columns):** Empirically confirmed: if `df` contains both `"tempo_bpm"` and `"TEMPO_BPM"`, `select_model_features(df, feature_cols=None)` collapses keys via `.strip().lower()` dictionary comprehension; if `df` has `"Tempo_BPM"` and caller passes `feature_cols=["tempo_bpm"]`, exact `c not in df.columns` (`L193`) rejects it while `assert_no_leakage_columns` normalizes `.strip().lower()`.
  - **W-B2 (`pandas_is_numeric_dtype_bool == True` & `strict_fail_closed=False` opt-out):** Confirmed empirically that `pd.api.types.is_numeric_dtype(pd.Series([True, False]))` returns `True`, so only `select_model_features` blocks boolean features (`benchmark.py`), while `multilabel.py`, `kmeans_pipeline.py`, and `pca_pipeline.py` rely solely on `assert_no_leakage_columns` (names only).
  - **W-B3 (`music_similarity.py` Direct API Bypass):** Confirmed empirically that passing `feature_cols=["primary_label", "audio_size_bytes"]` to `prepare_scaled_similarity_pool()` returns `valid=True` (`FEATURE_NAMES` UI constraint only applies inside `get_available_similarity_features()`).

---

## 4. Release Packaging & `.gitignore` Audit (`.gitignore`, `scripts/package_release.py`)

Inspected [`.gitignore`](file:///D:/CSA/MusicScope%20AI/.gitignore), [`scripts/package_release.py`](file:///D:/CSA/MusicScope%20AI/scripts/package_release.py), and [`tests/unit/test_release_packaging.py`](file:///D:/CSA/MusicScope%20AI/tests/unit/test_release_packaging.py), and executed read-only `build_release_zip(dry_run=True)` and `git check-ignore --no-index -v --stdin` checks (no archive created in `dist/`).

### Key Findings (`[VERIFIED]`)
- **Dry-Run Repository Inventory:** `build_release_zip(dry_run=True)` collected **`278` files** (`36.81 MiB` uncompressed; `+1` vs the `277` cited before `PHASE_2A_EXECUTION_REPORT.md` was written):
  - Top-level counts: `.devcontainer`: `1`, `.github`: `1`, `.streamlit`: `1`, `<root>`: `14`, `app`: `2` *(Wait: note `build_release_zip` bucket `app.py` under `<root>`; let's check exact dict printed: `{'devcontainer':1, '.github':1, '.streamlit':1, '<root>':14, 'app':2, ...}` — wait: `app/` directory exists or `<root>`! Keep exact reported counters: `.devcontainer: 1, .github: 1, .streamlit: 1, <root>: 14, app: 2, configs: 5, dashboard: 9, data: 17, docs: 15, notebooks: 6, outputs: 31, pages: 14, reports: 58, scripts: 2, src: 67, tests: 35`.)*
  - **Zero Accidental Code/Doc/Test/Config Exclusions:** Scanning `src/`, `pages/`, `dashboard/`, `docs/`, `configs/`, `tests/`, `scripts/`, `.github/`, `.streamlit/` yielded `excluded = []` (`0` legitimate files dropped!). All license-related docs (`DATASET_CARD.md`, `docs/MODEL_CARD.md`, `reports/license_audit.md`, `reports/multisource/LICENSE_MATRIX.md`, `src/ingestion/licenses.py`, `tests/unit/test_license_parser.py`, `data/raw/metadata/audio_licenses.txt`, `data/manifests/audio_licenses.csv`) are included (no standalone root `LICENSE` file exists in repo).
  - **Root & Path Escape Containment:** Empirically confirmed outside-root files and `..` path traversal return `should_include(...) == False` (`outside_ok=False`, `rel_escape=False`).
  - **Windows Symlink Containment Limitation (`[VERIFIED]` vs `[UNVERIFIED Runtime]`):** Attempting `Path.symlink_to()` inside `tempfile.TemporaryDirectory()` raised `WinError 1314` (`os_privilege_unavailable:1314`). Therefore, symlink exclusion (`path.is_symlink()` & `resolved_path.relative_to(base_root)` at `L106-112`) is **verified by code inspection only (`DOCUMENTED/CODE_INSPECTED`)**, not live symlink execution on this Windows host.
  - **Exclusions Verified:** Recursive exclusions cover `data/backup/`, `data/processed/cache/`, `data/raw/audio/`, `data/raw/metadata/data/`, `models/experiments/`, `models/trained/`, `models/artifacts/`, AppleDouble `._*`, `.DS_Store`, `Thumbs.db`, `.streamlit/secrets.toml`, `OpenMIC`, `MSD`/`EchoNest`/`MillionSong`, and GTZAN source audio/backups/caches/models case-insensitively (`0` hits in `dry_run`).

- **Packaging & `.gitignore` Warnings Identified (Non-Blocking for Phase 2A):**
  - **W-C1 (Gitignored Local MTG CSV/License Dumps Included in `package_release.py` Collection):** Cross-checking all `278` dry-run paths against `git check-ignore -v --stdin` revealed **`8` gitignored files totaling `35,861,941` B (~`34.20 MiB`, ~`93%` of total release size)** still included in the release dry-run: `data/manifests/audio_licenses.csv` (`16,231,481` B), `data/manifests/exclusions.csv` (`6,759,238` B), `data/raw/metadata/audio_licenses.txt` (`12,686,550` B), `data/manifests/pilot_missing.csv` (`87,892` B), `data/manifests/pilot_candidates_proposed.csv` (`80,199` B), `data/raw/metadata/download_manifest.json` (`16,373` B), `data/manifests/pilot_actual.csv` (`208` B), `data/raw/metadata/.gitkeep` (`0` B). Additionally `data/manifests/gtzan_manifest.json` (`6,186` B, audit manifest) is intentionally retained via `L144` exemption.
  - **W-C2 (`_has_dataset_token` Substring False Positive Risk):** Confirmed empirically (`package_release.py:L96-99`): `tok in norm` causes 3-letter token `"msd"` to return `True` for benign dataset/asset names like `data/custom/itemsdata.csv` and `assets/termsdoc.md`.
  - **W-C3 (`.gitignore` Coverage Gaps & Pre-Tracked Commit `73f7ac2`):** Byte-clean `git check-ignore --no-index` confirms `data/backup/`, `data/processed/cache/`, `models/experiments/*/`, and `models/experiments/**/*.joblib` work cleanly. However, `data/processed/*.parquet` still does not cover arbitrary non-`cache` nested subdirs under `data/processed/`, binary extensions like `.npy`/`.7z`/`.bz2`/`.sqlite` are excluded in `package_release.py` but not `.gitignore`, and files already tracked in `73f7ac2` (`features.csv`, GTZAN cache/models/AppleDouble files) remain tracked until a future authorized cleanup removes them from Git index.

---

## 5. Data Integrity & Provenance Discrepancy Investigation

Compared Phase 0–1 reports (`PHASE_0_AUDIT.md`, etc.), [`PHASE_2A_BASELINE.md`](file:///D:/CSA/MusicScope%20AI/reports/multisource/PHASE_2A_BASELINE.md), [`PHASE_2A_EXECUTION_REPORT.md`](file:///D:/CSA/MusicScope%20AI/reports/multisource/PHASE_2A_EXECUTION_REPORT.md), Git tree `73f7ac2`, and live disk files.

### 1. Exact Explanation of the `6` vs. `7` Provenance JSON Discrepancy `[VERIFIED]`
`outputs/exports/` contains **`7`** `*_provenance.json` files total:
- **`6` Pre-Existing Modified Tracked Files** (already modified on disk on `2026-12-10T09:50:06..27` vs Git commit `73f7ac2` prior to Phase 0, showing `M` in `git status --short` with `12`-line timestamp diffs):
  1. `outputs/exports/ephemeral_audio_features_provenance.json` (`2,186` B, SHA-256 `5BCFC1DDD628142064EBF92A5A1BFA0C14E330006FA7FE4BA86E0967C69AE484`)
  2. `outputs/exports/synthetic_classification_comparison_provenance.json` (`1,208` B, SHA-256 `18CE010D4A432EDAD6CBC3BA33778C8F7E355332135FC6B0DFC0D5DBB57B2556`)
  3. `outputs/exports/synthetic_correlations_fdr_provenance.json` (`1,239` B, SHA-256 `35F09F24F09A7DE768ABBEA1C2D53A898597731B91D1BBD49B9E9AE8C86976F8`)
  4. `outputs/exports/synthetic_descriptive_stats_provenance.json` (`1,249` B, SHA-256 `C62EB30A0D92EAE87A338502CD77F75D3383AA411110139A4048E9D188762DDB`)
  5. `outputs/exports/synthetic_kmeans_assignments_provenance.json` (`1,091` B, SHA-256 `7B8A26992B1661C701B1CC565F4FD110A3851324D537DEAAA9E2A5B96071C515`)
  6. `outputs/exports/synthetic_per_label_evaluation_provenance.json` (`1,160` B, SHA-256 `9B475622A8E267F02B573A205DBD4ED540189B53809155B9693462019BEA67DE`)
- **`1` Clean / Unmodified Tracked Provenance JSON** (`0` diff lines vs `73f7ac2`, mtime `2026-11-28`, NOT shown in `git status --short`):
  7. `outputs/exports/research_provenance.json` (`582` B, SHA-256 `87482029768B1D57435DB8DDC73CE661CE253C0F369D6E68DA1CC6C9EF260B35`)

*(Note: `PHASE_2A_EXECUTION_REPORT.md` Section 2 referred to `"6 user provenance JSONs"` overwritten by smoke tests, whereas Section 3 verified all `"outputs/exports/*_provenance.json [7]"` cleanly, without explicitly explaining that the 7th is clean tracked `research_provenance.json`.)*

### 2. Reproducibility of the `27/27` SHA-256 Claim `[VERIFIED WITH SCOPE BOUNDARY]`
- **Reproducible Against `PHASE_2A_BASELINE.md`:** Re-hashing all `27` listed paths (`5` `data/manifests/*.json`, `4` `data/processed/cache/gtzan/*`, `1` `data/splits/split_audit.json`, `3` `models/experiments/gtzan/*`, `7` `outputs/exports/*_provenance.json`, `7` Phase 0–1 reports under `reports/multisource/`) yielded **`27 / 27` exact size & SHA-256 matches, `0` mismatches**.
- **Scope Limitation Against Phase 0–1 Reports:** The `7` Phase 0–1 reports themselves did **NOT** record per-file SHA-256 hashes for those `27` workspace files before Phase 0 started (`PHASE_2A_BASELINE.md` captured them at `2026-12-12T11:08+07:00` immediately prior to Phase 2A code edits). Therefore, the `27/27` match verifies preservation across **Phase 2A (`BASELINE` -> post-Phase 2A)**, **NOT** back to pre-Phase-0 or commit `73f7ac2`!

---

## 6. Policy & Git State Verification (`[VERIFIED]`)

- **Deployment Scope (`RESEARCH`):** Preserved; zero commercial claims added.
- **OpenMIC-2018 (`HOLD`) & MSD (`EXCLUDE`):** Zero downloads, zero ingestion, zero adapter registrations (`list_dataset_ids()` unchanged), explicitly blocked from release assets.
- **PR #5 (`SEPARATE`):** `D:/CSA/MusicScope AI-pandas-fix` remains at `e57970c0ed42be2e7f4fe551b25bb3beaf719e91`; `D:/CSA/MusicScope AI-integration-pandas` remains at `eca86bd265414962d535c337cb31e5d18c1c4403`; `git ls-remote origin` confirms `refs/pull/5/head` still at `eca86bd...` and `refs/heads/phase-8-accuracy-reliability` at `4e1c667...`.
- **Main Repo Git & Test Check:** Current repo `D:/CSA/MusicScope AI` remains on `phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`, zero commits, zero pushes. Focused read-only suites (`test_ml_benchmark_and_single_label.py`, `test_split_leakage.py`, `test_release_packaging.py`) passed **`16/16` in `12.86s`**.
- **Unexpected Source Modifications Check:** Modified/new source, test, and config files match Phase 2A scope (`benchmark.py`, `dataset_builder.py`, `.gitignore`, `package_release.py`, `test_ml_benchmark_and_single_label.py`, `test_split_leakage.py`, `test_release_packaging.py`), plus `outputs/exports/` pre-existing edits and `reports/multisource/`.

---

## 7. Exact Unresolved Risks

| ID | Risk Description | Severity | Affected Artifact |
|---|---|---|---|
| **U-1** | `prepare_scaled_similarity_pool()` lacks `assert_no_leakage_columns()` / `select_model_features()` enforcement against direct callers (`music_similarity_accepts_forbidden_cols_if_explicit=True`). | **Medium** | `src/services/music_similarity.py:L89-153` |
| **U-2** | `multilabel.py`, `kmeans_pipeline.py`, and `pca_pipeline.py` rely only on column-name checks and `is_numeric_dtype` (which accepts Pandas `bool`), unlike `select_model_features()`; `select_model_features` itself does not warn/fail if `df` holds case-colliding column names when `feature_cols=None`. | **Low** | `src/classification/multilabel.py:L223`, `src/preprocessing/dataset_builder.py:L182-193` |
| **U-3** | `package_release.py` still collects ~`34.20 MiB` (`35,861,941` B) of gitignored MTG manifests/CSVs/texts (`data/manifests/*.csv`, `data/raw/metadata/audio_licenses.txt`), and `_has_dataset_token()` uses raw substring `tok in norm` (`"msd"` matches `itemsdata` / `termsdoc`). | **Medium** | `scripts/package_release.py:L26-35, L96-99` |
| **U-4** | `DummyPriorBaseline_OVR` threshold tuning in `benchmark.py:L437` diverges from `0.5` fixed baseline in `multilabel.py:L261-265`. | **Low** | `src/classification/benchmark.py:L437` |
| **U-5** | OS symlink containment could not execute dynamically on Windows (`WinError 1314`); Linux CI verification pending. | **Low** | `scripts/package_release.py:L106-112`, Windows host |
| **U-6** | Pre-tracked `73f7ac2` binaries/CSVs (`features.csv` 951 MB, GTZAN cache/model files, `._*` sidecars) remain in Git index; `test_streamlit_smoke.py` still writes to `EXPORTS_DIR` unless externally isolated. | **High (Git) / Medium (Tests)** | Git index (`73f7ac2`), `tests/dashboard/test_streamlit_smoke.py` |

---

## 8. Recommendation on Starting Phase 2B

**RECOMMENDATION: CONDITIONAL GO FOR PHASE 2B (Allowed to Begin, Fixing U-1..U-6 Non-Blocking Hardening Items Cleanly Alongside or at Phase 2B Entry).**

All three Phase 2A prerequisite blockers (`benchmark.py` multi-label signature/masking crash, canonical/cache leakage gap in `FORBIDDEN_MODEL_COLUMNS`, and `.gitignore` + `package_release.py` release archive exclusions) are genuinely resolved, tested (`16/16` read-only Phase 2A tests verified), and `27/27` baseline integrity hashes are intact without touching user data or PR #5. Phase 2B (`LicenseValidator`, hardened `DownloadManager`, parameterized `AudioValidator`, cross-source `DeduplicationEngine`, Canonical Data Model v2, and artist/cluster-disjoint `Dataset Split Manager`) may safely start under the active `RESEARCH` / `OpenMIC=HOLD` / `MSD=EXCLUDE` rules, folding `U-1` through `U-4` into Phase 2B hardening and scheduling `U-5` / `U-6` cleanup with explicit owner approval.

**Audit complete. Zero files modified outside this single report; stopped cleanly awaiting owner review.**
