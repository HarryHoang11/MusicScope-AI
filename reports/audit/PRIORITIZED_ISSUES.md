# MusicScope AI — Prioritized Issues Register (`ISS-001` .. `ISS-020`)

All 20 verified issues ordered by Severity (`Critical` → `High` → `Medium` → `Low`), each documenting the 8 mandatory audit fields.

---

### `ISS-001` — Linear Regression `train_test` Pearson `r` Sign Inversion
- **Severity:** Critical
- **Affected file/page:** `src/statistical_analysis/linear_regression.py` (`L148-151`, `L288-291`), `pages/15_Linear_Regression.py` (`L219-234, L390`)
- **Root cause:** `_compute_metrics_dict(y_true, y_pred)` calls `pearsonr(y_true, y_pred)`. In `train_test` mode, `run_simple_linear_regression` assigns `pearson_r = primary_metrics["pearson_r"]` instead of `pearsonr(x_eval[:, 0], y_eval)`. Because `y_hat = slope * x + intercept` flips sign when `slope < 0`, negative linear relationships systematically report a **positive** `+ |r|` Pearson correlation.
- **Evidence:** Direct execution on `gtzan_cache_v2` (`seed=42`):
  - `mfcc_02_mean -> spectral_centroid_mean`: `exploratory` gives `slope = -21.447462`, `pearson_r = -0.9401`; `train_test` gives `slope = -21.571747`, **`pearson_r = +0.9473`** (`exploratory_pearson_r = -0.9401`).
  - `tempo_bpm -> rms_mean`: `exploratory` gives `slope = -0.000358`, `pearson_r = -0.1137`; `train_test` gives `slope = -0.000414`, **`pearson_r = +0.0528`**.
- **Recommended solution:** Compute association Pearson `r` and `p` explicitly on `(x_eval[:, 0], y_eval)` inside `run_simple_linear_regression` (and keep `pearsonr(y_true, y_pred)` strictly labeled if needed separately as `pred_target_corr`), guaranteeing `sign(pearson_r) == sign(slope)` whenever variance > 0.
- **Expected impact:** Eliminates a critical scientific contradiction displayed in UI KPIs and persisted provenance JSONs across all negative-slope regressions.
- **Verification method:** Add unit regression tests in `tests/unit/test_linear_regression_phase15.py` asserting `pearson_r < 0` on negative-slope `train_test` inputs (`y = -2x + noise`) and matching `scipy.stats.pearsonr(x_test, y_test)`.

---

### `ISS-002` — Severe Mobile Viewport (`375x812`) Horizontal Overflow
- **Severity:** High (Critical UX)
- **Affected file/page:** `dashboard/theme.py` (`L209-221`), affecting all 16 live routes
- **Root cause:** `@media (max-width: 1080px)` enforces `min-width: 240px !important;` on `[data-testid="stHorizontalBlock"] > div`, with **no `@media (max-width: 768px)` rule** setting `flex: 1 1 100% !important; min-width: 0 !important;` to stack columns vertically, and no `max-width: 100%; overflow-x: hidden` guards on `.stPlotlyChart` / `[data-testid="stDataFrame"]` / hero titles.
- **Evidence:** Live browser measurement at `375x812` on `https://musicscope-ai.streamlit.app/Overview` measured `iframe` at `~862.4px` (`+487.4px` horizontal overflow), crushed `254.8px` plot containers, and `819.2px` plot overflow even after sidebar collapse (`final_step_51.png`).
- **Recommended solution:** Add `@media (max-width: 768px)` responsive stacking (`flex: 1 1 100% !important; min-width: 0 !important; width: 100% !important;`), bound `.main .block-container`, `.stPlotlyChart`, and DataFrame wrappers with `max-width: 100%; overflow-x: auto;`, and allow `.ms-banner` pills to wrap cleanly cleanly without pushing viewport width.
- **Expected impact:** Eliminates horizontal page scrolling on mobile (`<=375px` to `768px`) and brings platform into WCAG 2.1 `1.4.10 Reflow` compliance.
- **Verification method:** Headless/live Chromium viewport check at `375x812` and `768x1024` verifying `document.documentElement.scrollWidth <= window.innerWidth` across `app.py` and key chart/table routes (`01, 02, 06, 09, 10, 15`).

