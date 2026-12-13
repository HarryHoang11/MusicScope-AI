# Phase 1 — License & Rights Audit Summary

**Audit Policy Basis:** Hardened `src/data/canonical_schema_v2.py:classify_license_id()`, `PHASE_2A6_DATASET_RIGHTS_CLOSURE.md`, `src/ingestion/licenses.py`.

---

## 1. Per-Dataset License Verification Results (Live Workspace Data)

1. **`gtzan` (`UNLICENSED_ACADEMIC_BENCHMARK` -> `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`):**
   - `attribution_required=True`, `commercial_use_allowed=False`, `derivatives_allowed=False`, `redistribution_allowed=False`.
   - Eligible ONLY inside `CanonicalSchemaV2Validator(..., allow_internal_poc=True)` for non-commercial internal POC experiments; rejected when `allow_internal_poc=False`.
   - Technical access to `999` local `.wav` files does NOT grant redistribution permission.
2. **`fma_small` (`8,000` tracks in `tracks.csv` `small` subset):**
   - Verified with hardened `classify_license_id()`:
     - `VERIFIED_CC_NC`: **`3,814`** (`ELIGIBLE_NC_SA` metadata candidate, `commercial_use_allowed=False`, `redistribution_allowed=False`)
     - `VERIFIED_CC_PERMISSIVE`: **`1,262`** (`ELIGIBLE_PERMISSIVE` metadata candidate)
     - `VERIFIED_PUBLIC_DOMAIN_OR_CC0`: **`112`**
     - Total license-eligible metadata candidates: **`5,188 / 8,000`** (`64.85%`)
     - Excluded fail-closed: **`2,812 / 8,000`** (`2,790` `EXPLICIT_ND_RESTRICTED` incl. NoDerivs/NoDerivatives/Music Sharing, `17` `AMBIGUOUS_OR_OTHER` incl. Art Libre / Sampling Plus / Noncommercial Sampling Plus, `5` `MISSING_OR_UNKNOWN` `NaN`).
   - All `8,000` FMA rows currently carry `audio_status="MISSING"` and `is_eligible=False` because `0` local MP3 files exist on disk.
3. **`magnatagatune` (`HOLD`):**
   - Unresolved contradiction (`RESEARCH_ONLY_ATTRIBUTION` registry vs `CC BY-NC-SA 3.0` matrix) plus `270` raw vs `230` tagged artist count discrepancy and `0` local MP3s. Blocked from `training` by `HOLD_DATASETS` in Phase 0 schema hardening.
4. **`mtg_jamendo` (`HISTORICAL_REFERENCE_ONLY`):**
   - `55,609` catalog rows, `36,664` eligible license intersection, `36,367` genre-tagged, `0` local audio files (`audio_status="BLOCKED"`). Preserved read-only.
