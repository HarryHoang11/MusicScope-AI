# PHASE 11G — PERFORMANCE & RESOURCE AUDIT REPORT

- **Project:** MusicScope AI
- **Audit Mode:** Direct Runtime Timing & Memory Measurement (`task-4757`, `task-4846`, `task-4865`, `task-4870`, `task-4877`, `task-4884`)
- **Workspace Write Isolation:** `EXPORTS_DIR` redirected to `tempfile.TemporaryDirectory()` during `AppTest` loops; zero artifacts modified in `outputs/`.

---

## 1. Startup, Bundle Load, Extraction & Inference Latency

| Operation Measured | Environment / Context | Measured Timing | Memory / Resource Note | Source Task |
|---|---|---:|---|---|
| Streamlit headless server boot (`app.py --server.port 8501`) | Real Uvicorn process startup | **`1.854 s`** | `18:19:53.014` -> `18:19:54.868` | `task-4757` |
| `model_bundle.joblib` load (`36,730,761` B) | `joblib.load` (`tracemalloc`) | **`0.4224 s`** | `37.237 MB` peak traced / `1.761 MB` retained | `task-4846` |
| Cached held-out `test` batch inference (`148` tracks) | `pipe.predict` + `predict_proba` (`257d`) | **`0.2992 s`** | Aligned `features.parquet` + `mel_spectrograms.npz` | `task-4846` |
| Live audio DSP extraction (`30.0s` WAV, cold track 1) | `extract_features_from_file` (`blues.00001`) | **`2.7185 s`** | Includes initial Librosa/Numba JIT warmup | `task-4846` |
| Live audio DSP extraction (warm tracks 2–5) | `extract_features_from_file` | **`0.5356 – 0.6162 s`** | Mean `0.5696 s` across 4 tracks | `task-4846` |
| `predict_gtzan_v2_poc_from_waveform` (cold / warm) | Per-call waveform inference incl. bundle load | **`0.3890 – 0.4657 s`** | `0.3908 – 0.4152 s` warm | `task-4846` |
| Page 10 harmonic test fallback (`AppTest`) | Click `"Tạo Tệp WAV Sóng hài Kiểm thử (4 giây)"` | **`2.1592 s`** | `0` exceptions | `task-4865` |
| Page 10 Chromium end-to-end real upload (`sample_blues_00000.wav`, `1.3 MB`) | Full Playwright upload + DSP + PoC + UI settle | **`16.575 s`** (`16,575 ms`) | Includes client upload + UI render settle | `step_45.json` |
| Offline Python process WorkingSet RSS | After Streamlit `AppTest` + Page 10 harmonic run | — | **`337.05 MB`** Windows process WorkingSet | `task-4877` |

---

## 2. All-15-Route Cold & Warm `AppTest` Benchmark (`tracemalloc` Peak)

In `task-4865`, Cold Run traversed all 15 routes sequentially (`54.599 s` total) followed by Warm Run (`51.381 s` total, `0` exceptions across all 30 runs). Note that because `@st.cache_data(ttl=15)` in `dashboard/components/backup_datasets.py` expires after `15` seconds and `54.6 s` elapsed between `01_Overview` passes, `task-4884` additionally benchmarked `01_Overview.py` **back-to-back within the 15s TTL window** (`01_COLD` vs `01_WARM_WITHIN_TTL`).

| # | Entrypoint | Cold Run (`s`, `task-4865`) | Suite-Warm Run (`s`, `task-4865`) | Traced Peak (`MB`, Cold / Warm) | Exceptions |
|---:|---|---:|---:|---:|---:|
| 1 | `app.py` (`Home`) | `3.9854` | `2.0209` (`0.7646s` standalone warm) | `27.63 / 22.99` | `0 / 0` |
| 2 | `pages/01_Overview.py` | `27.4490` *(1st pass w/ imports)* | `27.0326` *(>15s TTL)* / **`1.0072`** *(within TTL, cold `13.8934s`)* | `150.60 / 142.50` | `0 / 0` |
| 3 | `pages/02_Dataset_Explorer.py` | `3.4631` | `3.2110` | `23.01 / 23.00` | `0 / 0` |
| 4 | `pages/03_Audio_Features.py` | `1.4360` | `1.2440` | `1.42 / 1.42` | `0 / 0` |
| 5 | `pages/04_Statistical_Analysis.py` | `1.0914` | `1.1036` | `1.42 / 1.42` | `0 / 0` |
| 6 | `pages/05_Correlation_Analysis.py` | `1.1832` | `1.0099` | `1.42 / 1.41` | `0 / 0` |
| 7 | `pages/06_KMeans_Clustering.py` | `1.0642` | `1.0034` | `1.42 / 1.42` | `0 / 0` |
| 8 | `pages/07_PCA_Analysis.py` | `1.0682` | `0.9935` | `1.42 / 1.42` | `0 / 0` |
| 9 | `pages/08_Genre_Classification.py` | `1.3747` | `1.3233` | `1.42 / 1.42` | `0 / 0` |
| 10 | `pages/09_Model_Evaluation.py` | `1.5413` | `1.5564` | `1.47 / 1.42` | `0 / 0` |
| 11 | `pages/10_Audio_Analyzer.py` | `1.1551` | `1.8056` | `1.41 / 1.42` | `0 / 0` |
| 12 | `pages/11_Research_FAQ.py` | `2.7908` | `2.3426` | `23.11 / 22.97` | `0 / 0` |
| 13 | `pages/12_Listener_Trends.py` | `1.9664` | `1.9397` | `23.03 / 23.00` | `0 / 0` |
| 14 | `pages/13_Music_Similarity.py` | `4.0303` | `3.6362` | `15.01 / 15.00` | `0 / 0` |
| 15 | `pages/14_Research_Reports.py` | `1.0004` | `1.1588` | `1.41 / 1.42` | `0 / 0` |

---

## 3. Bottleneck Analysis & Operational Performance Assessment

1. **Primary Cold Bottleneck (`pages/01_Overview.py`):**
   - `backup_dataset_service.get_dataset_status_bundle()` independently executes in `7.023 s` (`task-4870`), accounting for much of `01_Overview`'s `13.89 s` standalone cold render (and `27.45 s` first-import suite pass) and `142.5–150.6 MB` Python traced allocation across multi-source manifest/Parquet inspection (`mtg_jamendo`, `magnatagatune`, `gtzan`, `fma_small`).
   - Within its `@st.cache_data(ttl=15)` cache window, `01_Overview.py` drops to **`1.0072 s`** (`task-4884`) — a `13.8x` speedup. For live demo stability, pre-opening `01_Overview` or keeping its `ttl=15` cache warm avoids sluggish cold pauses on stage.
2. **Remaining `14` Routes (`Home`, `02`–`14`):**
   - Fast interactive response (`0.99 s – 4.03 s` across both cold and warm runs, `1.41 – 27.63 MB` traced peak).
   - Process memory remains modest (`~337 MB` RSS) and well within desktop/laptop demo hardware (`32 GB` RAM workstation).

**Phase 11G Verdict:** **`PASS`** — Performance and memory profile are fully measured and well within interactive presentation tolerances, with documented cache-TTL warmup guidance for `01_Overview`.
