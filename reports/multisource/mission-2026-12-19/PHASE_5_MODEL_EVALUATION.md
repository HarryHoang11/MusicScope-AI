# MusicScope AI — Phase 5 Model Evaluation Report (`HybridSoftVoting_257d`)

**Date:** `2026-12-13`  
**Selected Model:** `HybridSoftVoting_257d` (`hybrid_257d`: 65 Librosa scalar features + 192 log-Mel mean/std/max band features)  
**Source JSON:** [`models/experiments/gtzan_v2/evaluation_report.json`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/evaluation_report.json)  
**Disposition:** `INTERNAL_POC_ONLY` (`verified_real_data = True`, `synthetic_data_used = False`)  

---

## 1. Held-Out Test Summary (`n = 148`)

| Metric | Validation (`n=148`) | Held-Out Test (`n=148`) | Bootstrap 95% CI (`n_bootstrap=1,000`) |
|---|---:|---:|---|
| **Accuracy** | `0.777027` (`77.70%`) | **`0.770270`** (`114/148`, `77.03%`) | **`[0.702703, 0.837838]`** (median `0.770270`) |
| **Balanced Accuracy** | `0.777619` | **`0.770476`** (`77.05%`) | — |
| **Macro Precision** | `0.787432` | **`0.772722`** | — |
| **Macro Recall** | `0.777619` | **`0.770476`** | — |
| **Macro F1** | `0.777186` | **`0.765959`** | **`[0.690540, 0.827516]`** (median `0.760636`) |
| **Weighted F1** | `0.776142` | **`0.765908`** | — |
| **Micro F1** | `0.777027` | **`0.770270`** | — |
| **Mean Average Precision (mAP)** | `0.859962` | **`0.826502`** | — |

### Train+Validation 5-Fold Cross-Validation (`n = 836`, Zero Test Leakage)
- `cv_accuracy_mean`: **`0.773981`** (`std = 0.044446`)
- `cv_macro_f1_mean`: **`0.774453`** (`std = 0.044527`)

---

## 2. Same-Split Baseline Improvement Deltas (Held-Out Test)

| Comparison Baseline | Baseline Test Acc | Baseline Test Macro-F1 | Delta Acc (`HybridSoftVoting_257d`) | Delta Macro-F1 | Verified Improved |
|---|---:|---:|---:|---:|---|
| `DummyPriorBaseline_65f` | `0.101351` | `0.018405` | **`+0.668919`** | **`+0.747554`** | `True` |
| `LogisticRegression_65f` | `0.695946` | `0.695473` | **`+0.074324`** | **`+0.070486`** | `True` |
| `LinearSVC_Calibrated_65f` | `0.682432` | `0.676030` | **`+0.087838`** | **`+0.089929`** | `True` |

*(Historical reference only — `models/experiments/gtzan/` prior to Schema v2 deduplication reported `LinearSVC_Calibrated` test accuracy `0.7047` / macro-F1 `0.6898` and was untouched.)*

---

## 3. Per-Class Held-Out Test Performance

| Genre | Support | Predicted Count | Precision | Recall | F1 | Average Precision |
|---|---:|---:|---:|---:|---:|---:|
| `blues` | `15` | `19` | `0.6316` | `0.8000` | `0.7059` | `0.8861` |
| `classical` | `15` | `16` | `0.9375` | `1.0000` | `0.9677` | `1.0000` |
| `country` | `15` | `17` | `0.6471` | `0.7333` | `0.6875` | `0.7521` |
| `disco` | `15` | `11` | `0.7273` | `0.5333` | `0.6154` | `0.5518` |
| `hiphop` | `15` | `13` | `0.7692` | `0.6667` | `0.7143` | `0.7572` |
| `jazz` | `15` | `14` | `1.0000` | `0.9333` | `0.9655` | `0.9791` |
| `metal` | `14` | `15` | `0.8667` | `0.9286` | `0.8966` | `0.9565` |
| `pop` | `14` | `14` | `0.6429` | `0.6429` | `0.6429` | `0.8098` |
| `reggae` | `15` | `18` | `0.7778` | `0.9333` | `0.8485` | `0.9231` |
| `rock` | `15` | `11` | `0.7273` | `0.5333` | `0.6154` | `0.6494` |

---

## 4. Held-Out Test `10x10` Confusion Matrix (`y_true` rows x `y_pred` cols)

| True \ Pred | `blues` | `classical` | `country` | `disco` | `hiphop` | `jazz` | `metal` | `pop` | `reggae` | `rock` | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`blues`** | **`12`** | `1` | `2` | `0` | `0` | `0` | `0` | `0` | `0` | `0` | `15` |
| **`classical`** | `0` | **`15`** | `0` | `0` | `0` | `0` | `0` | `0` | `0` | `0` | `15` |
| **`country`** | `3` | `0` | **`11`** | `0` | `0` | `0` | `0` | `0` | `0` | `1` | `15` |
| **`disco`** | `0` | `0` | `1` | **`8`** | `3` | `0` | `1` | `1` | `1` | `0` | `15` |
| **`hiphop`** | `0` | `0` | `0` | `0` | **`10`** | `0` | `1` | `2` | `2` | `0` | `15` |
| **`jazz`** | `1` | `0` | `0` | `0` | `0` | **`14`** | `0` | `0` | `0` | `0` | `15` |
| **`metal`** | `0` | `0` | `0` | `0` | `0` | `0` | **`13`** | `0` | `0` | `1` | `14` |
| **`pop`** | `0` | `0` | `2` | `1` | `0` | `0` | `0` | **`9`** | `1` | `1` | `14` |
| **`reggae`** | `0` | `0` | `0` | `0` | `0` | `0` | `0` | `1` | **`14`** | `0` | `15` |
| **`rock`** | `3` | `0` | `1` | `2` | `0` | `0` | `0` | `1` | `0` | **`8`** | `15` |

---

## 5. Scientific Methodological Caveats

1. **No Artist Disjointness (`artist_disjoint_verified = False`):** GTZAN distributes zero upstream artist metadata; identical performers can appear across train/val/test partitions (Sturm, 2013).
2. **Layer-2 Acoustic Near-Duplicates:** Phase 3 logged `6` cross-split Layer-2 acoustic pairs non-destructively (not silently deleted). Real-world generalization on unseen performers is expected to sit conservatively below `77.03%`.
3. **Scope Boundary:** Results apply strictly to GTZAN 10-genre internal POC evaluation (`INTERNAL_POC_ONLY`); MTG-Jamendo production multi-label weights remain un-trained and disabled.
