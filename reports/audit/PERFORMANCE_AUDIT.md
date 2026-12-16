# MusicScope AI — Performance, Caching & Startup Latency Audit

**Audit Date:** 2026-12-14  
**Environment Measured:** Local Windows `.venv` (Python `3.14.8`, Pandas `3.1.1`, PyArrow `26.0.1`, Streamlit `1.67.0`)

---

## 1. Directly Measured Cold Timings (`run_command`)

| Operation / Symbol | Cold Latency | Where Executed | Issue Ref |
|---|---|---|---|
| `import src.services.analytics_service` | **2.187 s** | Every analytics/overview/audio route | `ISS-006` |
| `get_dataset_status_bundle()` | **5.612 s** | Page 01 (`Overview`), Page 03 (`Audio Features`), Page 08/09 (`ML`) | `ISS-006` |
| `import src.services.backup_dataset_service` | **0.539 s** | Sidebar (`sidebar.py:10`), App home, Pages `01, 03, 08, 09, 11, 15` | `ISS-006` |
| `get_verified_overview_metrics()` | **0.541 s** | `app.py`, Page 01 (`Overview`), Page 11 (`Research FAQ`) | `ISS-006` |
| `inspect_platform_status()` | **0.001 s** (SSD; slow on glob if raw MP3s grow) | `render_global_status_banner()` on **all 16 pages** | `ISS-006` |
| Full `pytest -ra` (307 tests) | **229.45 s** (`3m 49s`) | Full regression validation | `TEST_RESULTS.md` |

*(Note: Under WSL/network/container filesystems such as Streamlit Community Cloud or 9p mounts, uncached metadata directory scans and large Parquet reads experience substantially higher I/O amplification.)*

---

## 2. Caching Audit Across Entire Repository

Running a full regex audit (`@st\.cache_`) over `app.py`, `pages/*.py`, `dashboard/**/*.py`, and `src/**/*.py` confirms:
- **ONLY 3 cached functions exist in the entire application**, all confined to `dashboard/components/backup_datasets.py`:
  - `L45`: `_cached_dataset_overview_payload` (`@st.cache_data(ttl=15)`)
  - `L50`: `_cached_reconciliation_table` (`@st.cache_data(ttl=15)`)
  - `L55`: `_cached_dataset_registry` (`@st.cache_data(ttl=15)`)
- **Zero `@st.cache_data` / `@st.cache_resource` coverage** exists on any of the following hot paths:
  1. `dashboard/components/sidebar.py:17-18`: calls `get_backup_feature_status_map()` and `get_canonical_poc_model_status("gtzan")` uncached on **every single route navigation and widget rerun**.
  2. `src/services/unified_data_service.py`: `load_unified_mtg_catalog_view()` (`55,609` rows read/projected on Pages 02, 12, 13, 14, 15 & `get_verified_overview_metrics`), `load_unified_canonical_catalog()`, `load_unified_real_feature_catalog()`.
  3. `src/services/linear_regression_service.py:210`: `load_regression_dataset()` reads `gtzan_cache_v2` or merges `fma_small/precomputed_features.parquet` (`8,000 x 520`) + `canonical_tracks.parquet` cleanly on **every variable, split, category, or language toggle** on Page 15!
  4. `src/services/analytics_service.py:41, 73`: `get_verified_overview_metrics()`, `get_license_summary_dict()`.
  5. `src/classification/gtzan_v2_trainer.py:610`: `joblib.load(bundle_path)` loads a **`36.73 MB` scikit-learn `HybridSoftVoting_257d` bundle from disk synchronously on every uploaded-audio inference** (zero `@st.cache_resource`).
  6. `pages/10_Audio_Analyzer.py:66-68`: Calls `analyze_uploaded_audio_bytes(file_bytes, file_name)` on every script rerun while audio bytes remain in `st.session_state` (`ISS-020`), re-running Librosa STFT/Mel/MFCC extraction + plotting + model unpickling each time.
  7. `src/services/backup_dataset_service.py:353, 381`: `load_real_cached_features("gtzan")` & `get_backup_benchmark_report()` read Parquet/`84 KB` JSON uncached.

---

## 3. Additional Performance Observations

1. **`ttl=15` Too Short for Static Read-Only Datasets:** Static committed manifests, `canonical_dataset_v2.parquet`, and `precomputed_features.parquet` do not change every 15 seconds in deployed Streamlit Cloud apps; `ttl=15` causes full `5.612s` adapter sweeps repeatedly during normal user browsing. Caching immutable catalog/manifest readers with `ttl=3600` (or process lifetime + `st.cache_data`) will cut repeat latency to `<5 ms`.
2. **Row-Wise `.apply(lambda s: ...)` in Page 02 Pagination (`pages/02_Dataset_Explorer.py:138-139`):** Vectorized string formatting (`where` / `+`) is cleaner and avoids Python lambda overhead per displayed row (`ISS-015`).
3. **Heavy Global `st.cache_data` Strategy:** Because service functions live in `src/` and are also tested directly by `pytest` without a running Streamlit server, caching is best applied either via thin `@st.cache_data` / `@st.cache_resource` wrappers in `dashboard/components/` (or conditional decorator / cached service wrappers that gracefully pass through outside Streamlit runtime).
