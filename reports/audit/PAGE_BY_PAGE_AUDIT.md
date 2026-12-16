# MusicScope AI — Page-by-Page Audit Report (All 16 Routes)

**Production URL Audited:** `https://musicscope-ai.streamlit.app/Overview`  
**Local Entrypoints Audited:** `app.py` + `pages/01_Overview.py` through `pages/15_Linear_Regression.py`  
**Scope Note:** While the audit brief mentions 15 routes (`app.py` + `01–14`), the live repository and production deployment currently include **16 routes** due to `pages/15_Linear_Regression.py` (Phase 15). All 16 were audited in both live Chromium browser and local Python source.

---

## Quick Route Health Matrix

| Route | Title / Role | Live Status | Data Source Tier | Key Verified Issues |
|---|---|---|---|---|
| `app.py` | Trang chủ · Trung tâm điều hành | Renders, `0` exceptions | MTG Canonical + GTZAN POC status | `ISS-002`, `ISS-006`, `ISS-010`, `ISS-011` |
| `01_Overview.py` | 01 · Tổng quan | Renders, `0` exceptions | MTG Canonical + Manifests + Split Audit + Backup Registry | `ISS-002`, `ISS-004`, `ISS-005`, `ISS-006`, `ISS-011` |
| `02_Dataset_Explorer.py` | 02 · Khám phá dữ liệu | Renders, `0` exceptions | Unified MTG Catalog (`55,609`) + Canonical Panel | `ISS-002`, `ISS-006`, `ISS-012`, `ISS-015` |
| `03_Audio_Features.py` | 03 · Đặc trưng âm thanh | Renders, `0` exceptions | Feature Spec `65F` + Synthetic Toggle + GTZAN Cache v2 | `ISS-002`, `ISS-003`, `ISS-006` |
| `04_Statistical_Analysis.py` | 04 · Phân tích thống kê | Renders, `0` exceptions | Synthetic Preview (`240`) or Blocked MTG Real (`BLOCKED`) | `ISS-002`, `ISS-017`, `ISS-018` |
| `05_Correlation_Analysis.py` | 05 · Phân tích tương quan | Renders, `0` exceptions | Synthetic Preview (`240`) or Blocked MTG Real | `ISS-002`, `ISS-018` |
| `06_KMeans_Clustering.py` | 06 · Phân cụm K-Means | Renders, `0` exceptions | Synthetic Preview (`240`) or Blocked MTG Real | `ISS-002`, `ISS-007`, `ISS-018` |
| `07_PCA_Analysis.py` | 07 · Phân tích thành phần chính | Renders, `0` exceptions | Synthetic Preview (`240`) or Blocked MTG Real | `ISS-002`, `ISS-007`, `ISS-018` |
| `08_Genre_Classification.py` | 08 · Phân loại thể loại nhạc | Renders, `0` exceptions | Synthetic Suite + GTZAN v2 Leaderboard Report | `ISS-002`, `ISS-008`, `ISS-011`, `ISS-012` |
| `09_Model_Evaluation.py` | 09 · Đánh giá mô hình | Renders, `0` exceptions | Synthetic PR/CM + GTZAN v2 Evaluation Report | `ISS-002`, `ISS-008`, `ISS-011`, `ISS-012` |
| `10_Audio_Analyzer.py` | 10 · Phân tích tệp âm thanh | Renders, `0` exceptions | Upload WAV/MP3/FLAC/OGG or 440Hz Tone + GTZAN POC (`MODEL_NOT_PACKAGED` on Cloud) | `ISS-002`, `ISS-008`, `ISS-011`, `ISS-020` |
| `11_Research_FAQ.py` | Research & FAQ | Renders, `0` exceptions | Curated Methodology + MTG Governance + Static Citation Registry | `ISS-002`, `ISS-006`, `ISS-010`, `ISS-011` |
| `12_Listener_Trends.py` | Listener Trends | Renders, `0` exceptions | `0` Real Survey/Session Records + Synthetic UI Preview | `ISS-002`, `ISS-006`, `ISS-010` |
| `13_Music_Similarity.py` | Music Similarity | Renders, `0` exceptions | MTG Metadata (`55,609`) or Synthetic `65F` (`240`) | `ISS-002`, `ISS-006`, `ISS-010`, `ISS-015` |
| `14_Research_Reports.py` | Research Reports | Renders, `0` exceptions | Reproducible 10-Step Generator (MD/HTML/PDF/CSV/JSON) | `ISS-002`, `ISS-006`, `ISS-010`, `ISS-012` |
| `15_Linear_Regression.py` | 15 · Linear Regression Analysis | Renders, `0` exceptions | GTZAN Cache v2 (`984`), FMA Small (`8,000`), MTG Metadata (`55,609`), Synthetic (`240`) | **`ISS-001`**, `ISS-002`, `ISS-006`, `ISS-009`, `ISS-010`, `ISS-011` |

---

## Detailed Audit for Each Route

