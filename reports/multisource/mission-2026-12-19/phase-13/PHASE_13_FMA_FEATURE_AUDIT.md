# PHASE 13 — FMA 518 PRECOMPUTED FEATURES AUDIT REPORT

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Source CSV:** `data/backup/fma/metadata/fma_metadata/features.csv` (`951,117,185` bytes, SHA-1 `b7f2339016af1c31e0293cef18383906992b160c` verified against official `checksums`)
- **Derived Subset Parquet:** `data/processed/migration/fma_small/precomputed_features.parquet` (`21,708,559` bytes, SHA-256 `d516d0de8d34512b0e6eb5d68f09bc5784287e8b56cc8da87c2c30458f4c8391`)

---

## 1. Structural, Numerical, and Linkage Verification

| Audit Dimension | Independent Result | Status |
|---|---|---|
| Row Count (`fma_small` subset) | **`8,000`** rows (`8,000` unique `track_id`, `0` duplicates) | `VERIFIED` |
| Feature Dimensionality | **`518`** numeric columns (`520` total cols incl. `track_id`, `fma_track_id`) | `VERIFIED` |
| Upstream `features.csv` Totals | `106,574` rows × `518` features, `0` NaN, exact 1:1 `track_id` alignment with `tracks.csv` | `VERIFIED` |
| Exact `fma_small` Canonical Linkage | **`8,000 / 8,000`** rows match `canonical_dataset_v2.parquet` (`dataset_id="fma_small"`) | `VERIFIED` |
| `NaN` Count (`8,000 × 518`) | **`0`** (`0 / 4,144,000` cells) | `VERIFIED` |
| `Inf` / `-Inf` Count | **`0`** | `VERIFIED` |
| Zero-Variance Columns | **`0`** | `VERIFIED` |
| Observed Numeric Magnitude | `abs_max = 11,025.0` (consistent with Nyquist/rolloff @ `sr=22050 Hz`) | `VERIFIED` |
| Unique Upstream Artists (`fma_small`) | **`2,309`** (`6,400` train / `800` validation / `800` test) | `VERIFIED` |
| Spotify / Echo Nest Contamination | `echonest.csv` absent/excluded (`echonest_excluded=True`, `PROHIBITED_SPOTIFY_DERIVED_POLICY`) | `VERIFIED` |

### Feature Family Inventory (`11` Families × `7` Temporal Summary Statistics = `518`)
*(7 statistics per bin: `kurtosis`, `max`, `mean`, `median`, `min`, `skew`, `std`)*

| Acoustic Family | Dimensions | Breakdown (`dims / 7` bands/coeffs) |
|---|---:|---|
| `mfcc` | `140` | `20` MFCCs × `7` stats |
| `chroma_cens` | `84` | `12` Chroma CENS × `7` stats |
| `chroma_cqt` | `84` | `12` Chroma CQT × `7` stats |
| `chroma_stft` | `84` | `12` Chroma STFT × `7` stats |
| `spectral_contrast` | `49` | `7` sub-bands × `7` stats |
| `tonnetz` | `42` | `6` tonal centroid dims × `7` stats |
| `rmse` | `7` | `1` RMS energy × `7` stats |
| `spectral_bandwidth` | `7` | `1` spectral bandwidth × `7` stats |
| `spectral_centroid` | `7` | `1` spectral centroid × `7` stats |
| `spectral_rolloff` | `7` | `1` spectral rolloff × `7` stats |
| `zcr` | `7` | `1` zero-crossing rate × `7` stats |
| **Total** | **`518`** | **Exact match to Librosa 2017 FMA baseline** |

---

## 2. Critical License, Authenticity, and Compatibility Restrictions

1. **License Masking Required Before Any ML Training (`2,812 / 8,000` Excluded):**
   Merging `precomputed_features.parquet` with canonical `license_status` reveals that **`35.15%`** of the `8,000` feature rows violate MusicScope AI's conservative license policy:
   - `ELIGIBLE_NC_SA`: **`3,814`** (`47.68%`)
   - `ELIGIBLE_PERMISSIVE`: **`1,374`** (`17.18%`)
   - **`EXCLUDED_ND` (Prohibited):** **`2,790`** (`34.88%`)
   - **`EXCLUDED_UNKNOWN_OR_OTHER` (Prohibited):** **`22`** (`0.28%`)
   - Therefore, even as precomputed-only vectors, at most **`5,188`** rows pass metadata license gating (`2,790` ND + `22` unknown/missing must be masked out).

2. **Strict Non-Interchangeability with MusicScope's `257d` Pipeline:**
   - Active `HybridSoftVoting_257d` (`models/experiments/gtzan_v2/`) consumes **`65`** tabular DSP features (`mean`/`std` of tempo, onset strength, RMS, ZCR, centroid, bandwidth, rolloff, contrast, `13` MFCCs, `12` Chroma) + **`192`** Log-Mel (`mean`/`std`/`min`/`p50`/`p95` summary stats across `64`-band Mel spectrogram, extractor fingerprint `c126b71d2f02bfc1eee26e668b35f35de91c6308e1a16a218ed20ba0a9b0ca51`).
   - FMA's **`518`** vectors use **`20`** MFCCs, `chroma_cens`/`cqt`, `tonnetz`, `skew`/`kurtosis` stats, and upstream Librosa `2017` settings without `tempo_bpm`, `onset_strength`, or `Log-Mel` bands.
   - **Rule Enforced (`interchangeable_with_musicscope_257d=False`):** FMA `518` features **cannot** be fed into GTZAN models, mixed into combined multi-source training with MusicScope `257d` caches, or evaluated alongside raw-audio features.

3. **Zero Local Audio Verification:**
   Because `audio_status="MISSING"` for all `8,000` FMA Small records (`0` MP3s locally), `audit_fma_518_precomputed_features()` explicitly returns **`usable_for_verified_audio_training = False`**. Precomputed features are permitted **only** as clearly labeled **`PRECOMPUTED_FEATURES_ONLY / NOT_AUDIO_VERIFIED`** baseline experiments if isolated from MusicScope's audio-verified pipelines, never as proof of audio-pipeline readiness.
