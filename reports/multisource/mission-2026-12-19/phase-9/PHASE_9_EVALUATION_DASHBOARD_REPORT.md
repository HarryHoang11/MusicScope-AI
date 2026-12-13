# MusicScope AI — Phase 9 Evaluation Dashboard Verification Report

**Date:** `2026-12-13`  
**Canonical Source:** [`models/experiments/gtzan_v2/evaluation_report.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/evaluation_report.json) & [`error_analysis.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/error_analysis.json)  
**UI Component Audited:** [`dashboard/components/backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py) via `pages/09_Model_Evaluation.py` (`AppTest`)  
**Status:** **`VERIFIED`** (`ERR-012` resolved)  

---

## 1. Defect Caught & Remediated (`ERR-012`)

- **Initial Finding:** During live `AppTest` extraction on `pages/09_Model_Evaluation.py`, KPI cards rendered 3-decimal rounded numbers (`0.770`, `0.766`, `0.827`), omitted `Balanced Accuracy (0.7705)`, omitted `114/148` test-correct count, and omitted the bordered Schema v2 reproducibility/CI/split panel on `mode="evaluation"`.
- **Minimal Fix Applied:** Standardized `.4f` formatting across evaluation KPI cards and extracted shared `_render_schema_v2_reproducibility_panel()` inside [`backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py) so both Pages `08` and `09` present exact consistent metrics.

---

## 2. Canonical Artifact vs. Live Page 09 UI Comparison

| Metric / Field | Canonical JSON Value | Rendered UI Text (`Page 09`) | Match |
|---|---|---|---|
| **Best Model (Val-selected)** | `HybridSoftVoting_257d` (`val_macro_f1 = 0.7772`) | `HybridSoftVoting_257d` (`Val Macro-F1: 0.7772`) | **EXACT** |
| **Test Accuracy** | `0.770270...` | **`0.7703`** | **EXACT** |
| **Test Balanced Accuracy** | `0.770476...` | **`Balanced Acc: 0.7705`** | **EXACT** |
| **Test Macro-F1** | `0.765959...` | **`0.7660`** | **EXACT** |
| **Test Weighted-F1** | `0.765908...` | **`0.7659`** | **EXACT** |
| **Test mAP** | `0.826502...` | **`0.8265`** | **EXACT** |
| **Test Samples & Correct Count** | `148` total, `114` correct (`np.trace(confusion_matrix) == 114`) | **`Test: 114/148 đúng (Train 688 / Val 148)`** & **`CI [0.7027, 0.8378] · 114/148 đúng`** | **EXACT** |
| **Bootstrap 95% CIs (`n=1,000`)** | Acc `[0.7027, 0.8378]`, Macro-F1 `[0.6905, 0.8275]` | `CI [0.7027, 0.8378]` & `CI [0.6905, 0.8275] (1,000 resamples)` | **EXACT** |
| **Class Labels Order (`10` classes)** | `['blues', 'classical', 'country', 'disco', 'hiphop', 'jazz', 'metal', 'pop', 'reggae', 'rock']` | Verified identical list in `at09.dataframe` and confusion matrix axes | **EXACT** |
| **Missing Report Behaviour** | `get_backup_benchmark_report("gtzan", experiments_root=tmp_path)` | Returns `None`; UI renders explicit `"CHƯA CÓ MÔ HÌNH ĐƯỢC HUẤN LUYỆN"` warning banner | **EXACT** |
| **MTG-Jamendo Safety Gate** | `trained_model_available = False` | Top `st.error`: `MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN` preserved | **EXACT** |