---

### `ISS-003` — Page 03 Contradiction (`failed_count = 0` vs `3`-Row Failed Table)
- **Severity:** High
- **Affected file/page:** `dashboard/components/backup_datasets.py` (`L329, L346-350`), `src/services/backup_dataset_service.py` (`L357-370`), `pages/03_Audio_Features.py` (`L57`)
- **Root cause:** KPI card at `backup_datasets.py:329` reads `failed_count` (`0`) from `cache_v2/gtzan/acoustic/extraction_status.json` (which only attempted the `984` post-quarantine tracks), while `load_failed_tracks_log("gtzan")` (`L357-370`) merges pre-extraction `quarantined_records.csv` (`jazz.00054` decode failure + `metal.00058` and `rock.00016` quarantined under `CONFLICTING_LABEL_SHA` even though audio decode shows `PASS`).
- **Evidence:** Live render and local source inspection confirm `Tệp Audio Lỗi Bị Loại = 0` immediately above `Nhật ký Lỗi Trích xuất (failed_tracks.csv — 3 bản nhạc)`.
- **Recommended solution:** Separate/clarify the two counters cleanly: e.g., show `"1 Lỗi Giải mã / 2 Trùng Nhãn Cách ly"` (or display `audio_decode_failures = 1`, `quarantined_label_conflicts = 2`, `post_quarantine_extraction_failures = 0`) and translate `FAIL_SOUNDFILE_DECODE` / `CONFLICTING_LABEL_SHA` / `PASS` columns in Vietnamese cleanly.
- **Expected impact:** Removes a confusing apparent mathematical contradiction on Page 03 and strengthens data governance clarity.
- **Verification method:** Unit test in `tests/integration/test_backup_datasets_e2e.py` asserting consistent failed/quarantined counts between KPI payload and returned log rows, plus live Page 03 inspection.

---

### `ISS-004` — Raw Sanitized Path Fragment & English Caveats Leaked on Page 01
- **Severity:** High
- **Affected file/page:** `src/services/backup_dataset_service.py` (`L25, L87-88, L189`), `dashboard/components/backup_datasets.py` (`L167-182`), `pages/01_Overview.py`
- **Root cause:** `data/manifests/gtzan_manifest.json:34` stores double-escaped Windows paths (`D:\\\\\\\\CSA\\\\\\\\MusicScope AI\\\\\\\\...`). `_WIN_PREFIX_RE` (`re.compile(r"[A-Za-z]:\\[^'\"]*?MusicScope AI\\", re.IGNORECASE)`) matches single backslashes cleanly in memory ONLY partially/fails on quad-escaped error strings before `.replace("\\", "/")`, emitting `///data////backup////gtzan////genres////jazz////jazz.00054.wav`. Furthermore, `backup_datasets.py:167-182` prints raw English strings from `man["leakage_warnings"]` and `man["notes"]` unlocalized.
- **Evidence:** Live browser text capture on Page 01 + source match at `gtzan_manifest.json:34` and `backup_dataset_service.py:25, 87-88`.
- **Recommended solution:** Normalize repeated slashes/backslashes robustly (`re.sub(r"[\\/]+", "/", ...)`), strip repository root across both forward and backslash variants before formatting corrupt-file error messages cleanly (`genres/jazz/jazz.00054.wav`), and provide a Vietnamese mapping table for GTZAN/FMA/Magna manifest `leakage_warnings` and `notes` inside `backup_datasets.py`.
- **Expected impact:** Eliminates leaked internal directory fragments and achieves complete Vietnamese UX parity on Page 01.
- **Verification method:** Unit test feeding quad-escaped `LibsndfileError` paths into `_sanitize_manifest_text` asserting no `///` / `////` / drive letters remain, plus DOM text check on Page 01.

