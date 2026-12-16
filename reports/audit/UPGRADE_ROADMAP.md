# MusicScope AI — Phased Upgrade Roadmap (Awaiting Owner Approval)

**Precondition:** **DO NOT begin implementation until Owner approves this roadmap and selects preference for `ISS-008` (Cloud GTZAN artifact packaging).**  
All changes preserve the 3-Tier Data Governance Model (`MTG/FMA/Magna` Tier 1 `BLOCKED`; `GTZAN v2` Tier 2 `INTERNAL_POC_ONLY`; `Synthetic` Tier 3 isolated; Zero Spotify; Zero fabricated audio).

---

## Upgrade Architecture & Priority Waves

### Wave 1 — Critical Scientific Accuracy & Core Data Integrity (P0)
**Goal:** Fix mathematical/scientific errors and direct data contradictions before touching cosmetics or performance.

1. **`ISS-001` (Critical) — Fix Linear Regression `train_test` Pearson `r` Sign Bug**
   - *Files:* `src/statistical_analysis/linear_regression.py`, `tests/unit/test_linear_regression_phase15.py`
   - *Change:* Compute `pearsonr(x_eval[:, 0], y_eval)` inside `run_simple_linear_regression` so `pearson_r` / `pearson_p` in `train_test` mode preserves true X–Y relationship sign (`sign(pearson_r) == sign(slope)`). Keep all R²/MAE/MSE/RMSE evaluated honestly on held-out `test`.
2. **`ISS-003` (High) — Resolve Page 03 Failed vs Quarantined Metrics Contradiction**
   - *Files:* `dashboard/components/backup_datasets.py`, `src/services/backup_dataset_service.py`, `tests/integration/test_backup_datasets_e2e.py`
   - *Change:* Split KPI card clearly into `Lỗi giải mã WAV (1 — jazz.00054)` + `Cách ly trùng nhãn (2)` + `Lỗi trích xuất sau kiểm định (0)` and translate table status tags into Vietnamese.
3. **`ISS-004` (High) — Fix Sanitized Path Leak (`///data////backup...`) & Page 01 English Warnings**
   - *Files:* `src/services/backup_dataset_service.py`, `dashboard/components/backup_datasets.py`, `tests/unit/test_migration_and_global_ui_cleanup.py`
   - *Change:* Upgrade `_sanitize_manifest_text` to collapse repeated slashes/backslashes and strip Windows/workspace prefixes regardless of JSON escaping depth; translate manifest `leakage_warnings` and `notes` for Page 01 display.
4. **`ISS-005` (High) — Replace Hardcoded MTG Status Counts in `src/config.py`**
   - *Files:* `src/config.py`, `pages/01_Overview.py`, `tests/unit/test_cloud_deployment_readiness.py`
   - *Change:* Read actual row counts from Parquet metadata/CSV when present rather than hardcoded `55701` / `36728` / `55609`; parameterize Page 01 pipeline row `"0/349"`.

---

### Wave 2 — Mobile Responsiveness, Navigation Polish & UI/i18n Consistency (P1)
**Goal:** Make all 16 routes cleanly usable at `375x812` mobile, `768x1024` tablet, and `1440x900` desktop with zero mixed-language rough edges.

1. **`ISS-002` + `ISS-012` (High/Medium) — Responsive Dark-Navy Grid & Plotly Layout**
   - *Files:* `dashboard/theme.py`, `src/visualization/plotly_charts.py`, `pages/02_Dataset_Explorer.py`, `pages/06_KMeans_Clustering.py`
   - *Change:* Add `@media (max-width: 768px)` stack rules (`flex: 1 1 100% !important; min-width: 0 !important`), wrap `.ms-banner` pills, constrain `.stPlotlyChart` and `stDataFrame` widths cleanly inside `.block-container`, fix 3-column Plotly squeeze on Page 02, adjust compact horizontal legends for multi-class charts.
2. **`ISS-009` + `ISS-010` + `ISS-011` (Medium) — Page 15 Immediate Rerender, Unified Nav Prefixes & Raw Enum Translation**
   - *Files:* `pages/15_Linear_Regression.py`, `src/i18n/regression_i18n.py`, `src/i18n/vi.py`, `src/classification/benchmark.py`, `src/services/linear_regression_service.py`, `dashboard/components/backup_datasets.py`
   - *Change:* Sync Page 15 language switch before `init_page` (or `st.rerun()` cleanly), translate English residual subtitles (`L314/L316`), unify concise `11 ·`..`15 ·` sidebar labels, remove dead preset `harmonic_rms_ratio`, and map English backend/status messages cleanly to Vietnamese.

