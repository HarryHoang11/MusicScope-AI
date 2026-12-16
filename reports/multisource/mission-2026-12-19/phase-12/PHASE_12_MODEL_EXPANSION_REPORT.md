# PHASE 12F — MODEL PIPELINE EXPANSION & EVALUATION REPORT

- **Project:** MusicScope AI
- **Gate Result:** **`EXPANSION_STOPPED_INSUFFICIENT_ELIGIBLE_AUDIO`** *(Existing GTZAN `HybridSoftVoting_257d` `INTERNAL_POC_ONLY` preserved untouched)*

---

## 1. Pre-Training Eligibility Assessment Across All Sources

| Dataset | Verified Local Audio Eligible | Upstream Artist ID | License Clearance for Training/Redistribution | Taxonomy / Feature Compatibility | Eligible for Phase 12 Model Training? |
|---|---:|:---:|---|---|:---:|
| **GTZAN** | `984` WAV (`10` classes) | Unavailable (`artist_disjoint_verified=False`) | `INTERNAL_POC_ONLY` (`RESEARCH_ONLY_UNCLEAR_COPYRIGHT`) | `gtzan_10_genres` (`65F + 192d = 257d` existing bundle) | **Maintain existing POC only (no change)** |
| **FMA (`fma_small` / full)** | **`0` MP3** (`AUDIO_NOT_AVAILABLE`) | Yes | Metadata `5,188` (`small`) CC Non-ND, `2,790` ND excluded | `fma_small_8_top_genres`; upstream `518`-col CSV unverified without local audio | **NO (`0` local audio)** |
| **MagnaTagATune** | **`0` MP3** (`AUDIO_NOT_AVAILABLE`) | Name only (`HOLD`) | `RIGHTS_CONFLICT_HOLD` (`HOLD`) | Multi-label `188` tags (incompatible with GTZAN) | **NO (`0` local audio + HOLD)** |
| **MTG-Jamendo** | **`0` MP3** (`BLOCKED`) | Yes (`3,565` artists) | `36,664` CC Non-ND w/ tags | Multi-label `87/95` tags (incompatible with GTZAN) | **NO (`0` local audio + BLOCKED)** |

---

## 2. Explicit Compliance Decisions (Section 8 Rules)

1. **No Multi-Dataset Training Claim:** Because **only GTZAN** has verified local audio (`984` clean WAVs), MusicScope AI does **not** train or claim any multi-source or expanded audio model in Phase 12.
2. **Precomputed FMA `features.csv` Separation:** Although `8,000` FMA-Small precomputed `518`-col tabular vectors were audited and cached cleanly (`precomputed_features.parquet`, `0` NaN), training on upstream FMA tabular CSVs without local audio decoding/verification violates Phase 12C/12F rules (`"Không dùng metadata để thay thế audio"`, incompatible feature space vs MusicScope `257d` DSP+Mel pipeline, incompatible taxonomy `8` FMA genres vs `10` GTZAN genres).
3. **Preserved Production/Evaluation Integrity:** Existing frozen model `models/experiments/gtzan_v2/model_bundle.joblib` (SHA-256 `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67`) and `evaluation_report.json` (`Test Acc 0.7703`, `Macro-F1 0.7660`, `mAP 0.8265`) remain intact and un-overwritten.
4. **Conditions Required to Unlock Model Expansion:** Downloading and SHA-verifying real audio (`fma_small.zip` ~`7.15 GiB` or official MTG-Jamendo `.tar`s), verifying CC Non-ND / clearance per track, enforcing artist-disjoint group splits (excluding cross-source `174` overlaps), and evaluating a dedicated per-taxonomy model artifact separately from `gtzan_v2`.
