# Phase 2B.1.1 — Security, License & Provenance Hardening Report

**Phase:** `PHASE 2B.1.1` — Hardening Against Identity, License, POC, and Inspection Bypasses

---

## 1. Three-State License Separation (`HIGH-02` Remediation)

Without modifying the 31-column schema definition, [`classify_license_id`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L640-L662) and [`_check_license_consistency`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1435-L1490) now enforce deterministic separation among all three license evidence states:

| State | Examples in `license_id` | Classification | Allowed `license_status` | Training Eligible? |
|---|---|---|---|---|
| **1. Missing License Information** | `None`, `""`, `"Unknown"`, `"Missing"`, `"Unspecified"`, `"None"`, `"N/A"`, `"CC-Unknown"` | `MISSING_OR_UNKNOWN` | Non-eligible excluded statuses only (`EXCLUDED_UNKNOWN_OR_OTHER`) | **No** (Hard `ERROR` if `ELIGIBLE_*` or `is_eligible=True`) |
| **2. Identified but Unverified / Ambiguous / Restricted** | `"NoDerivs"`, `"Attribution-NoDerivs 3.0 France"`, `"All Rights Reserved"`, `"Art Libre"`, `"Sampling+"`, `"Sampling Plus"`, `"Noncommercial Sampling Plus"`, `"Music Sharing"`, `"UNLICENSED_ACADEMIC_BENCHMARK"`, `"Magnatune"`, `"Custom Unmapped"` | `EXPLICIT_ND_RESTRICTED`, `AMBIGUOUS_OR_OTHER`, `UNVERIFIED_RESEARCH_ONLY`, `HOLD_CONFLICT`, `UNRECOGNIZED_OR_UNVERIFIED` | Corresponding restricted/exclusion status (`EXCLUDED_ND`, `EXCLUDED_UNKNOWN_OR_OTHER`, `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, `RIGHTS_CONFLICT_HOLD`) | **No** (`ELIGIBLE_PERMISSIVE` & `ELIGIBLE_NC_SA` fail closed!) |
| **3. Verified License with Explicit Permissions** | `"CC0 1.0 Universal"`, `"Public Domain"`, `"CC BY 4.0"`, `"Attribution"`, `"Attribution-ShareAlike 3.0 International"`, `"Creative Commons Attribution license"`, `"Attribution-NonCommercial-ShareAlike 3.0 International"`, `"CC BY-NC-SA 4.0"` | `VERIFIED_PUBLIC_DOMAIN_OR_CC0`, `VERIFIED_CC_PERMISSIVE`, `VERIFIED_CC_NC` | Strictly `ELIGIBLE_PERMISSIVE` (PD/CC0/CC BY/BY-SA) or `ELIGIBLE_NC_SA` (NC/NC-SA with `commercial_use_allowed=False`) | Conditional on valid PASS audio, artist policy & attribution check |

### Guarantees Enforced
- **No Dataset-to-License Inference:** License validity is never inferred from `dataset_id`.
- **Fail-Closed Allowlist:** Any string not matching a verified CC / PD pattern is denied `ELIGIBLE_PERMISSIVE` and `ELIGIBLE_NC_SA`, avoiding blacklist gaps.
- **No Conflation of Missing vs Unverified vs Verified:** Each category produces dedicated diagnostic error codes (`MISSING_OR_UNKNOWN_LICENSE_CANNOT_BE_ELIGIBLE`, `UNVERIFIED_OR_RESTRICTED_LICENSE_STATUS`, `LICENSE_STATUS_TEXT_CONFLICT`, `LICENSE_ATTRIBUTION_CONFLICT`, `LICENSE_RIGHTS_CONFLICT`).

---

## 2. `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` & Internal POC Boundary (`HIGH-03`)

- Enforced in [`_check_eligibility_and_cross_invariants`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1538-L1549):
  - Approved internal POC datasets are locked to `INTERNAL_POC_ELIGIBLE_DATASETS = frozenset({"gtzan"})` (`L170`).
  - Even on `gtzan`, `is_eligible=True` with `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` **requires `allow_internal_poc=True`** in ALL modes (`strict`, `training`, `catalog_audit`). Without `allow_internal_poc=True`, validation emits `LICENSE_POC_ONLY_NOT_PRODUCTION_ELIGIBLE`.
  - On non-POC datasets (`fma_small`, `mtg_jamendo`, `magnatagatune`), `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` with `is_eligible=True` **always fails** (`UNCLEAR_COPYRIGHT_DATASET_NOT_POC_APPROVED`), even when `allow_internal_poc=True`.
  - Even with `allow_internal_poc=True` on `gtzan`, `commercial_use_allowed=True`, `derivatives_allowed=True`, or `redistribution_allowed=True` remain strictly blocked (`LICENSE_RIGHTS_CONFLICT`).

---

## 3. Boolean Type Safety (`HIGH-01`) & Structural Security (`MEDIUM-01/02/03`)

- `_strict_bool_value()` (`L612-L616`) converts ONLY native `bool` and `np.bool_` to Python `bool` while returning `None` for integers (`0`, `1`), strings (`"true"`), floats, and `None`. Every downstream check uses `_strict_bool_value(...) is True` / `is False`, blocking `np.bool_` identity bypasses completely.
- `inspect_schema_compatibility()` checks column uniqueness (`exact` + `strip().lower()`) before accessing any column values (`_iter_col_series()` uses positional `.iloc[:, idx]`), checks all synthetic indicators including `dataset_id == "synthetic"`, and enforces one-way semantic validation through `CanonicalSchemaV2Validator` before ever reporting `compatible_with_v2=True` or `ready_for_v2_training=True`.

---

## 4. Remaining Limitations (Explicitly Preserved by Phase Scope)

1. **`dataset_builder.py` Leakage Wiring (`Phase 2B.2+`):** Merging the `20` newly defined Schema v2 column names from `NEW_FORBIDDEN_MODEL_COLUMNS_V2` into `src/preprocessing/dataset_builder.py:FORBIDDEN_MODEL_COLUMNS` remains intentionally deferred per Phase `2B.1` / `2B.1.1` file boundary (`dataset_builder.py` untouched).
2. **`src/data/__init__.py` Export Surface:** Per Section 2 authorized-file constraints, `__init__.py` was not modified in Phase `2B.1.1`; direct callers needing `classify_license_id` or `INTERNAL_POC_ELIGIBLE_DATASETS` import from `src.data.canonical_schema_v2`.
3. **Custom Non-CC Verified Licenses:** Any future dataset introducing a permissive license string outside CC BY / CC0 / Public Domain must register an explicit verified pattern in `classify_license_id()` rather than relying on fallback allowance.