---

### `ISS-005` — Hardcoded MTG Status Counts in `src/config.py` & Stale Page 01 Progress Text
- **Severity:** High
- **Affected file/page:** `src/config.py` (`L107-108, L133`), `pages/01_Overview.py` (`L118`)
- **Root cause:** `inspect_platform_status()` hardcodes `lic_total = 55701; lic_eligible = 36728` when `audio_licenses.csv` exists and `metadata_tracks_count = 55609` unconditionally when `metadata_available=True`. Page 01 (`L118`) hardcodes `"0/349 tệp audio cục bộ"` instead of formatting `f"{ov['locally_available_audio']}/{ov['pilot_candidates_count']}"`.
- **Evidence:** Direct code inspection of `src/config.py:104-135` and `pages/01_Overview.py:118`.
- **Recommended solution:** Derive `lic_total`, `lic_eligible`, and `metadata_tracks_count` dynamically from actual manifest/Parquet metadata counts (using fast PyArrow metadata/row-group count or cached CSV reader) with `55609`/`55701`/`36728` only when pre-computed manifest JSONs lack dynamic summaries, and parameterize `01_Overview.py:118`.
- **Expected impact:** Prevents silent status metric staleness if `audio_licenses.csv` or unified catalog files are updated.
- **Verification method:** Unit test with synthetic smaller manifest fixture in `tmp_path` verifying `inspect_platform_status` reports exact dynamic counts rather than hardcoded `55701` / `55609`.

---

### `ISS-006` — Uncached Heavy Filesystem, Adapter & Parquet Operations Across All Routes
- **Severity:** High
- **Affected file/page:** `dashboard/components/sidebar.py` (`L17-18`), `src/services/analytics_service.py` (`L41, L73`), `src/services/unified_data_service.py` (`L85, L336, L378`), `src/services/backup_dataset_service.py` (`L353, L381`), `src/services/linear_regression_service.py` (`L210`), `src/classification/gtzan_v2_trainer.py` (`L610`), `dashboard/components/backup_datasets.py` (`L45,50,55` `ttl=15`)
- **Root cause:** Only 3 helper calls in `backup_datasets.py` use `@st.cache_data` (with `ttl=15`). Every navigation or slider tweak re-runs uncached sidebar feature/POC checks, re-reads `55,609`-row Parquet tables (`0.541s`+ cold), re-merges `8,000 x 520` FMA Small Parquet on Page 15, re-runs `5.612s` adapter sweeps after `15s`, and unpickles the `36.73 MB` `model_bundle.joblib` repeatedly on Page 10.
- **Evidence:** AST/grep audit confirmed only 3 `@st.cache_data` decorators app-wide; timing probe measured `get_dataset_status_bundle = 5.612s`, `import analytics_service = 2.187s`, `get_verified_overview_metrics = 0.541s`, `import backup_dataset_service = 0.539s`.
- **Recommended solution:** Introduce thin Streamlit cache wrappers (`@st.cache_data(ttl=3600)` for static catalog/overview/regression/report readers, `@st.cache_resource` for `joblib.load(model_bundle)` and immutable adapter summaries) inside a dedicated `dashboard/cache.py` so `src/` stays framework-agnostic for CLI/pytest while UI reruns execute in `<10 ms`.
- **Expected impact:** Drastically lowers cold & warm route switch latency (target `>5x` faster reruns on Pages 01, 02, 08, 09, 10, 12, 13, 15).
- **Verification method:** Benchmark warm page reruns via Python timing harness + Streamlit `AppTest` multi-rerun timing assertions.

---

