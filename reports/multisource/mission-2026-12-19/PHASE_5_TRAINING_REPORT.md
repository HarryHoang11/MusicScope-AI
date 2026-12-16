# MusicScope AI — Phase 5 Model Training Report (`gtzan_v2`)

**Date:** `2026-12-13`  
**Phase Status:** **`VERIFIED`**  
**Trainer Module:** [`src/classification/gtzan_v2_trainer.py`](file:///d:/CSA/MusicScope%20AI/src/classification/gtzan_v2_trainer.py) (`gtzan_v2_trainer_1.0.0`)  
**Dataset:** GTZAN (`gtzan`, Schema v2 clean unique corpus = `984` tracks)  
**Policy Disposition:** `INTERNAL_POC_ONLY` (`promoted_to_production = False`)  

---

## 1. Execution & Verification Summary

- **Pre-training Verification (`compileall` + pytest):**
  - Resolved circular import defect **`ERR-009`** cleanly by extracting atomic file-write primitives into leaf [`src/data/atomic_io.py`](file:///d:/CSA/MusicScope%20AI/src/data/atomic_io.py).
  - `compileall` passed (`COMPILEALL_EXIT=0`).
  - Phase 2–5 unit tests passed: **`8 passed, 2 warnings in 25.19s`** (`PYTEST_EXIT=0`, including [`tests/unit/test_gtzan_v2_trainer_phase5.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_gtzan_v2_trainer_phase5.py)).
- **Live Retraining Command:** `.venv\Scripts\python.exe -m src.classification.gtzan_v2_trainer` (`TRAIN_EXIT=0`, duration `24s`).
- **Artifacts Written:** [`models/experiments/gtzan_v2/`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2) (`model_bundle.joblib`, `model_config.json`, `evaluation_report.json`, `model_provenance.json`, `error_analysis.json`). Legacy `models/experiments/gtzan/` and `models/trained/` were left untouched.

---

## 2. Dataset Partition, Leakage Controls & Candidate Models

- **Corpus & Split:** `984` deduplicated verified WAV tracks (`688` train / `148` validation / `148` test; stratified single-label 10-genre classification: `blues`, `classical`, `country`, `disco`, `hiphop`, `jazz`, `metal`, `pop`, `reggae`, `rock`).
- **Selection Rule:** Candidate selection uses **validation `macro_f1` only** (`selection_split = "validation"`). Held-out test metrics (`evaluation_split = "test"`) remain strictly unseen during selection.
- **Leakage Controls Enforced:**
  1. `SimpleImputer` and `StandardScaler` fit inside scikit-learn `Pipeline` steps on training folds only.
  2. `select_model_features()` filters against Phase 2 `FORBIDDEN_MODEL_COLUMNS` (`65` scalar acoustic features verified; zero target/provenance/path columns).
  3. Acoustic cache (`cache_v2/gtzan/acoustic/`) is strictly decoupled from split/label columns and verified by SHA-256 + `extractor_fingerprint`.
  4. `5`-fold Stratified CV (`836` samples) uses `train + validation` only (`n_test = 148` strictly excluded).
- **Deprecations Observed (Non-Blocking):** `scikit-learn 1.9.1` emitted `FutureWarning` on `SVC(probability=True)` noting future removal in `1.11` in favor of `CalibratedClassifierCV(SVC(), ensemble=False)`.

---

## 3. Candidate Model Validation & Test Leaderboard

| Candidate Model | Feature Input | Dims | Val Accuracy | Val Macro-F1 | Test Accuracy | Test Balanced Acc | Test Macro-F1 | Test mAP |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`HybridSoftVoting_257d`** *(Selected)* | `hybrid_257d` | `257` | **`0.7770`** | **`0.7772`** | **`0.7703`** | **`0.7705`** | **`0.7660`** | **`0.8265`** |
| `LogisticRegression_65f` | `librosa_65f` | `65` | `0.7568` | `0.7603` | `0.6959` | `0.6971` | `0.6955` | `0.8173` |
| `HybridRBF_SVC_257d` | `hybrid_257d` | `257` | `0.7297` | `0.7332` | `0.7230` | `0.7243` | `0.7209` | `0.8051` |
| `HybridMLP_257d` | `hybrid_257d` | `257` | `0.7365` | `0.7249` | `0.7027` | `0.7048` | `0.6905` | `0.7542` |
| `LinearSVC_Calibrated_65f` | `librosa_65f` | `65` | `0.7230` | `0.7179` | `0.6824` | `0.6843` | `0.6760` | `0.7926` |
| `RandomForest_65f` | `librosa_65f` | `65` | `0.7162` | `0.7075` | `0.6892` | `0.6886` | `0.6858` | `0.7875` |
| `HistGradientBoosting_65f` | `librosa_65f` | `65` | `0.7095` | `0.7071` | `0.7162` | `0.7171` | `0.7121` | `0.7968` |
| `HybridExtraTrees_257d` | `hybrid_257d` | `257` | `0.7027` | `0.6989` | `0.6757` | `0.6767` | `0.6676` | `0.7416` |
| `MelSpectrogramMLP_192d` | `log_mel_192d` | `192` | `0.6216` | `0.6128` | `0.6284` | `0.6310` | `0.6124` | `0.6613` |
| `DummyPriorBaseline_65f` | `librosa_65f` | `65` | `0.1014` | `0.0184` | `0.1014` | `0.1000` | `0.0184` | `0.1000` |
