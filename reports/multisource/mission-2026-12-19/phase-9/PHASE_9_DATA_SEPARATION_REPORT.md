# MusicScope AI — Phase 9 Real vs. Synthetic Data Separation Report

**Date:** `2026-12-13`  
**Automated Runtime Verification:** [`tests/integration/test_phase9_acceptance.py`](file:///d:/CSA/MusicScope%20AI/tests/integration/test_phase9_acceptance.py) (`test_phase9_real_vs_synthetic_ui_separation_across_pages` — **PASSED**) & [`tests/unit/test_synthetic_separation_phase6.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_synthetic_separation_phase6.py)  
**Status:** **`VERIFIED`**  

---

## 1. End-to-End User-Visible Data Provenance Verification

| Surface / Route | Observed Real-Data State | Observed Synthetic / Unavailable State | Matches Manifests |
|---|---|---|---|
| **Page `01_Overview.py`** | Displays `999` raw decoded / `1` corrupt adapter table + explicit Schema v2 reconciliation caption: `1,000 WAV → 984 bản ghi sạch duy nhất / 13 bản trùng lặp / 3 cách ly (INTERNAL_POC_ONLY)`, `Train 688 / Val 148 / Test 148` | FMA Small (`8,000` meta, `0` audio), MagnaTagATune (`25,863` meta, `0` audio, `HOLD`), MTG-Jamendo (`55,609` meta, `0` audio, `BLOCKED`) shown accurately as non-audio | **YES** |
| **Page `03_Audio_Features.py`** | Displays `REAL DATA — GTZAN — INTERNAL POC ONLY · DỮ LIỆU THẬT ĐÃ XÁC MINH`, `984` extracted (`0` cache failed), `65` Librosa + `(64, 128)` Mel, and surfaces `quarantined_records.csv` (`jazz.00054`, `metal.00058`, `rock.00016`) | MTG-Jamendo shows blocked audio `st.error`; synthetic preview requires explicit user toggle | **YES** |
| **Page `08_Genre_Classification.py`** | Displays `REAL DATA — GTZAN — INTERNAL_POC_ONLY` (`HybridSoftVoting_257d`), zero `SYNTHETIC` token inside real benchmark banners | Toggling synthetic preview renders `⚠️ WARNING · DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA (SYNTHETIC)` | **YES** |
| **Page `09_Model_Evaluation.py`** | MTG-Jamendo production banner stays blocked (`MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN`); GTZAN section explicitly titled `REAL DATA — GTZAN — INTERNAL_POC_ONLY` | Synthetic evaluation preview remains opt-in and never enters `gtzan_v2` metrics | **YES** |
| **Page `10_Audio_Analyzer.py`** | Classifies uploaded WAV ephemerally under `[EXPERIMENTAL / INTERNAL POC ONLY]` while leaving MTG `classification_available=False` notice intact | 4s DSP test chord (`SYNTHETIC_440Hz_test_signal.wav`) renders `🧪 DỮ LIỆU MÔ PHỎNG ... SYNTHETIC` warning + out-of-distribution notice | **YES** |
| **Page `12_Listener_Trends.py`** | Default load renders `INSUFFICIENT REAL LISTENER DATA` (`0` real surveys, `0` real sessions) | Opt-in toggle renders `SYNTHETIC DATA` banner (`role="alert"`) cleanly | **YES** |

---

## 2. Training / Validation / Test Isolation Confirmation

- `assert_no_synthetic_records()` enforces runtime fail-closed rejection on synthetic markers (`dataset_id="synthetic"`, `is_synthetic=True`, `IS_SYNTHETIC`, `synth_track_*`) at Schema v2 validation, acoustic cache (`pipeline.py`), split builder (`multisource_splits.py`), and `gtzan_v2_trainer.py`.
- Zero synthetic rows exist in `eligible_tracks.parquet` (`984`), `split_assignments.parquet` (`688/148/148`), `cache_v2/gtzan/acoustic/features.parquet` (`984`), or `models/experiments/gtzan_v2/` (`synthetic_data_used = False`).
