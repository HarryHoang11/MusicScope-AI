# MusicScope AI — Phase 9 Model Artifact & Inference Verification Report

**Date:** `2026-12-13`  
**Verified Files:** [`src/classification/gtzan_v2_trainer.py`](file:///d:/CSA/MusicScope%20AI/src/classification/gtzan_v2_trainer.py), [`src/feature_extraction/extractor.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/extractor.py), [`src/feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py), [`src/services/backup_dataset_service.py`](file:///d:/CSA/MusicScope%20AI/src/services/backup_dataset_service.py), [`src/services/analytics_service.py`](file:///d:/CSA/MusicScope%20AI/src/services/analytics_service.py), [`pages/10_Audio_Analyzer.py`](file:///d:/CSA/MusicScope%20AI/pages/10_Audio_Analyzer.py)  
**Status:** **`VERIFIED`**  

---

## 1. Model Bundle & Preprocessing Parity Audit

- **Loaded Artifact:** [`models/experiments/gtzan_v2/model_bundle.joblib`](file:///d:/CSA/MusicScope%20AI/models/experiments/gtzan_v2/model_bundle.joblib) (SHA-256 `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67`, `36,730,761` bytes).
- **Bundle Schema Verified:**
  - `best_model`: `HybridSoftVoting_257d`
  - `feature_input`: `hybrid_257d` (`65` Librosa features + `192` log-Mel summary stats = `257` dims)
  - `feature_names`: `65` ordered features (`FEATURE_NAMES_EXACT_MATCH = True`)
  - `mel_summary_dims`: `192` (`[mean, std, max]` across `64` Mel bands)
  - `class_names`: `['blues', 'classical', 'country', 'disco', 'hiphop', 'jazz', 'metal', 'pop', 'reggae', 'rock']` (`10` classes)
  - `policy_disposition`: `INTERNAL_POC_ONLY` (`verified_real_data = True`)
- **Live Audio Preprocessing Parity Verification (5 Unseen Test WAVs, Strictly Read-Only):**

| Track ID | True Genre | Predicted Genre | Top Confidence | Prob Sum | `max |live_65 - cached_65|` | `max |live_mel16 - cached_mel16|` | Disposition |
|---|---|---|---:|---:|---:|---:|---|
| `gtzan::blues.00001` | `blues` | `blues` | `0.4886` | `0.9999` | **`0.00e+00`** | **`0.00e+00`** | `INTERNAL_POC_ONLY` |
| `gtzan::classical.00004` | `classical` | `classical` | `0.8026` | `0.9999` | **`0.00e+00`** | **`0.00e+00`** | `INTERNAL_POC_ONLY` |
| `gtzan::country.00000` | `country` | `country` | `0.7233` | `1.0000` | **`0.00e+00`** | **`0.00e+00`** | `INTERNAL_POC_ONLY` |
| `gtzan::disco.00007` | `disco` | `disco` | `0.5486` | `1.0000` | **`0.00e+00`** | **`0.00e+00`** | `INTERNAL_POC_ONLY` |
| `gtzan::hiphop.00004` | `hiphop` | `hiphop` | `0.4480` | `1.0001` | **`0.00e+00`** | **`0.00e+00`** | `INTERNAL_POC_ONLY` |

*(No parameter tuning or model weight modification was performed on the test split.)*

---

## 2. Fail-Closed Fallback & Provenance Checks

- **Missing Model Bundle (`nonexistent_dir_phase9`):** `predict_gtzan_v2_poc_from_waveform()` returns `{"available": false, "policy_disposition": "INTERNAL_POC_ONLY", "reason": "Chưa tìm thấy model bundle GTZAN v2..."}` — zero synthetic fallback.
- **Empty Waveform Input (`np.array([], dtype=np.float32)`):** Fails closed cleanly with `ValueError: Waveform must be a non-empty 1-D mono array`.
- **Service & UI Provenance Accessibility:** `analyze_uploaded_audio_bytes()` exposes `experimental_poc_prediction` containing `model_sha256`, `best_model`, `feature_input`, `policy_disposition`, `promoted_to_production=False`, and `experimental_disclaimer`, while preserving `classification_available=False` and the MTG-Jamendo production block notice.