### `ISS-007` — Missing Calinski–Harabasz Index in K-Means & Rigid PCA Benchmark
- **Severity:** High
- **Affected file/page:** `src/clustering/kmeans_pipeline.py` (`L1-116`), `src/dimensionality_reduction/pca_pipeline.py`, `pages/06_KMeans_Clustering.py` (`L72, L75-79`), `pages/07_PCA_Analysis.py` (`L114`)
- **Root cause:** `kmeans_pipeline.py` computes Inertia, Silhouette, and Davies–Bouldin, omitting `calinski_harabasz_score` (which is already imported and used in `src/listener_analytics/analytics.py:16`). Page 06 caps `K`-sweep at `8` (`min(9, ...)`) rather than `K=2..10`, and Page 07 hardcodes `n_clusters=4` for before/after PCA comparison.
- **Evidence:** Full inspection of `kmeans_pipeline.py:1-116`, `pca_pipeline.py:1-108`, `pages/06_KMeans_Clustering.py:72-80`, and `pages/07_PCA_Analysis.py:114`.
- **Recommended solution:** Add `calinski_harabasz_score` cleanly to `run_kmeans_k_sweep`, `fit_kmeans_clustering`, `compare_kmeans_before_after_pca`, and Page 06 KPIs/sweep chart; allow `K` sweep up to `10` (bounded by `n_samples - 1`); add user `K` & PCA variance selector on Page 07 benchmark table.
- **Expected impact:** Brings clustering evaluation up to full Phase 3 specification parity alongside Inertia, Silhouette, Davies–Bouldin, and ARI.
- **Verification method:** Add exact unit assertions in `tests/unit/test_stats_clustering_pca.py` comparing returned `calinski_harabasz_index` against `sklearn.metrics.calinski_harabasz_score`.

---

### `ISS-008` — Legacy `gtzan` Tracked in Git vs Canonical `gtzan_v2` Ignored on Cloud
- **Severity:** High
- **Affected file/page:** `.gitignore` (`L17, L42-46`), `models/experiments/gtzan/` & `data/processed/cache/gtzan/` vs `models/experiments/gtzan_v2/model_bundle.joblib`, `pages/10_Audio_Analyzer.py`
- **Root cause:** `.gitignore` ignores `models/experiments/*/` and `**/*.joblib`, so the canonical `gtzan_v2/model_bundle.joblib` (`36.73 MB`) is excluded from GitHub/Streamlit Cloud (resulting in live `MODEL_NOT_PACKAGED`). Meanwhile, legacy unreferenced `models/experiments/gtzan/model_bundle.joblib` and `data/processed/cache/gtzan/` remain tracked in Git from earlier commits.
- **Evidence:** `git ls-files data/processed/ models/` lists legacy `models/experiments/gtzan/*` and `data/processed/cache/gtzan/*` while omitting `gtzan_v2/model_bundle.joblib` (`36,730,761` bytes local).
- **Recommended solution:** Present two clean options for owner approval: (A) Explicitly untrack obsolete `models/experiments/gtzan/` and `cache/gtzan/` to cut repo bloat while documenting `MODEL_NOT_PACKAGED` cleanly on public Cloud, OR (B) Distribute `gtzan_v2/model_bundle.joblib` (`36.7 MB`, verified `RESEARCH_ONLY` policy compliant check first) via GitHub Release asset / Streamlit URL cache / git-ignored opt-in fetch if owner confirms redistribution terms allow inference weights without audio redistribution.
- **Expected impact:** Resolves repository artifact inconsistency and clarifies Cloud inference behavior without violating licensing constraints.
- **Verification method:** Verify `git ls-files` and live/mocked `get_canonical_poc_model_status("gtzan")` status matches documented deployment mode.

---