### 0. `app.py` — Trang chủ · Trung tâm điều hành
- **Purpose & Functionality:** Entrypoint configuring Streamlit Dark-Navy page layout, global sidebar, governance status ribbon, 4 headline KPIs, module readiness matrix, 3-tier data transparency warning, and collapsible 9-step thesis defense demo guide (`19/12/2026`).
- **UI/UX Quality:** Strong visual hierarchy on desktop; clear 3-tier banner; defense expander cleanly collapses technical detail. Minor redundancy between the 2-column bullet list and sidebar navigation.
- **Data Sources:** `get_verified_overview_metrics()`, `get_canonical_poc_model_status("gtzan")`.
- **Data Correctness:** Accurate (`55,609` tracks, `3,565` artists, `36,728` eligible licenses, `0` MTG local audio). Note bullet lists cover 12 modules and omit explicit mention of `15_Linear_Regression.py` (`app.py:45-66`).
- **Chart Correctness:** N/A (KPIs + structured markdown only).
- **Missing Functionality:** Direct quick-launch action buttons/cards into core pages; mention of Page 15 in home capability overview.
- **Runtime Errors:** `0` uncaught exceptions in live browser. Host shell emits standard Streamlit Cloud `/api/v2/user/details` 404 (external platform artifact).
- **Performance Issues:** Calls `get_verified_overview_metrics()` (`0.541s` uncached) + `render_sidebar()` uncached feature/POC lookups (`sidebar.py:17-18`).
- **Mobile Responsiveness:** Fails on `375x812` (`iframe` ~`862px` horizontal overflow via `ISS-002`); 4-col KPI row requires `<768px` `100%` stack.
- **Accessibility:** Semantic `<h1>` present, contrast good (`#E2E8F0` on `#0B1120`); emoji icons lack decorative `aria-hidden` spans in markdown lists.
- **Recommended Improvements:** Add `@st.cache_data`, include Page 15 in home overview cards, apply responsive `<768px` stacking CSS.

### 1. `pages/01_Overview.py` — 01 · Tổng quan
- **Purpose & Functionality:** Verifies MTG-Jamendo metadata funnel (`55,609` → `349` Pilot candidates → `0` local decoded), Creative Commons license distribution, `split-0` leakage/disjointness audit, and Backup + Canonical Schema v2 multi-source overview.
- **UI/UX Quality:** Desktop layout is crisp; **however, Page 01 contains raw English caveat strings and leaked sanitized filepath text** (`///data////backup////gtzan////genres////jazz////jazz.00054.wav`) inside backup expanders (`backup_datasets.py:167-182`, `backup_dataset_service.py:25, 87-88, 189`).
- **Data Sources:** `split_audit.json`, `audio_licenses.csv` / fallback CSV, `get_dataset_status_bundle()`, `unified_data_service`.
- **Data Correctness:** Funnel & license counts verified accurate; **bug in `split-0` dict formatting** (`_format_provenance_value(dict)` produces condensed pipe strings, while blank/mismatch risks exist when keys differ) and `src/config.py:107-108, 133` hardcodes `55701` / `36728` / `55609`. Pipeline table (`L118`) hardcodes `"0/349"` rather than reading `ov['pilot_candidates_count']`.
- **Chart Correctness:** Horizontal funnel and CC license bar charts (`ov_funnel`, `ov_lic`) have proper titles, units, and source captions.
- **Missing Functionality:** Vietnamese translation of all `man["leakage_warnings"]`, `man["corrupted_files"]`, and `man["notes"]` in backup expanders.
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Highest uncached cold cost on any page — invokes `get_dataset_status_bundle()` (**5.612s** uncached; mitigated only by short 15s cache in `backup_datasets.py:55`), plus uncached `get_verified_overview_metrics()` and `sidebar.py` checks.
- **Mobile Responsiveness:** Fails on `375x812` (`col_l, col_r = st.columns(2)` + 4-col KPI grids overflow).
- **Accessibility:** Mixed English/Vietnamese in expanders hurts readability; tables include `alt` on backup DataFrames but lack caption contrast hierarchy for long technical error strings.
- **Recommended Improvements:** Fix `_WIN_PREFIX_RE` double-backslash regex (`ISS-004`), map `corrupted_files` and `leakage_warnings` to clean Vietnamese summaries without internal path strings, remove hardcoded counts in `config.py`, raise cache TTL/cache adapters.

