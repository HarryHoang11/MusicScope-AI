# PHASE 11D — INFERENCE REPRODUCIBILITY & EDGE-CASE AUDIT

- **Project:** MusicScope AI
- **Model Artifact Audited:** `models/experiments/gtzan_v2/model_bundle.joblib`
- **Artifact Size & SHA-256:** `36,730,761` bytes | `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67` (`prov_sha_match = True`)
- **Bundle Metadata:** `best_model = HybridSoftVoting_257d`, `feature_input = hybrid_257d`, `feature_count = 65`, `mel_summary_dims = 192` (`257` dims total), `policy_disposition = INTERNAL_POC_ONLY`, `verified_real_data = True`

---

## 1. 5-Track Held-Out Live-Audio vs Cache Feature Parity & Determinism

Executed `scratch/phase11_cd_audit.py` across `5` held-out GTZAN `test`-split tracks from distinct classes, comparing:
1. Direct live `.wav` extraction (`extract_features_from_file` + `compute_log_mel_spectrogram` + `pipe.predict_proba`) against cached `features.parquet` + `mel_spectrograms.npz` predictions (`cache_vs_live_f32_max_abs` and `cache_vs_live_f16_max_abs`).
2. Repeated live calls `predict_gtzan_v2_poc_from_waveform` run 1 vs run 2 (`run1_vs_run2_max_abs`).

| Track ID | True Label | Pred (Live) | Pred (Cached) | Top Conf. | Max Abs Diff vs Cache (`f32`) | Max Abs Diff vs Cache (`f16`) | Run 1 vs Run 2 Diff | Extract Time (`s`) | Predict Time (`s`, cold / warm) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| `gtzan::blues.00001` | `blues` | `blues` | `blues` | `0.4886` | `5.55e-17` | `5.55e-17` | `0.0` | `2.7185` | `0.3890 / 0.4152` |
| `gtzan::classical.00004` | `classical` | `classical` | `classical` | `0.8026` | `6.94e-18` | `6.94e-18` | `0.0` | `0.6162` | `0.4657 / 0.4027` |
| `gtzan::country.00000` | `country` | `country` | `country` | `0.7233` | `1.11e-16` | `1.11e-16` | `0.0` | `0.5356` | `0.4066 / 0.3962` |
| `gtzan::disco.00007` | `disco` | `disco` | `disco` | `0.5486` | `5.55e-17` | `5.55e-17` | `0.0` | `0.5533` | `0.4130 / 0.3908` |
| `gtzan::hiphop.00004` | `hiphop` | `hiphop` | `hiphop` | `0.4480` | `2.78e-16` | `2.78e-16` | `0.0` | `0.5731` | `0.4217 / 0.3990` |

**Result:** `5/5` exact class parity (`<= 2.78e-16` floating-point machine epsilon vs cache) and `0.0` run-to-run drift. Note: `predict_gtzan_v2_poc_from_waveform` loads `model_bundle.joblib` on invocation (~`0.42s` baseline load latency), while warm feature extraction averages `0.5696s` (`tracks 2–5`; initial track `2.7185s` includes Librosa/Numba JIT warmup).

---

## 2. Failure & Edge-Case Matrix (`missing_model` & `analyze_uploaded_audio_bytes`)

Verified directly with zero writes to workspace `outputs/`:

| Test Case | API Under Test | Observed Behavior | Safety Assessment |
|---|---|---|---|
| **Missing model bundle** (`bundle_dir=empty`) | `predict_gtzan_v2_poc_from_waveform` | Returns structured `{'available': False, 'policy_disposition': 'INTERNAL_POC_ONLY', 'reason': 'Chưa tìm thấy model bundle GTZAN v2...'}` | **PASS** — explicit unavailable state, no crash or synthetic fallback |
| **Empty payload (`0` bytes)** | `analyze_uploaded_audio_bytes(b"", "empty.wav")` | Raises `ValueError("Uploaded file is empty (0 bytes).")` | **PASS** — fail-closed |
| **Unsupported extension (`.txt`)** | `analyze_uploaded_audio_bytes(b"1234", "bad.txt")` | Raises `ValueError("Unsupported audio format '.txt'...")` | **PASS** — fail-closed |
| **Corrupt audio bytes** | `analyze_uploaded_audio_bytes(b"NOT_A_VALID...", "corrupt.wav")` | Raises `ValueError("Audio failed integrity validation (FAIL_SOUNDFILE_DECODE)...")` | **PASS** — fail-closed |
| **macOS AppleDouble `._blues.00000.wav`** | `analyze_uploaded_audio_bytes(appledouble_bytes, "._blues.00000.wav")` | Raises `ValueError("Audio failed integrity validation (FAIL_SOUNDFILE_DECODE)...")` | **PASS** — corrupt resource fork rejected safely |
| **Too-short audio (`0.5s` `< 1.0s`)** | `analyze_uploaded_audio_bytes(short_0_5s, "short.wav")` | Raises `ValueError("Audio failed integrity validation (FAIL_TRUNCATED): Decoded duration shorter than threshold...")` | **PASS** — duration threshold enforced |
| **Silent `2.0s` mono WAV (`np.zeros`)** | `analyze_uploaded_audio_bytes(silent_2s, "silent.wav")` | `status='PASS'`, `duration_seconds=2.0`, `channels_native=1`, `poc_avail=True`, `nan_feat=False`, `nan_prob=False` *(emits benign Librosa pitch tuning UserWarning)* | **PASS** — finite output, no NaN/Inf propagation |
| **Stereo `2.0s` WAV (`440 Hz`, 2ch)** | `analyze_uploaded_audio_bytes(stereo_2s, "stereo.wav")` | `status='PASS'`, `duration_seconds=2.0`, `channels_native=2`, `poc_avail=True`, `nan_feat=False`, `nan_prob=False` | **PASS** — clean mono downmix & finite prediction |

---

## 3. Inference Reproducibility Verdict

- **Status:** **`PASS`** — Bit-accurate cache-to-live inference alignment (`<= 2.78e-16`), exact deterministic repeatability (`0.0`), and validated fail-closed edge/missing-model safeguards.