### `ISS-009` — Page 15 Language Toggle Delayed by 1 Rerun & English KPI Subtitles
- **Severity:** Medium
- **Affected file/page:** `pages/15_Linear_Regression.py` (`L32-52, L314, L316`)
- **Root cause:** `init_page(t["page_title"], t["hero_title"], t["hero_sub"])` executes at `L37` *before* `st.radio(..., key="lr_lang")` runs at `L43`. Updating `t` at `L50-52` refreshes the body immediately, leaving the page Hero banner in the old language for 1 interaction. Also, `L314` (`"OLS mean ≈ 0 on fit split"`) and `L316` (`"Outliers preserved"`) are hardcoded English strings not sourced from `REGRESSION_TEXT[lang]`.
- **Evidence:** Direct inspection of `pages/15_Linear_Regression.py:32-53, 314-316`.
- **Recommended solution:** Either place `st.rerun()` inside `if selected_lang != lang:` or render language toggle above/before hero using `on_change`, and move `L314`/`L316` strings into `src/i18n/regression_i18n.py`.
- **Expected impact:** Instantaneous full-page VI/EN switching on Page 15 with zero mixed-language headers or KPIs.
- **Verification method:** `AppTest` test switching `lr_lang` to `"en"` and back to `"vi"`, verifying rendered markdown H1 and residual subtitles update synchronously on the same run.

---

### `ISS-010` — Sidebar Navigation Prefix Inconsistency & `300px` Label Truncation
- **Severity:** Medium
- **Affected file/page:** `src/i18n/vi.py` (`L8-25`), `dashboard/theme.py` (`sidebar width`)
- **Root cause:** Routes `01`–`10` use `"01 · Title"` prefixes; `11`–`15` omit the number in `NAV_PAGES` while Page 15 H1 includes `"15 ·"`, and verbose titles (`"Research & FAQ — Câu hỏi và phương pháp nghiên cứu"`, `"Listener Trends — ..."`) truncate with ellipsis inside `300px` sidebar (`final_step_51.png`).
- **Evidence:** Visual inspection of `final_step_51.png` + `src/i18n/vi.py:8-25`.
- **Recommended solution:** Standardize all 15 subpages to `"11 · Research & FAQ"`, `"12 · Xu hướng Người nghe"`, `"13 · Độ tương đồng Âm nhạc"`, `"14 · Báo cáo Nghiên cứu"`, `"15 · Hồi quy Tuyến tính"` (short enough not to clip at `300px` while matching Hero titles).
- **Expected impact:** Eliminates cropped sidebar links and aligns navigation index with page numbers cleanly.
- **Verification method:** `tests/unit/test_localization_vi.py` + desktop/mobile screenshot verification confirming zero clipped ellipses in sidebar navigation.

---