### 2. `pages/02_Dataset_Explorer.py` — 02 · Khám phá dữ liệu
- **Purpose & Functionality:** Interactive filtering of 55,609 MTG-Jamendo tracks by genre, `split-0`, tag group, CC license, and artist/title query; interactive distribution charts; paginated inspection; license-compliant CSV+provenance export; and Canonical v2 reconciliation expander.
- **UI/UX Quality:** Good tabbed separation (`Phân bố`, `Bảng Dữ liệu & Phân trang`, `Xuất Dữ liệu`). Page-specific sidebar filters stack cleanly below global navigation.
- **Data Sources:** `load_unified_mtg_catalog_view()`, `render_unified_canonical_panel()`.
- **Data Correctness:** Accurate `ELIGIBLE` filtering (`eligibility_decision == "ELIGIBLE"` excludes `ND`/`REQUIRES_REVIEW` on export). `HAS_LICENSE_URL: True` verified.
- **Chart Correctness:** `bar_distribution` charts (`de_genre`, `de_inst`, `de_mood`, `de_ml`, `de_sp`, `de_lc`, `de_art`) include Vietnamese titles, axis labels, and counts.
- **Missing Functionality:** Multi-genre/regex search optimization; clearer explanation of un-assigned tracks (`unassigned` split filter).
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Uncached `load_unified_mtg_catalog_view()` (`~0.54s` per filter interaction!); Python row-wise `.apply(lambda s: ...)` in pagination formatting (`L138-139`); uncached `_cached_reconciliation_table()` uses only `ttl=15`.
- **Mobile Responsiveness:** `s1, s2, s3 = st.columns(3)` (`L114`) squeezes 3 Plotly charts horizontally into unusable strips on tablet/mobile.
- **Accessibility:** Selectbox options cleanly formatted via `SPLIT_LABELS_VI` and `CAT_LABELS_VI`; `display_df` renders raw schema strings (`CC BY-NC-SA`, `VERIFIED_ELIGIBLE`).
- **Recommended Improvements:** Cache catalog loader with `@st.cache_data(show_spinner=False)`, vectorize string formatting (`L138-139`), replace 3-column chart row (`L114`) with 2-col or responsive stacking.

### 3. `pages/03_Audio_Features.py` — 03 · Đặc trưng âm thanh
- **Purpose & Functionality:** Interactive specification catalog of all 65 independent Librosa descriptors (`FEATURE_NAMES`), opt-in synthetic feature preview (`require_feature_dataset_or_preview`), plus `render_backup_feature_cache_section()` displaying GTZAN Cache v2 real acoustic features (`984` tracks).
- **UI/UX Quality:** Clean separation between 65F Librosa spec, opt-in synthetic demo, and real GTZAN backup cache inspection.
- **Data Sources:** `get_feature_catalog_df()`, `SYNTHETIC_DEMO` (`240`), GTZAN `cache_v2/gtzan/acoustic/features.parquet` (`984 x 77`), `extraction_status.json`, `quarantined_records.csv`.
- **Data Correctness:** **Critical/High contradiction (`ISS-003`):** `Tệp Audio Lỗi Bị Loại` KPI displays `0` (reading `extraction_status.json['failed_count']`), while the table immediately beneath (`L346-350`) renders `3` rows from `quarantined_records.csv` (`jazz.00054` `FAIL_SOUNDFILE_DECODE` plus `metal.00058` / `rock.00016` marked `PASS` with `CONFLICTING_LABEL_SHA`). Notice `jazz.00054` fails audio decoding cleanly while the other 2 had valid WAV audio but conflicting cross-label duplicates!
- **Chart Correctness:** Box/violin/histogram charts correctly display units from `catalog_df`; `af_backup_box` cleanly sets `showlegend=False` with source provenance (`KHÔNG PHẢI MTG-Jamendo`).
- **Missing Functionality:** Clarify in KPI card the distinction between `Audio Extraction Failures (0/984)` vs `Pre-Extraction Quarantined Records (3: 1 corrupt, 2 duplicate label-conflict)` and translate status enums in `df_failed`.
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Uncached `load_real_cached_features("gtzan")` Parquet read on backup section (`backup_dataset_service.py:353`) and `get_backup_feature_status_map()`.
- **Mobile Responsiveness:** Fails on `375x812` due to global mobile CSS (`ISS-002`).
- **Accessibility:** Table includes explicit `alt` attribute; status enums (`PASS`, `FAIL_SOUNDFILE_DECODE`) not localized in `df_failed`.
- **Recommended Improvements:** Unify quarantine vs extraction metrics (`ISS-003`), localize quarantine status labels, cache `load_real_cached_features`.

