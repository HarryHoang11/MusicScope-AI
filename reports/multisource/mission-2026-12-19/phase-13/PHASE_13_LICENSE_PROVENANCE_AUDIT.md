# PHASE 13 — LICENSE & PROVENANCE COMPLIANCE AUDIT REPORT

- **Project:** MusicScope AI
- **Workspace:** `D:\CSA\MusicScope AI`
- **Deployment Policy Scope:** `RESEARCH` (`INTERNAL_POC_ONLY` / academic experimentation; zero commercial redistribution rights claimed)
- **Audited Artifacts:** `canonical_dataset_v2.parquet` (`90,472` records), `fma_full_metadata.parquet` (`106,574` records), `models/experiments/gtzan_v2/model_provenance.json`

---

## 1. Separation of Metadata Rights vs Audio Rights & Per-Source Compliance

A core governance distinction enforced in MusicScope AI is that **metadata/annotation rights do not grant audio reproduction or unrestricted ML derivative rights**:

| Source Dataset | Metadata / CSV License | Audio Asset License Status | Unified Canonical Counts (`90,472`) | Commercial Use Allowed? | Attribution Required? | Raw Audio Redistribution? | Governance Disposition |
|---|---|---|---|---:|---:|---:|---|
| **MTG-Jamendo** (`55,609`) | `CC BY-NC-SA 4.0` (Code: Apache-2.0) | Track-level CC in `audio_licenses.txt`: `23,631` `ELIGIBLE_NC_SA`, `13,033` `ELIGIBLE_PERMISSIVE`, **`18,859` `EXCLUDED_ND`**, **`86` `EXCLUDED_UNKNOWN_OR_OTHER`** | `55,609` (`0` audio local; `0` eligible until audio acquired) | **Partial/Track-Scoped (`13,033` CC BY/BY-SA; `0` dataset-wide)** | **YES** (`55,609/55,609`) | **NO (`0/55,609`)** | `METADATA_VERIFIED_AUDIO_BLOCKED` |
| **FMA Small** (`8,000`) *(of `106,574` FMA Full)* | `CC BY 4.0` (`fma_metadata.zip`, SHA-1 verified) | Track-level CC (`63` license variants in `small`; `114` in `tracks.csv`): `3,814` `ELIGIBLE_NC_SA`, `1,374` `ELIGIBLE_PERMISSIVE`, **`2,790` `EXCLUDED_ND`**, **`22` `EXCLUDED_UNKNOWN_OR_OTHER`** | `8,000` (`0` audio local; `0` eligible until audio acquired) | **Partial/Track-Scoped (`1,374` permissive in `small`)** | **YES** (`7,888/8,000` non-CC0) | **NO (`0/8,000`)** | `CONDITIONAL_RESEARCH_CANDIDATE_METADATA_ONLY` (`echonest.csv` banned/absent) |
| **FMA Full Reference** (`106,574`) | `CC BY 4.0` | `51,825` `ELIGIBLE_NC_SA`, `11,154` `ELIGIBLE_PERMISSIVE`, **`42,849` `EXCLUDED_ND`**, **`746` `EXCLUDED_UNKNOWN_OR_OTHER`** (`3,153` `raw_tracks`-only excluded) | Cataloged in `fma_full_metadata.parquet` (not in `90,472` small-only unified set) | **Partial (`11,154` permissive only)** | **YES** | **NO** | Reference catalog; `358 MB` CSVs excluded from GitHub push |
| **MagnaTagATune** (`25,863`) | Research Attribution (Law et al., ISMIR 2009) | Magnatune `CC BY-NC-SA 3.0` / unclear commercial rights (**`25,863` `RIGHTS_CONFLICT_HOLD`**) + Echo Nest companion file strictly banned | `25,863` (`0` audio local; `HOLD_UNVERIFIED`) | **NO (`0/25,863`)** | **YES** (`25,863/25,863`) | **NO (`0/25,863`)** | `HOLD_PENDING_AUDIO_AND_RIGHTS_REVIEW` |
| **GTZAN** (`1,000`) | Directory structure only | Unlicensed personal CD/radio benchmark excerpts (`RESEARCH_ONLY_UNCLEAR_COPYRIGHT`) | `1,000` (`999` pass, `1` corrupt, `984` clean `is_eligible=True`) | **NO (`0/1,000`)** | **YES** (`1,000/1,000` citations) | **NO (`0/1,000`)** | `INTERNAL_POC_ONLY` (Strict Academic POC only) |

---

## 2. Provenance Completeness Verification

- **`metadata_sha256` & `dataset_version`:** Present with **`0` nulls** across all `90,472` unified records (`1` distinct source-file provenance hash/version per dataset).
- **`artist_id` & `album_id` Honesty:** Strictly populated where upstream provides authentic IDs (`8,000/8,000` FMA Small, `55,609/55,609` MTG-Jamendo), and left cleanly `None` without fabrication where absent (`1,000/1,000` GTZAN -> `PARTIAL_MISSING_ARTIST_ID`; `25,863/25,863` MagnaTagATune -> `HOLD_UNVERIFIED`).
- **Audio Hashes (`audio_sha256`):** Populated strictly for local decoded/checked GTZAN WAVs (`1,000/1,000`); left `None` (`PARTIAL_MISSING_AUDIO_HASH`) for all `89,472` missing-audio records.
- **No Prohibited Sources:** Zero Spotify API calls/features, zero `echonest.csv` columns, zero OpenMIC-2018 records (`HOLD`), zero Million Song Dataset (`EXCLUDE`), and zero synthetic records (`assert_no_synthetic_records()` verified).

---

## 3. Cross-Source License Conflict Resolution Policy

Phase 13 discovered **`83` cross-source `(artist, title)` candidate pairs with mismatching `license_status`**, including **`12` `Likely duplicate` FMA↔MTG pairs** where one repository grants `ELIGIBLE_PERMISSIVE` / `ELIGIBLE_NC_SA` while the other marks the identical artist+title track as **`EXCLUDED_ND`** (plus `52` pairs linking FMA/MTG eligible tracks to MagnaTagATune's `RIGHTS_CONFLICT_HOLD`).

**Required Compliance Rule (`strictest_license_status` implemented in [`phase13_scientific_audit.py`](file:///d:/CSA/MusicScope%20AI/src/validation/phase13_scientific_audit.py)):**
When physical audio hashes confirm that two datasets share the same recording, downstream training filters **must apply the most restrictive license status across the equivalence class**:
1. Any twin linked to `EXCLUDED_ND` or `EXCLUDED_UNKNOWN_OR_OTHER` must inherit exclusion from ML derivative weights unless explicit clearing documentation overrides the ND tag.
2. No track classified `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` (`GTZAN`) or `RIGHTS_CONFLICT_HOLD` (`MagnaTagATune`) may be promoted into permissive or production training subsets.
3. Protected release bundles (`dist/MusicScope_AI_Complete.zip` & `models/experiments/gtzan_v2/model_bundle.joblib`) remain strictly isolated from redistribution with intact SHA-256 checksums.