### `ISS-011` — Residual Untranslated English Tokens & Internal Badges in UI
- **Severity:** Medium
- **Affected file/page:** `src/classification/benchmark.py` (`L75`), `dashboard/components/backup_datasets.py` (`L257, L486-495, L504`), `src/services/linear_regression_service.py` (`L47, L143, L147`), `src/i18n/vi.py` (`L163`)
- **Root cause:** Internal English status strings (`Optional dependency 'xgboost' is not installed...`, `TIER_1_PRODUCTION_BLOCKED`, `REAL_AUDIO_FEATURES_INTERNAL_POC_ONLY`, `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, `FAIL_SOUNDFILE_DECODE`, `(BLOCKED)`) leak directly into user-visible tables/banners. Additionally, `linear_regression_service.py:47` lists `("harmonic_rms_ratio", "zcr_mean")` which never matches `FEATURE_NAMES`.
- **Evidence:** Grep + source reads across `benchmark.py:75`, `backup_datasets.py:257`, `linear_regression_service.py:47, 143`.
- **Recommended solution:** Add localized display formatters via `get_ui_status_meta()` / `vi.py` for backend diagnostics, tiers, and status tokens (preserving exact technical keys inside JSON provenance exports only), and clean up dead preset `harmonic_rms_ratio` or document Librosa harmonic-to-RMS extraction if desired.
- **Expected impact:** Consistent, polished Vietnamese scientific UI across all status badges and diagnostic tables.
- **Verification method:** Extended `test_migration_and_global_ui_cleanup.py` assertions ensuring zero raw backend diagnostic English phrases appear on Vietnamese routes.

---

### `ISS-012` — Multi-Column Chart Squeezing & Fixed Plotly Heights
- **Severity:** Medium
- **Affected file/page:** `src/visualization/plotly_charts.py` (`L1-533`), `pages/02_Dataset_Explorer.py` (`L114`), `pages/06_KMeans_Clustering.py` (`L81`), `pages/08_Genre_Classification.py` (`L74`), `pages/09_Model_Evaluation.py` (`L75, L562, L588`), `pages/10_Audio_Analyzer.py` (`L141, L155`), `pages/14_Research_Reports.py` (`L112`)
- **Root cause:** Several pages place 3–5 KPIs or 2–3 Plotly plots horizontally inside fixed ratios without responsive breakpoints or mobile legend placement; `ml_leader_gtzan` plots 10 verbose model names along the x-axis with default vertical crowding on narrower screens.
- **Evidence:** Browser bounding-box metrics showed `254.8px` narrow plots and `819.2px` overflowed charts on mobile; `pages/02:114` confirmed `st.columns(3)` around 3 Plotly bar charts.
- **Recommended solution:** Configure `apply_scientific_theme` with responsive horizontal bottom legend defaults cleanly (`y=-0.22` when `<= 6` series or auto-wrap), avoid `3`-column Plotly rows on `02_Dataset_Explorer.py` (use 2-col or stacked), and pair with `ISS-002` CSS breakpoints.
- **Expected impact:** All charts remain legible with unclipped labels across desktop (`1440px`), tablet (`768px`), and mobile (`375px`).
- **Verification method:** Live browser visual verification across Pages `02, 06, 08, 09, 10, 15` at `1440x900` and `375x812`.

---

### `ISS-013` — `scikit-learn 1.9` `SVC(probability=True)` Deprecation Warnings
- **Severity:** Medium
- **Affected file/page:** `src/classification/gtzan_v2_trainer.py` (`L224, L247`)
- **Root cause:** `HybridRBF_SVC_257d` and the `svc` estimator inside `HybridSoftVoting_257d` pass `probability=True` to `sklearn.svm.SVC`, which `scikit-learn 1.9.1` deprecates with `FutureWarning` (slated for removal in `1.11`), generating the **only 2 warnings** in the 307-test pytest run.
- **Evidence:** `pytest -ra` warning output referencing `sklearn\svm\_base.py:236` during `test_gtzan_v2_end_to_end_pipeline_and_provenance`.
- **Recommended solution:** Replace `SVC(..., probability=True)` with `CalibratedClassifierCV(SVC(...), cv=3, ensemble=False)` when the owner authorizes a model retrain/update (do NOT modify `gtzan_v2/model_bundle.joblib` without re-benchmarking and verifying parity).
- **Expected impact:** Achieves a completely warning-free `pytest` run (`0` deprecation warnings) and future-proofs against `scikit-learn >= 1.11`.
- **Verification method:** `pytest -ra` producing `0` warnings and verifying Validation/Test Macro-F1 parity against `gtzan_v2` baseline.

---

### `ISS-014` — Bare `except Exception:` Blocks Without Server Logging
- **Severity:** Medium
- **Affected file/page:** `src/config.py` (`L99, L119, L159`), `src/services/unified_data_service.py` (`L847, L861`), `src/classification/gtzan_v2_trainer.py` (`L108`)
- **Root cause:** Multiple helper functions catch broad `Exception` and silently return defaults (`0`, `None`, `"unknown"`) without logging via `logging.getLogger(...)` or narrowing caught exception types (`OSError`, `json.JSONDecodeError`, `ValueError`, `subprocess.SubprocessError`).
- **Evidence:** PowerShell `Select-String` bare-except audit across all modules.
- **Recommended solution:** Narrow catch blocks to expected operational exceptions and emit `logger.warning(...)` or `logger.debug(...)` diagnostics so corrupt files or unpickling anomalies leave server logs.
- **Expected impact:** Improves diagnosability in headless Cloud logs without cluttering end-user UI.
- **Verification method:** Unit tests verifying malformed manifests/NPZ files emit structured logger warnings while failing gracefully.

---

### `ISS-015` — Page 13 Track Picker Capped at `head(500)` & Page 02 `.apply()` Bottleneck
- **Severity:** Medium
- **Affected file/page:** `pages/13_Music_Similarity.py` (`L96-103`), `pages/02_Dataset_Explorer.py` (`L136-140`)
- **Root cause:** Page 13 populates the track selector with only the first 500 tracks (`head(500)`) out of `55,609`, forcing manual `track_id` lookup for the other `55,109` tracks; Page 02 builds concatenated tag strings via row-wise Python `.apply(lambda s: ...)` during paginated display.
- **Evidence:** Direct reads of `pages/13_Music_Similarity.py:96` and `pages/02_Dataset_Explorer.py:136-140`.
- **Recommended solution:** Add a lightweight artist/title/genre search filter above the Page 13 track selectbox showing top matches across all `55,609` tracks cleanly (`display` format `"track_id — track_title (artist_name)"`), and vectorize string concatenation on Page 02 (`where` / Series `+`).
- **Expected impact:** Unlocks intuitive search across all 55,609 tracks on Page 13 and speeds up table pagination.
- **Verification method:** Unit test / `AppTest` verifying a query matching track #40,000 is selectable directly via search on Page 13.

---

### `ISS-016` — Root Project Documentation Drift (`README.md`, `ML_DESIGN.md`, `DATASET_CARD.md`, `ACCEPTANCE_CRITERIA.md`)
- **Severity:** Medium
- **Affected file/page:** `README.md` (`L5, L16-25`), `ML_DESIGN.md`, `DATASET_CARD.md`, `ACCEPTANCE_CRITERIA.md`
- **Root cause:** `README.md` still states `Cập nhật 13/12/2026` and `15 Route` (missing `15_Linear_Regression.py` and newer test suites); the 3 core spec documents remain frozen at Phase 1 (`2026-11-28`, `librosa_v1_61f` instead of `65F`, `ffmpeg` marked missing, stale directory paths `src/features/`, `src/modeling/`, `app/`, and no mention of Schema v2, GTZAN POC, or FMA/Magna).
- **Evidence:** Direct `read_file` of all four root Markdown documents.
- **Recommended solution:** Synchronize `README.md` (16 routes, current test suite & Page 15 regression commands) and append explicit Phase 16+ status/architecture addenda or updated specs in `ML_DESIGN.md`, `DATASET_CARD.md`, and `ACCEPTANCE_CRITERIA.md` cleanly.
- **Expected impact:** Eliminates onboarding confusion for thesis reviewers and external contributors.
- **Verification method:** Audit doc accuracy check verifying all paths, feature count (`65`), and route count (`16`) match actual codebase.

---

### `ISS-017` — Continuous `mode_approx` Tie Ambiguity & Silent Subgroup Drop in Kruskal–Wallis
- **Severity:** Low
- **Affected file/page:** `src/statistical_analysis/stats.py` (`L29-30, L91`), `src/services/advanced_statistics.py` (`L151-152`)
- **Root cause:** `mode_approx` rounds to 3 decimals and picks `.iloc[0]` silently even on multimodal distributions; `compare_groups_nonparametric` silently drops groups with `< 3` rows (`if len(grp) >= 3`) without noting excluded groups in return dict/UI.
- **Evidence:** `stats.py:29-30, 91`; `advanced_statistics.py:151-152`.
- **Recommended solution:** Record `mode_count_distinct` (or flag multimodal count when `len(rounded_mode) > 1`) and return `excluded_small_groups` list from `compare_groups_nonparametric` for transparent captioning on Page 04.
- **Expected impact:** Higher statistical precision and transparency for small filtered subsets.
- **Verification method:** Unit test with bimodal series and `<3`-sample subgroup verifying metadata disclosure.

---

### `ISS-018` — Cross-Page Audio Feature Mapping & Screen-Reader Chart Summaries
- **Severity:** Low
- **Affected file/page:** `pages/04_Statistical_Analysis.py`, `pages/05_Correlation_Analysis.py`, `pages/06_KMeans_Clustering.py`, `pages/07_PCA_Analysis.py`, `src/visualization/plotly_charts.py`
- **Root cause:** Only `15_Linear_Regression.py` contains the conceptual Librosa-vs-Spotify explanation expander (`spotify_note`), whereas Pages 04–07 jump straight into raw `rms_mean`/`spectral_centroid_mean` names; primary Plotly charts lack unified accessible ARIA descriptions (`alt`/`fig.layout.meta` caption helper in `charts.py`).
- **Evidence:** Comparison of `15_Linear_Regression.py:54-55` against `04_Statistical_Analysis.py`..`07_PCA_Analysis.py` and `dashboard/components/charts.py:1-11`.
- **Recommended solution:** Add a compact reusable `"Giải thích Ánh xạ Đặc trưng Librosa (Không dùng Spotify)"` helper in `dashboard/components/` cleanly and extend `render_plotly_chart()` to display an optional concise screen-reader/caption summary line under charts.
- **Expected impact:** Clearer domain UX for non-DSP reviewers and stronger accessibility parity.
- **Verification method:** Visual check & unit test verifying shared mapping helper renders cleanly without blocking layout.

---

### `ISS-019` — Packaging Scope & Lockfile Clarifications (`pyproject.toml` / `requirements-lock.txt`)
- **Severity:** Low
- **Affected file/page:** `pyproject.toml` (`L38`), `requirements-lock.txt` (`L1-104`)
- **Root cause:** `pyproject.toml` sets `include = ["src*", "dashboard*"]` (appropriate for Python library wheel, though `app.py`/`pages` are Streamlit scripts); `requirements-lock.txt` mixes Windows-specific/dev packages (`colorama`, `debugpy`, `ipykernel`, `pytest`) alongside runtime pins.
- **Evidence:** `pyproject.toml:38`, `requirements-lock.txt:12, 16, 27, 74`.
- **Recommended solution:** Document `requirements-lock.txt` clearly in header comment as *Windows Python 3.14 local dev+runtime freeze (do NOT point Streamlit Cloud at this file — Cloud uses `requirements.txt`)* and confirm `requirements.txt` stays Linux-clean.
- **Expected impact:** Prevents accidental deployment misconfiguration when contributors install dependencies.
- **Verification method:** `tests/unit/test_cloud_deployment_readiness.py` continues passing 100%.

---

### `ISS-020` — Repeated Uncached Audio Extraction Across Interactions on Page 10
- **Severity:** Low (Moderate UX impact during live WAV uploads)
- **Affected file/page:** `pages/10_Audio_Analyzer.py` (`L66-68`)
- **Root cause:** Every Streamlit rerun while uploaded bytes remain in memory re-invokes `analyze_uploaded_audio_bytes(file_bytes, file_name)`, recomputing Librosa STFT/Mel/MFCC features, plotting 3 figures, and unpickling `gtzan_v2/model_bundle.joblib`.
- **Evidence:** `pages/10_Audio_Analyzer.py:47-68` lacks `st.session_state` memoization keyed on SHA-256 of `(file_bytes, file_name)`.
- **Recommended solution:** Key cached extraction result cleanly in `st.session_state["audio_analysis_cache"]` by `(sha256(file_bytes), file_name)` (alongside `@st.cache_resource` for model bundle load in `ISS-006`).
- **Expected impact:** Eliminates multi-second re-extraction lag after file upload when interacting with download buttons or UI controls.
- **Verification method:** Timed rerun check in `AppTest` showing second rerun executes without re-invoking `extract_features_from_file`.