### 4. `pages/04_Statistical_Analysis.py` — 04 · Phân tích thống kê
- **Purpose & Functionality:** 13-group descriptive statistics (mean, median, approx mode, SD, variance, min/max, range, Q1/Q3, IQR, skewness, excess kurtosis, CV%), normality checks (`Shapiro-Wilk` / `D'Agostino-Pearson`), distribution plots (`histogram/box/violin`), 90/95/99% CI (`Student-t` vs `Bootstrap`), and Kruskal–Wallis / parametric hypothesis testing across groups.
- **UI/UX Quality:** Rich academic dictionary (`DESCRIPTIVE_METRIC_DOCS`), clear separation of `SD` vs `SE`, prominent synthetic warning banner when synthetic toggle enabled.
- **Data Sources:** `require_feature_dataset_or_preview()` (`BLOCKED` for MTG real audio; `SYNTHETIC DATA — 240` when toggled).
- **Data Correctness:** Formulas mathematically sound (`ddof=1`, `fisher` excess kurtosis, Tukey `1.5*IQR`, Kruskal–Wallis minimum group size `n>=3`). Minor limitation (`ISS-017`): `mode_approx` rounds to 3 decimals and picks `.iloc[0]` silently for multimodal distributions; Kruskal–Wallis drops groups with `<3` samples silently without surfacing dropped-group count. Also lacks GTZAN `cache_v2` / FMA dataset switcher (unlike Page 15!) so on Cloud real acoustic stats aren't accessible here (`MTG` is `BLOCKED`).
- **Chart Correctness:** Histogram/boxplot/violin plot sets exact physical units (`unit_map.get(plot_feat)`).
- **Missing Functionality:** Option to inspect verified real `GTZAN Cache v2 (INTERNAL_POC_ONLY)` (matching Page 15's architecture!) instead of synthetic-only on Page 04–07, plus explicit disclosure mapping conceptual audio attributes (`energy -> rms_mean`, `tempo -> tempo_bpm`, etc.) (`ISS-018`).
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Minimal when blocked; `load_or_create_synthetic_demo()` is fast (`240` rows) but uncached across feature switches.
- **Mobile Responsiveness:** Fails on `375x812` (`ISS-002`); 3-metric CI/KW rows stack awkwardly without `<768px` rules.
- **Accessibility:** Clear metric labels and readable Dark-Navy cards; `mode_approx` caption could note continuous-variable discretization caveat.
- **Recommended Improvements:** Surface dropped-group warnings in Kruskal–Wallis, add multimodal note (`ISS-017`), consider opt-in GTZAN Cache v2 exploration (`INTERNAL_POC_ONLY`) matching Page 15 governance.

### 5. `pages/05_Correlation_Analysis.py` — 05 · Phân tích tương quan
- **Purpose & Functionality:** Computes Pearson `r`, Spearman `rho`, and Kendall `tau_b` matrices with heatmap, pairwise 95% Fisher-z CI, effect sizes, Benjamini–Hochberg FDR `q`-values, scatter inspection, and first-order Partial Correlation with selectable control variables.
- **UI/UX Quality:** Clear scientific causation warning (`COMMON["correlation_caution"]`) and formula guide expander.
- **Data Sources:** `require_feature_dataset_or_preview()` (`SYNTHETIC` preview or `BLOCKED` MTG real).
- **Data Correctness:** BH-FDR (`multipletests(method="fdr_bh")`), Fisher-z `|r| >= 0.999999` clamp, and pairwise dropna verified sound.
- **Chart Correctness:** Heatmap uses RdBu diverging scale cleanly; scatter plots split groups with readable labels and causation caveat in caption.
- **Missing Functionality:** Optional GTZAN Cache v2 selector; handling heatmap legibility on mobile when >10 features selected (`font-size`/tick rotation).
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Low on 240 synthetic rows; recalculates all matrices when controls change.
- **Mobile Responsiveness:** Fails on `375x812` (`ISS-002`); 4-col metric summary (`L97`) and horizontal radio buttons overflow narrow viewports.
- **Accessibility:** Legend + color scale contrast good; heatmap cell values readability degrades at high feature counts (`>15`).
- **Recommended Improvements:** Add optional responsive tick density/annotation toggle and feature mapping guidance (`ISS-018`).

### 6. `pages/06_KMeans_Clustering.py` — 06 · Phân cụm K-Means
- **Purpose & Functionality:** Unsupervised K-Means clustering strictly on numerical audio descriptors (no labels/IDs), sweeping `K`, evaluating Inertia (Elbow), Silhouette, Davies–Bouldin, PCA 2D cluster projection, scaled centroid heatmap, post-hoc genre composition (`analyze_posthoc_genre_composition` with `ignore_index=True` Pandas 3 compatibility!), and provenance CSV export.
- **UI/UX Quality:** Intuitive workflow from `K` sweep → cluster sizes → 2D projection → centroid interpretation → post-hoc genre mix.
- **Data Sources:** `require_feature_dataset_or_preview()`.
- **Data Correctness:** **Missing `Calinski–Harabasz Index`** (`ISS-007`) in both `kmeans_pipeline.py` (`fit_kmeans_clustering` & `run_kmeans_k_sweep`) and Page 06 KPIs/sweep chart (despite `calinski_harabasz_score` already being implemented in `listener_analytics/analytics.py:16`). `K` sweep upper bound stops at `8` (`range(2, min(9, ...))`, `L72`) rather than `10` (`K=2..10` per `ML_DESIGN.md:47`).
- **Chart Correctness:** Dual-panel Elbow/Silhouette chart (`kmeans_elbow_and_silhouette`), cluster size bar chart, PCA 2D scatter (`hover_df`), and Z-score centroid heatmap look clean on desktop; **squeezed side-by-side layout** (`st.columns([3, 2])` at `L81`) collapses chart readability on mobile/tablet (`ISS-012`).
- **Missing Functionality:** Calinski–Harabasz metric + curve, multi-seed stability check (`random_state` sensitivity), `K` up to 10.
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Fits `sweep_df` (`K=2..8`) + final KMeans + PCA 2D synchronously on every slider adjustment (needs `@st.cache_data` keyed on dataframe hash & parameters).
- **Mobile Responsiveness:** `left, right = st.columns([3, 2])` causes horizontal chart squishing on narrow viewports (`ISS-002`, `ISS-012`).
- **Accessibility:** Good Vietnamese captions noting PCA is purely for visualization.
- **Recommended Improvements:** Add `calinski_harabasz_score`, expand `K` sweep to `2..10`, cache K-Means sweep (`ISS-007`).

### 7. `pages/07_PCA_Analysis.py` — 07 · Phân tích thành phần chính
- **Purpose & Functionality:** Fits `SimpleImputer + StandardScaler + PCA` strictly on `train` split, plots Scree + cumulative variance with 80%/90%/95% markers, 2D or 3D interactive projection, loadings heatmap (PC1–PC4), and K-Means comparison before vs after PCA (`90%` variance) measuring Silhouette, Davies–Bouldin, ARI, and fit runtime.
- **UI/UX Quality:** Clean mathematical framing, enforces `>=3` features cleanly via `render_empty_state`.
- **Data Sources:** `require_feature_dataset_or_preview()`.
- **Data Correctness:** Train-only leakage guard verified (`pca_pipeline.py` fits on `train_df` only, transforms `eval_df`). However, `compare_kmeans_before_after_pca` (`L114`) hardcodes `n_clusters=4` instead of letting the user choose `K` or inheriting from clustering selection, and omits `Calinski–Harabasz` (`ISS-007`).
- **Chart Correctness:** Scree chart (`pca_scree`), 2D/3D projection (`pca_proj`), and loading heatmap (`pca_load_hm`) include % variance explained cleanly.
- **Missing Functionality:** Configurable `K` & PCA variance threshold (`80%` / `90%` / `95%`) in before/after K-Means comparison table.
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Uncached PCA + K-Means comparison reruns on every radio toggle (`2D/3D` or color mode).
- **Mobile Responsiveness:** Fails on `375x812` (`ISS-002`); 4-col KPI row (`L71`) overflows.
- **Accessibility:** Clear PC loadings labels; 3D Plotly scene has smaller legend readability on narrow screens.
- **Recommended Improvements:** Expose `K` / variance cutoff controls in comparison benchmark and add `Calinski–Harabasz` (`ISS-007`).

### 8. `pages/08_Genre_Classification.py` — 08 · Phân loại thể loại nhạc
- **Purpose & Functionality:** Two-tier layout: (1) Multi-label MTG suite (blocked until real MTG audio, testable via synthetic toggle using leak-free train-only vocabulary + val-only threshold tuning), and (2) `render_backup_ml_section("classification")` showing verified real `GTZAN v2` 10-model leaderboard (`HybridSoftVoting_257d`: Val Macro-F1 `0.7772`, Test Acc `0.7703`, Test Macro-F1 `0.7660`, CV `0.7740±0.0444`).
- **UI/UX Quality:** Strong visual separation of blocked MTG vs synthetic demo vs real GTZAN `INTERNAL_POC_ONLY` benchmark; clear expander explaining Micro/Macro F1 & Subset Accuracy.
- **Data Sources:** `require_feature_dataset_or_preview()`, `evaluation_report.json` (`gtzan_v2`), `check_optional_backends()`.
- **Data Correctness:** Accurate, zero test leakage, honors `INTERNAL_POC_ONLY` scope. **Minor UI/English leak (`ISS-011`):** backend table prints untranslated English strings (`Optional dependency 'xgboost' is not installed in the active Python environment.`), plus `REAL DATA — GTZAN — INTERNAL_POC_ONLY` / `NOT FOR PRODUCTION` mixed tokens.
- **Chart Correctness:** Grouped bar charts (`cls_comp_bar`, `ml_leader_gtzan`) display metric values cleanly; 10 models on x-axis of `ml_leader_gtzan` crowd labels slightly without rotated ticks/bottom legend (`ISS-012`).
- **Missing Functionality:** Runtime model loading works locally (`AVAILABLE`) but is disabled on Cloud (`MODEL_NOT_PACKAGED`, `ISS-008`), though leaderboard report renders well on both.
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Uncached `get_backup_benchmark_report()` & backend availability checks on every rerun (`ISS-006`).
- **Mobile Responsiveness:** `k_cols = st.columns(4)` and `st.segmented_control` overflow `375x812` (`ISS-002`); 10-model grouped bar chart compresses severely on phone widths.
- **Accessibility:** Clear caveats; `st.warning(..., title=...)` works in Streamlit 1.67.
- **Recommended Improvements:** Translate optional backend reason strings (`ISS-011`), rotate long model-name x-ticks or make bar chart horizontal (`ISS-012`), decide Cloud packaging path for `gtzan_v2` (`ISS-008`).

### 9. `pages/09_Model_Evaluation.py` — 09 · Đánh giá mô hình
- **Purpose & Functionality:** Deep model diagnostics: (1) Synthetic/MTG multi-label Precision-Recall curves, 2x2 per-label confusion matrices, global threshold sensitivity curves, and (2) Real `GTZAN v2` single-label selector across all 10 trained candidates showing KPIs, 5-fold CV, 1,000-resample 95% Bootstrap CI, per-class F1 horizontal bar, 10x10 Confusion Matrix heatmap, and JSON download.
- **UI/UX Quality:** Very thorough scientific evaluation UI! Explicit `114/148 đúng` and 95% CI intervals make evidence transparent.
- **Data Sources:** `st.session_state["cls_suite_result"]`, `models/experiments/gtzan_v2/evaluation_report.json`.
- **Data Correctness:** Matches `evaluation_report.json` exactly (`Test Accuracy 0.7703 [0.7027, 0.8378]`, `Macro-F1 0.7660 [0.6905, 0.8275]`).
- **Chart Correctness:** 10x10 heatmap (`eval_cm_gtzan_*`), per-class F1 horizontal bar (`eval_per_f1_*`), PR curves, threshold sensitivity line plot.
- **Missing Functionality:** Error-case breakdown / misclassified sample explorer on test predictions (currently summary matrix & Layer-2 caption only).
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Recomputes threshold sensitivity synchronously on synthetic switch; re-serializes `84 KB` JSON on render (`L622`).
- **Mobile Responsiveness:** `k_cols = st.columns(5)` (`L75`, `L562`) and `c1, c2 = st.columns([1, 1.15])` (`L588`) overflow & crush charts on narrow screens (`ISS-002`, `ISS-012`).
- **Accessibility:** High visual clarity; heatmap color contrast works well in Dark Navy.
- **Recommended Improvements:** Responsive KPI stacking (`ISS-002`), localize any remaining technical enums (`ISS-011`).

### 10. `pages/10_Audio_Analyzer.py` — 10 · Phân tích tệp âm thanh
- **Purpose & Functionality:** Upload local `.wav`/`.mp3`/`.flac`/`.ogg` (`<=50 MB`, `>=1.0s`) or generate ephemeral 4-sec 440Hz harmonic test tone; validates signal, renders Time-Domain Waveform, 64-band Log-Mel Spectrogram, MFCC 1–13 heatmap, 65-feature table + CSV export, and attempts experimental GTZAN v2 (`HybridSoftVoting_257d`) POC genre inference without silent fallback.
- **UI/UX Quality:** Great interactive demo flow; clear empty/error handling (`render_user_error` with `MS-` support ID); prominent `SYNTHETIC` 440Hz tone alert. On Streamlit Cloud live site, correctly displays `MODEL_NOT_PACKAGED · INTERNAL_POC_ONLY` status card + full 65-feature DSP table + 3 Plotly charts on 440Hz signal!
- **Data Sources:** Ephemeral uploaded bytes / in-memory NumPy tone + optional `models/experiments/gtzan_v2/model_bundle.joblib`.
- **Data Correctness:** Verified exact parity between 65-feature DSP table and `257D` (`65F + 192D Log-Mel mean/std/max`) model input (`verify_feature_inference_parity_gtzan_v2`).
- **Chart Correctness:** Waveform, Log-Mel (`Viridis`, dB), MFCC 1–13 (`RdBu_r`) properly labeled with Hz / seconds / coefficient axes.
- **Missing Functionality:** Live GTZAN POC prediction disabled on Cloud because `gtzan_v2/model_bundle.joblib` (`36.73 MB`) is `.gitignore`d (`ISS-008`).
- **Runtime Errors:** `0` uncaught exceptions (file validation + corrupted file paths safely caught and sanitized).
- **Performance Issues:** (`ISS-020`, `ISS-006`) Re-extracts 65 DSP features, re-plots all 3 Plotly matrices, AND calls uncached `joblib.load(36.73 MB)` (`gtzan_v2_trainer.py:610`) on every Streamlit rerun while audio bytes reside in `session_state`.
- **Mobile Responsiveness:** `k_cols = st.columns(5)` (`L141`) and side-by-side Mel + MFCC (`L155`) crush plots on `375px` (`ISS-002`).
- **Accessibility:** Clear Vietnamese warnings & `alt`-like captions explaining 65F vs 257D model vector.
- **Recommended Improvements:** Memoize extraction/analysis in `st.session_state` by SHA-256 of bytes (`ISS-020`), `@st.cache_resource` for `joblib.load` (`ISS-006`), decide Cloud distribution / HuggingFace release artifact fetch for `gtzan_v2` (`ISS-008`).

### 11. `pages/11_Research_FAQ.py` — Research & FAQ
- **Purpose & Functionality:** Structured qualitative/quantitative FAQ cards, keyword search, interactive data-source facts, CC license policy matrix, 10-stage pipeline Plotly diagram (`research_pipeline_diagram`), and curated bibliography links.
- **UI/UX Quality:** Clean anchor-linked quick bar (`Phần A..E`), well-structured cards and reference citations.
- **Data Sources:** `get_verified_overview_metrics()`, `get_license_summary_dict()`, static `research_faq_content.py`.
- **Data Correctness:** Accurate (`55,609` clean-tags, `36,728` eligible vs `36,664` intersection, `349` Pilot).
- **Chart Correctness:** Pipeline status diagram cleanly distinguishes `done`, `partial`, and `blocked` steps; license bar chart clear.
- **Missing Functionality:** Navigation label omits numeric prefix (`11 ·`) and truncates in `300px` sidebar (`ISS-010`). Tab 3 shows `(BLOCKED)` badge (`ISS-011`).
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Uncached `get_verified_overview_metrics()` (`0.541s`) on initial load (`ISS-006`).
- **Mobile Responsiveness:** Fails on `375x812` (`ISS-002`); `.ms-toc-bar` & 4-col KPI row need responsive wrap/stack refinement.
- **Accessibility:** Proper semantic `<a href>` with `rel="noopener noreferrer"` and readable link contrast (`_render_citations`).
- **Recommended Improvements:** Cache overview lookup (`ISS-006`), standardize sidebar title prefix & concise length (`ISS-010`).

### 12. `pages/12_Listener_Trends.py` — Listener Trends
- **Purpose & Functionality:** Privacy-by-Design listener analytics architecture separating MTG-Jamendo metadata (`Nhóm 1`) from voluntary anonymous surveys (`Nhóm 2`) and anonymous session logs (`Nhóm 3`). Enforces `0 PII · 0 Spotify` and allows deleting records by anonymous ID; uses isolated opt-in synthetic generator (`120` listeners, `480` sessions) when real listener data is `0`.
- **UI/UX Quality:** Exemplary transparency (`INSUFFICIENT REAL LISTENER DATA` alert prevents hallucinating user behavior metrics); clean schema previews.
- **Data Sources:** `inspect_listener_data_status()` (`0` real rows), `load_unified_mtg_catalog_view()`, opt-in `generate_synthetic_listener_demo()`.
- **Data Correctness:** Rigorous (`calinski_harabasz_score`, `silhouette_score`, `davies_bouldin_score`, PII & Spotify regex guards).
- **Chart Correctness:** All 7 synthetic listener charts explicitly embed `"Nguồn: Khảo sát mô phỏng UI | Trạng thái: SYNTHETIC DATA..."` in subtitles (`listener_charts.py`).
- **Missing Functionality:** Optional CSV/Parquet upload ingestion UI for real anonymized survey collection (currently backend validates files in `data/listener_data/`).
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** Calls uncached `load_unified_mtg_catalog_view()` (`0.541s`) solely to count `len(df_meta)` (`L55, L73`)!
- **Mobile Responsiveness:** Fails on `375x812` (`ISS-002`); long sidebar label (`Listener Trends — Phân tích xu hướng và hành vi người nghe`) truncates cleanly but lacks `12 ·` prefix (`ISS-010`).
- **Accessibility:** Clear error/status roles and contrast.
- **Recommended Improvements:** Cache catalog count (`ISS-006`), align nav title (`ISS-010`).

### 13. `pages/13_Music_Similarity.py` — Music Similarity
- **Purpose & Functionality:** Computes nearest-neighbor track similarity using Cosine, Euclidean, Manhattan, Pearson, or Mahalanobis distance with `StandardScaler`/`MinMaxScaler`/`RobustScaler` fit strictly on reference split (`train`), separating `55,609` MTG Metadata-only (`5` numeric fields) from `240` synthetic `65F` Librosa tracks; outputs ranked table, horizontal similarity bar, local similarity matrix heatmap, PCA 2D scatter, and feature comparison radar.
- **UI/UX Quality:** Strong leakage protection (`prepare_scaled_similarity_pool` invokes canonical `_validate_similarity_features` fail-closed) and clear metric pros/cons expander.
- **Data Sources:** `load_unified_mtg_catalog_view()` (`55,609`) or `SYNTHETIC_DEMO` (`240`).
- **Data Correctness:** Solid; rejects unknown/forbidden columns (`primary_label`, `audio_size_bytes`) and constant features automatically.
- **Chart Correctness:** Bar, Heatmap, PCA 2D, and Radar (`similarity_charts.py`) carry clear Vietnamese titles and `origin_label` provenance captions.
- **Missing Functionality:** **Track picker limited strictly to `.head(500)`** (`L96`) out of `55,609` tracks with no interactive title/artist search dropdown (`ISS-015`). Also, `METADATA_BASED SIMILARITY` relies only on 5 coarse numeric metadata attributes (`duration_seconds` + 4 tag counts) rather than genre/instrument Jaccard similarity!
- **Runtime Errors:** `0` uncaught exceptions (edge errors handled via `render_user_error`).
- **Performance Issues:** Re-runs full 55,609-row scaling + PCA (`search_similar_tracks`) on every widget rerun without `@st.cache_data` on `load_unified_mtg_catalog_view()` or scaled reference pool (`ISS-006`).
- **Mobile Responsiveness:** `c1, c2, c3, c4 = st.columns([2, 1, 1, 1])` (`L75`) and `4` KPIs overflow `375x812` (`ISS-002`).
- **Accessibility:** Good warnings; sidebar name omits `13 ·` (`ISS-010`).
- **Recommended Improvements:** Cache pool scaling & catalog load (`ISS-006`), add track search/filter helper beyond top 500 (`ISS-015`), consider optional tag-overlap (Jaccard) mode in metadata similarity cleanly.

### 14. `pages/14_Research_Reports.py` — Research Reports
- **Purpose & Functionality:** On-demand 10-step reproducible research pipeline producing 12-section academic reports in 5 download formats (`.md`, `.html`, `.pdf` via Matplotlib `PdfPages` with embedded Dark-Navy charts, `.csv`, `.json` provenance with SHA-256 fingerprints & software versions) across 7 report templates.
- **UI/UX Quality:** Clean button-gated generation (`if run_clicked:` avoids generating heavy PDF on page open); 5 download buttons in 1 row cleanly presented on desktop.
- **Data Sources:** `load_unified_mtg_catalog_view()`, optional synthetic `65F`, live `inspect_platform_status()`.
- **Data Correctness:** Preserves exact data status flags & SHA-256 digests (`REPORT_VERSION = "7.0.0"`); DejaVu Sans matplotlib font stack handles Vietnamese UTF-8 diacritics cleanly in PDF tests (`test_pdf_regression_phase8_1.py`).
- **Chart Correctness:** Embedded Matplotlib Dark-Navy bar plots look clean and legible in PDF export.
- **Missing Functionality:** Does not yet offer a `GTZAN Cache v2 (INTERNAL_POC_ONLY)` or `Linear Regression` report template as an 8th option.
- **Runtime Errors:** `0` uncaught exceptions.
- **Performance Issues:** On-demand generation avoids slowing initial page load, though initial report execution loads catalog uncached (`research_report_generator.py:252,572`).
- **Mobile Responsiveness:** `d1..d5 = st.columns(5)` (`L112`) and `cfg1..cfg3` (`L34`) compress severely on `375x812` (`ISS-002`).
- **Accessibility:** Structured 12-section expanders and clear provenance table.
- **Recommended Improvements:** Responsive wrapping for the 5 download buttons on mobile (`ISS-002`), concise sidebar title with `14 ·` (`ISS-010`).

### 15. `pages/15_Linear_Regression.py` — 15 · Linear Regression Analysis
- **Purpose & Functionality:** Simple OLS linear regression (`y = a·x + b`) across GTZAN Cache v2 (`984`), FMA Small Precomputed (`8,000`), MTG Metadata (`55,609`), and isolated Synthetic Demo (`240`), supporting bilingual VI/EN switch, dataset split/category filters, `Exploratory` vs leakage-safe `Train/Test (80/20 default)` evaluation, `y = a·x + b` hero equation card, R²/MAE/RMSE/MSE/Pearson `r`, residual scatter & histogram, interactive point predictor with extrapolation boundary detection, and CSV + JSON provenance download.
- **UI/UX Quality:** Generally very polished Dark-Navy presentation with bilingual UI, clean scatter equation box, and explicit extrapolation alerts. **However, contains 1 Critical scientific bug (`ISS-001`) and 2 UI defects (`ISS-009`, `ISS-011`).**
- **Data Sources:** `list_regression_datasets()`, `load_regression_dataset(...)`.
- **Data Correctness:**
  - **CRITICAL (`ISS-001`):** In `train_test` mode, KPI `Pearson r` displays `pearsonr(y_test, y_hat_test)` (always positive magnitude `> 0` whenever slope != 0!), directly contradicting negative `slope`! Example verified on GTZAN `mfcc_02_mean -> spectral_centroid_mean`: `slope = -21.5717`, `exploratory pearson_r = -0.9401`, **`train_test pearson_r = +0.9473`**.
  - Dead suggested pair `("harmonic_rms_ratio", "zcr_mean")` in `linear_regression_service.py:47` never matches `FEATURE_NAMES` (silent no-op).
- **Chart Correctness:** Scatter plot (`linear_regression_scatter_plot`) & dual residual plots (`linear_regression_residual_plots`) include units, hover residual `e_i`, equation box, and horizontal bottom legend; dual residual plots in `rc1, rc2 = st.columns(2)` (`L325`) squeeze on mobile (`ISS-002`).
- **Missing Functionality:** Optional regression confidence/prediction band overlay toggle (currently `interval_method = "NONE"` is documented transparently).
- **Runtime Errors:** `0` uncaught exceptions (constant X / small N cleanly handled via `render_user_error`).
- **Performance Issues:** Uncached `load_regression_dataset()` reads Parquet (`fma_small` `8,000 x 520` + `canonical_tracks.parquet` merge = repeated disk I/O on every language/filter/variable change!) (`ISS-006`).
- **Mobile Responsiveness:** Fails on `375x812` (confirmed in `final_step_51.png`: main container overflows horizontally when `top_left, top_right`, 3-col filters, 4-col KPIs, and 2-col residual plots do not stack cleanly below 768px).
- **Accessibility / i18n:**
  - **Bug (`ISS-009`):** Clicking EN/VI radio at `L43` happens AFTER `init_page(...)` ran at `L37`, causing the page Hero H1/subtitle to lag 1 rerun behind!
  - **English leak (`ISS-011`):** `L314` `"OLS mean ≈ 0 on fit split"` & `L316` `"Outliers preserved"` stay English in VI mode; dataset labels contain `INTERNAL_POC_ONLY` / `REAL_AUDIO_FEATURES_INTERNAL_POC_ONLY` raw tokens.
- **Recommended Improvements:** Fix `ISS-001` immediately (`pearsonr(x_eval[:, 0], y_eval)`), call `st.rerun()` or move language resolution cleanly before `init_page` (`ISS-009`), localize `L314/L316` & dataset badges (`ISS-011`), cache dataset loader (`ISS-006`), fix mobile stacking (`ISS-002`).
