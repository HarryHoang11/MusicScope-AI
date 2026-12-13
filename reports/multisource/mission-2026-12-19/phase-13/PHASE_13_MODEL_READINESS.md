# PHASE 13 — MULTI-SOURCE MODEL TRAINING READINESS MATRIX

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Existing Baseline Artifact Preserved Untouched:** `models/experiments/gtzan_v2/model_bundle.joblib` (`36,730,761` bytes, SHA-256 `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67`, `INTERNAL_POC_ONLY`)
- **Automated Gate Output (`evaluate_multisource_training_readiness`):** **`AUDIO_ACQUISITION_REQUIRED`** (`multi_source_training_ready = False`, `production_ready = False`)

---

## 1. Seven-Pillar Scientific & Engineering Readiness Matrix

| Dataset / Scope | 1. Verified Audio | 2. Eligible License | 3. Reliable Labels | 4. Valid Source IDs (`track_id` / `artist_id`) | 5. No Train/Test Leakage Verified | 6. Consistent Feature Extraction (`257d` MusicScope) | 7. Reproducible Eval Protocol | Overall Dataset Status |
|---|---|---|---|---|---|---|---|---|
| **GTZAN POC Baseline** (`1,000` -> `984`) | **PASS** (`999` decoded, `984` clean WAVs) | **RESTRICTED** (`RESEARCH_ONLY_UNCLEAR_COPYRIGHT` -> `INTERNAL_POC_ONLY`) | **PASS** (`984/984` validated after quarantining `2` label conflicts) | **PARTIAL** (`track_id` 100% unique; **`artist_id` 100% missing**) | **PARTIAL** (`0` SHA overlap; `artist_disjoint_verified=False`) | **PASS** (`984/984` `cache_v2` `65f + 192d Log-Mel`, `0` NaN) | **PASS** (`HybridSoftVoting_257d`, Test Acc `0.7703`, Macro-F1 `0.7660`, seed `42`) | **`READY_FOR_INTERNAL_POC_ONLY`** *(Untouched)* |
| **FMA Small** (`8,000`) | **FAIL** (`0` MP3s local; `8,000` `MISSING`) | **PARTIAL** (`5,188` eligible: `3,814` NC-SA + `1,374` permissive; **`2,790` ND + `22` unknown excluded**) | **PASS** (`8,000/8,000` balanced `8 × 1,000` `genre_top`, `0` nulls) | **PASS** (`8,000` unique `track_id`, `0` missing `artist_id`, `2,309` artists) | **UPSTREAM OK INTERNALLY; CROSS-SOURCE RISK** (`0` internal leak, but `94` risky cross-source links vs MTG) | **FAIL FOR AUDIO** (`0` local `257d` caches; `518d` CSV unverified & incompatible with `257d`) | **NOT READY** (No local audio hashes or connected-component splits) | **`METADATA_READY_AUDIO_REQUIRED`** *(Precomputed baseline optional ONLY if masked to `5,188` non-ND & clearly separated)* |
| **MagnaTagATune** (`25,863`) | **FAIL** (`0` MP3s local; `25,863` `MISSING`) | **HOLD** (`25,863` `RIGHTS_CONFLICT_HOLD`; Echo Nest file prohibited) | **PARTIAL** (`21,642` tagged / **`4,221` untagged** clips) | **PARTIAL** (`clip_id` unique; **numeric `artist_id` missing**; `270` artist strings) | **FAIL IF NAIVE** (`89,488` intra-song pairs + `52` cross-source twin pairs; needs folder/artist grouping) | **FAIL** (`0` local `257d` caches) | **BLOCKED** (Rights hold + missing audio + multi-label split missing) | **`HOLD_AND_AUDIO_REQUIRED`** |
| **MTG-Jamendo** (`55,609`) | **FAIL** (`0` MP3s local; `55,609` `MISSING`) | **PARTIAL** (`36,664` eligible tags+CC; **`18,859` ND + `86` other excluded**) | **PARTIAL** (`55,215` tagged / **`394` empty genre**; `87` tags) | **PASS** (`55,609` unique `track_id`, `0` missing `artist_id`, `3,565` artists) | **UPSTREAM OK INTERNALLY; CROSS-SOURCE RISK** (`100` cross-source FMA collisions + `49` MTT links) | **FAIL** (`0` local `257d` caches) | **BLOCKED** (Audio unavailable `BLOCKED`) | **`AUDIO_BLOCKED_AND_ACQUISITION_REQUIRED`** |
| **Combined Multi-Source Training** | **FAIL** (**`0` non-GTZAN audio verified**) | **FAIL WITHOUT RECONCILIATION** (`83` cross-source twin license conflicts incl. `12` `EXCLUDED_ND`) | **INCOMPATIBLE TAXONOMIES WITHOUT HEAD/TASK SEPARATION** (`single_label` GTZAN/FMA vs `multi_label` MTG/MTT) | **PARTIAL** (Missing `artist_id` on GTZAN & MTT) | **GATED / NOT YET RUN** (`propose_multisource_group_splits()` built & verified, waiting for verified SHAs) | **FAIL** (`0` non-GTZAN `257d` caches) | **NOT EXECUTABLE** | **`AUDIO_ACQUISITION_REQUIRED`** *(Training skipped intentionally)* |

---

## 2. Quantified Preservation of Active Baseline Model (`gtzan_v2`)

Per Section H rules, existing `gtzan_v2` weights and reports were **verified intact and never retrained or altered**:
- **Best Model:** `HybridSoftVoting_257d` (`65` tabular DSP + `192` Log-Mel stats = `257` dims)
- **Dataset Split:** `984` clean GTZAN WAVs -> `688` train / `148` validation / `148` test (`seed=42`, `artist_disjoint_verified=False` disclosed)
- **5-Fold Train+Val CV (`n=836`):** Accuracy **`0.7740 ± 0.0444`**, Macro-F1 **`0.7745 ± 0.0445`**
- **Held-Out Test (`n=148`):** Accuracy **`0.7703`** (`95%` bootstrap CI `[0.7027, 0.8378]`), Macro-F1 **`0.7660`** (`95%` CI `[0.6905, 0.8275]`), `34` misclassified (`22.97%` error rate)
- **Policy Scope:** Strictly `INTERNAL_POC_ONLY` (`promoted_to_production = False`, `synthetic_data_used = False`, `spotify_data_used = False`)

---

## 3. Why Multi-Source Training Was NOT Attempted in Phase 13

Launching a combined ML training run in Phase 13 would violate core scientific validity rules:
1. Only **`1`** real dataset (`GTZAN`, `984` tracks) has verified audio and `257d` acoustic caches (`89,472` non-GTZAN tracks are `MISSING` audio).
2. Combining GTZAN `257d` features with FMA's upstream `518d` precomputed summary matrix is physically and algorithmically invalid (different DSP extractor, dimensionality, windowing, statistics, and missing-audio unverified provenance).
3. Merging taxonomies (`gtzan_10_genres` vs `fma_small_8_top_genres` vs `mtg_jamendo_87_genres` vs `magnatagatune_188_tags`) requires separate single-label and multi-label task heads (as specified in Phase 2A.7.4), backed by real decoded audio.
4. Synthetic records (`data/synthetic/synthetic_audio_features.parquet`, `240` rows) remain strictly prohibited from real-data training and validation.
