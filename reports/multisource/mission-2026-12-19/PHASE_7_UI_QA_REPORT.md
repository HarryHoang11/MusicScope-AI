# MusicScope AI — Phase 7 UI & Visualization QA Report

**Date:** `2026-12-13`  
**Verification Method:** Live `streamlit.testing.v1.AppTest` execution across real pages and smoke suite  

---

## 1. Page-by-Page Rendering & Disclosure QA

| Page | Verified Behaviour in `AppTest` | Safety & Provenance Gates Verified |
|---|---|---|
| **Page 01 — Overview** | Rendered cleanly without exception (`test_phase7_integration` + `test_streamlit_smoke`) | Preserves `"Dataset Status & Comparison"` comparison table and honest MTG-Jamendo `BLOCKED` status |
| **Page 03 — Audio Features** | Rendered cleanly with Schema v2 GTZAN cache (`984` tracks, `failed_count=0`, `mel_cached=True`) and `quarantined_records.csv` disclosure (`jazz.00054`, `metal.00058`, `rock.00016`) | Decoupled `cache_v2` Parquet stays intact on disk (`primary_label` & `split` omitted on disk, joined read-only in memory) |
| **Page 08 — Genre Classification** | Displayed `HybridSoftVoting_257d` (`val_macro_f1=0.7772`, `test_acc=0.7703`, 5-fold CV `0.774 ± 0.044`, 95% CIs, baseline deltas, `PASS_TRACK_ONLY_NO_ARTIST_ID`, `6` cross-split Layer-2 pairs) | Explicit `INTERNAL_POC_ONLY` + synthetic opt-in banner separated cleanly |
| **Page 09 — Model Evaluation** | Displayed per-class F1, 10x10 Confusion Matrix, and full downloadable JSON for `gtzan_v2` (`HybridSoftVoting_257d`) | Preserves top red MTG-Jamendo production block error banner (`"MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN"`) |
| **Page 10 — Audio Analyzer** | Synthetic DSP harmonic wave button triggered both 65-feature DSP telemetry and experimental `HybridSoftVoting_257d` GTZAN v2 prediction | Shows both `"MÔ HÌNH PHÂN LOẠI CHƯA KHẢ DỤNG"` MTG notice AND `[EXPERIMENTAL / INTERNAL POC ONLY — NOT FOR PRODUCTION]` card + out-of-distribution synthetic chord warning |
