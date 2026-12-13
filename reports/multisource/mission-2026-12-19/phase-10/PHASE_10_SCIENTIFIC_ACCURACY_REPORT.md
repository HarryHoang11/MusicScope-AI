# MusicScope AI — Phase 10 Scientific Accuracy & Model Evaluation Audit

**Date:** `2026-12-13`  
**Canonical Sources:** [`evaluation_report.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/evaluation_report.json), [`error_analysis.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/error_analysis.json), [`model_provenance.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/model_provenance.json), [`migration_manifest.json`](file:///d:/CSA/MusicScope%20AI/data/processed/migration/gtzan/migration_manifest.json), [`split_manifest.json`](file:///d:/CSA/MusicScope%20AI/data/processed/splits/gtzan_v2/split_manifest.json)  
**Status:** **`VERIFIED`**  

---

## 1. Three-Tier Data Source Separation Matrix Verified Across Pages

| Category | Verified Dataset(s) | Exact Counts & Status Shown | Strict Scope Disclosure Verified |
|---|---|---|---|
| **REAL DATA (`INTERNAL_POC_ONLY`)** | **GTZAN** (`gtzan_10_genres`) | `1,000` discovered WAVs → **`984` clean unique tracks** (`13` exact SHA dups rejected, `3` quarantined: `jazz.00054` + conflicting `metal.00058`/`rock.00016`); Splits **`688` train / `148` val / `148` test**; `984/984` acoustic features extracted | Always tagged `REAL DATA — GTZAN — INTERNAL POC ONLY`; never called production; `artist_disjoint_verified=False` & `6` cross-split Layer-2 pairs disclosed |
| **SYNTHETIC DATA (`DEMONSTRATION ONLY`)** | Synthetic Audio (`240` rows) & Mock Listener Demo (`12`), 440Hz DSP chord (`10`) | Explicitly opt-in (`use_synthetic_preview` / `Tạo Tệp WAV Sóng hài Kiểm thử`); blocked at runtime via `assert_no_synthetic_records()` | Banner `DỮ LIỆU MÔ PHỎNG — SYNTHETIC` required; never mixed into real training/val/test metrics (`synthetic_data_used=False`) |
| **DATA SOURCES NOT AVAILABLE** | **MTG-Jamendo**, **FMA Small**, **MagnaTagATune** | MTG-Jamendo (`55,609` meta, `0` local MP3, `BLOCKED`); FMA Small (`8,000` meta / `5,188` verified CC, `0` local audio); MagnaTagATune (`25,863` meta, `0` local MP3, `HOLD`) | `models/trained/` remains empty (`trained_model = False`); top red `MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN` gate preserved on Pages 08, 09, 10, 11 |

---

## 2. Phase 10C Canonical vs. Live Page 09 Dashboard Metric Verification

Verified both programmatically via `tests/integration/test_phase9_acceptance.py` AND visually via Chromium on `http://localhost:8501/Model_Evaluation`:

| Metric / Property | Canonical Artifact Value | Rendered UI Value (`Page 09`) | Exact Match |
|---|---:|---:|---|
| **Accuracy (Test `n=148`)** | `0.770270...` | **`0.7703`** | **YES** |
| **Balanced Accuracy** | `0.770476...` | **`0.7705`** | **YES** |
| **Macro-F1** | `0.765959...` | **`0.7660`** | **YES** |
| **Weighted-F1** | `0.765908...` | **`0.7659`** | **YES** |
| **mAP (Mean Avg Precision)** | `0.826502...` | **`0.8265`** | **YES** |
| **Test Correct / Total** | `114 / 148` (`34` misclassified) | **`Test: 114/148 đúng (Train 688 / Val 148)`** | **YES** |
| **CV 5-Fold Accuracy (`n=836`, Train+Val)** | `0.773981 ± 0.044446` | **`0.7740 ± 0.0444`** | **YES** |
| **CV 5-Fold Macro-F1 (`n=836`, Train+Val)** | `0.774453 ± 0.044527` | **`0.7745 ± 0.0445`** (`ERR-019` fixed) | **YES** |
| **Test Accuracy 95% Bootstrap CI** | `[0.702703, 0.837838]` | **`CI [0.7027, 0.8378]`** (`1,000` resamples) | **YES** |
| **Test Macro-F1 95% Bootstrap CI** | `[0.690540, 0.827516]` | **`CI [0.6905, 0.8275]`** | **YES** |
| **Confusion Matrix & Class Order** | `10 x 10` matrix (`sum=148`, `trace=114`), alphabetical `['blues', ..., 'rock']` | `10 x 10` heatmap + full-width 7-column `.4f` table in identical alphabetical order | **YES** |
| **Training/Test Parity** | Model weights never tuned on test; SHA-256 `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67` | Bit-identical inference on tested WAVs (`max \|live_65 - cached_65\| = 0.00e+00`) | **YES** |