---

### Wave 3 — Caching Architecture & Runtime Speedup (P1)
**Goal:** Cut multi-second page load & rerun delays by `>5x` without breaking headless `pytest` or data isolation.

1. **`ISS-006` + `ISS-020` (High/Low) — Multi-Layer Streamlit Caching & Page 10 Memoization**
   - *Files:* New `dashboard/cache.py`, `dashboard/components/sidebar.py`, `dashboard/components/backup_datasets.py`, `pages/01_Overview.py`, `pages/02_Dataset_Explorer.py`, `pages/10_Audio_Analyzer.py`, `pages/12_Listener_Trends.py`, `pages/13_Music_Similarity.py`, `pages/15_Linear_Regression.py`
   - *Change:*
     - Cache static Parquet & catalog loaders (`load_unified_mtg_catalog_view`, `get_verified_overview_metrics`, `load_regression_dataset`, `get_dataset_status_bundle`, `get_backup_feature_status_map`, `get_canonical_poc_model_status`) with `@st.cache_data(ttl=3600, show_spinner=False)`.
     - Cache `gtzan_v2/model_bundle.joblib` with `@st.cache_resource`.
     - Memoize Page 10 uploaded audio extraction by `sha256(file_bytes)` in `st.session_state`.
     - Vectorize Page 02 tag display string formatting (`ISS-015`).

---

### Wave 4 — ML Metric Completeness, Packaging Alignment & Code Hygiene (P2)
**Goal:** Close remaining ML evaluation gaps, clean up sklearn deprecation warnings, and resolve Git tracking consistency.

1. **`ISS-007` (High) — Add Calinski–Harabasz Index & Configurable PCA Benchmark**
   - *Files:* `src/clustering/kmeans_pipeline.py`, `src/dimensionality_reduction/pca_pipeline.py`, `pages/06_KMeans_Clustering.py`, `pages/07_PCA_Analysis.py`, `tests/unit/test_stats_clustering_pca.py`
   - *Change:* Integrate `calinski_harabasz_score`, allow `K=2..10` sweep, expose configurable `K` & PCA threshold on Page 07 benchmark table.
2. **`ISS-008` + `ISS-013` (High/Medium) — Artifact Packaging Decision & Sklearn 1.9 Deprecation Fix**
   - *Owner Decision Needed:* Confirm whether to (a) `git rm --cached` legacy `models/experiments/gtzan/` + `data/processed/cache/gtzan/` while keeping `gtzan_v2` local-only (`MODEL_NOT_PACKAGED` on Cloud), OR (b) host `gtzan_v2/model_bundle.joblib` (`36.7 MB`) as a separate verified release artifact if licensing permits weights without audio redistribution.
   - *Code Fix (`ISS-013`):* Migrate `SVC(..., probability=True)` to `CalibratedClassifierCV(SVC(...), cv=3, ensemble=False)` when approved for retrain/re-verification.
3. **`ISS-014` + `ISS-015` + `ISS-017` + `ISS-018` (Medium/Low) — Logging Hygiene, Page 13 Search & Statistical Disclaimers**
   - *Files:* `src/config.py`, `src/services/unified_data_service.py`, `src/statistical_analysis/stats.py`, `pages/13_Music_Similarity.py`, `dashboard/components/charts.py`
   - *Change:* Replace bare `except Exception` catches with narrow exception types + `logger.warning`, add full-catalog artist/title search filter to Page 13 (`55,609` tracks), disclose multimodal/min-group edge cases in stats, add shared Librosa-vs-conceptual feature mapping expander on Pages 04–07.

---

### Wave 5 — Documentation Synchronization & Full Release Gate (P3)
1. **`ISS-016` + `ISS-019` (Medium/Low) — Sync Specs & Run Complete Verification Gate**
   - Update `README.md`, `ML_DESIGN.md`, `DATASET_CARD.md`, `ACCEPTANCE_CRITERIA.md` to accurately reflect **16 routes**, **65 features**, **Canonical Schema v2**, and **GTZAN POC boundaries**.
   - Full regression gate: `compileall`, `pip check`, zero-warning `pytest -ra`, 6 protected SHA-256 verification, desktop + `375x812` mobile Chromium verification across all 16 routes.
