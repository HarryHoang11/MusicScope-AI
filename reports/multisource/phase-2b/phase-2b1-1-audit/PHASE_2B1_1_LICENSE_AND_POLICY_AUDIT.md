# Phase 2B.1.1 — Independent License, Rights & Policy Audit

**Project:** MusicScope AI  
**Repository:** `D:\CSA\MusicScope AI` (`phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`)  
**Policy Reference Baselines:** [`PHASE_2A6_DATASET_RIGHTS_CLOSURE.md`](file:///d:/CSA/MusicScope%20AI/reports/multisource/phase-2a/phase-2a6/PHASE_2A6_DATASET_RIGHTS_CLOSURE.md), [`PHASE_2A7_3_DATASET_DECISION.md`](file:///d:/CSA/MusicScope%20AI/reports/multisource/phase-2a/phase-2a7-3/PHASE_2A7_3_DATASET_DECISION.md), [`PHASE_2A7_4_ARCHITECTURE_DECISIONS.md`](file:///d:/CSA/MusicScope%20AI/reports/multisource/phase-2a/phase-2a7-4/PHASE_2A7_4_ARCHITECTURE_DECISIONS.md), [`PHASE_2A7_4_CANONICAL_SCHEMA_V2.md`](file:///d:/CSA/MusicScope%20AI/reports/multisource/phase-2a/phase-2a7-4/PHASE_2A7_4_CANONICAL_SCHEMA_V2.md), [`src/ingestion/licenses.py`](file:///d:/CSA/MusicScope%20AI/src/ingestion/licenses.py)

---

## 1. Epistemic Distinction: String Parsing vs Legal Rights Verification (**Verified Facts & Unverified Assumptions**)

1. **What `classify_license_id()` Actually Does (Static-Analysis Finding):** [`classify_license_id()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L640-L661) performs **syntactic classification of a caller-supplied string `license_id`**. It does **not** authenticate upstream metadata signatures, match Jamendo/FMA track license URLs against audio hashes, verify whether metadata CC licenses cover derived audio/charts, or establish redistribution clearance.
2. **Dataset-to-License Inference Check (Static-Analysis Finding):** [`_check_license_consistency()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1435-L1490) does **not** infer `VERIFIED_*` license status from `dataset_id`. Passing `dataset_id="fma_small"` with `"Unknown"` fails closed (`MISSING_OR_UNKNOWN_LICENSE_CANNOT_BE_ELIGIBLE`).
3. **Unverified Assumption Explicitly Flagged:** Even when `classify_license_id("CC BY 4.0")` succeeds, proving that the upstream track, audio recording, and extracted artifacts are legally covered by that license remains **unverified** by Canonical Schema v2 validation (`PHASE_2A6_DATASET_RIGHTS_CLOSURE.md` keeps FMA, MTG, Magna, and GTZAN artifact redistribution at `NO` / `UNRESOLVED`).

---

## 2. Critical License & Rights Defects Verified in Phase `2B.1.1`

### 2.1 `NEW-HIGH-01` — Open Suffix Wildcard Enables ND, NC, and Unverified-License Bypasses (**Test Evidence & Static-Analysis Finding**)
- **Location:** [`_CC_PERMISSIVE_RE`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L248-L251), [`_CC_NC_RE`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L252-L255), [`ND_LICENSE_MARKERS`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L222-L230), [`classify_license_id()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L640-L661).
- **Mechanism:** Both CC regexes allow `(?:\s+\d+\.\d+(?:[\s:().a-zA-Z0-9_-]*)?)?` after the license family and `<major>.<minor>` digits (apparently intended to accept jurisdiction strings like `"3.0 United States"` and one FMA note `"3.0 (Will Not Appear in Vimeo Music Store)"`). Because classification only rejects matches against small substring tuples/token sets before evaluating `_CC_NC_RE` / `_CC_PERMISSIVE_RE`:
  1. **`"(ND)"` bypasses `ND_LICENSE_MARKERS`:** `ND_LICENSE_MARKERS` contains `"-nd"`, `"by-nd"`, `"no-deriv"`, `"noderiv"`, `"no deriv"`, `"no_deriv"`, `"music sharing"`, NOT `"nd"` on word boundaries such as `"(ND)"`. Therefore **`"CC BY 4.0 (ND)"`** classifies as **`VERIFIED_CC_PERMISSIVE`** and passes `training` mode with `is_eligible=True, derivatives_allowed=True` and `ready_for_v2_training=True`!
  2. **Embedded restriction/unknown words bypass checks:** **`"CC BY 4.0 Commercial Forbidden"`**, **`"CC BY 4.0 - Unknown Terms"`**, **`"CC BY 4.0 Unverified Draft"`**, **`"Attribution 3.0 Custom Research Only"`**, **`"Attribution 99.9 Fake Version (Restrictions Apply)"`**, **`"Attribution 4.0 - No Redistribution"`** all classify as **`VERIFIED_CC_PERMISSIVE`**, while **`"CC BY-NC-SA 4.0 (Draft - Unverified)"`** classifies as **`VERIFIED_CC_NC`** (`ready_for_v2_training=True`).
- **Violation of Section 4 Criteria:** Directly violates criteria #2 (*"A string that merely resembles a Creative Commons identifier is not sufficient evidence of verification"*), #4 (*"NC licenses cannot be marked commercial-use allowed"* — via `"CC BY 4.0 Commercial Forbidden"`), and #5 (*"ND restrictions cannot be bypassed"* — via `"CC BY 4.0 (ND)"`).
- **Required Fix Scope (Next Revision):** Replace open-ended `[\s:().a-zA-Z0-9_-]*` suffix matching with an explicit allowlist of verified CC jurisdiction names + documented FMA parenthetical variants, require valid CC version numbers (`1.0`, `2.0`, `2.1`, `2.5`, `3.0`, `4.0`), and enforce word-boundary detection for `"nd"`/`"unknown"`/`"unverified"`/`"forbidden"`/`"research only"`/`"no redistribution"`.

### 2.2 `NEW-MEDIUM-02` (Sub-Finding A) — Permissive vs Non-Commercial Flag Semantics Overlap (**Test Evidence & Static-Analysis Finding**)
- **Location:** [`_check_license_consistency()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1444-L1490).
- **Verified Semantic Confusions:**
  1. `"CC BY 4.0"` + `license_status="ELIGIBLE_PERMISSIVE"` passes even with **`commercial_use_allowed=False`** and/or **`derivatives_allowed=False`** (observed `8/8` `attr=True` flag combinations pass in strict/training!). Setting `ELIGIBLE_PERMISSIVE` while denying derivatives contradicts ML feature/weight extraction semantics documented in Schema v2 (`L57`).
  2. `"CC BY 4.0"` passes with `license_status="ELIGIBLE_NC_SA"` (`nc_ok=True`), blurring NC-only restrictions with permissive terms.
  3. `"CC BY-NC-SA 4.0"` + `license_status="ELIGIBLE_NC_SA"` passes with **`redistribution_allowed=True`**, whereas Phase `2A` rights closure does not clear audio/derived redistribution for NC datasets (`redistribution_allowed=False` unless explicit clearance exists).

### 2.3 Raw License URLs in MTG Metadata (**Verified Fact**)
- Inspecting all `92` unique `license_url` strings in local `data/manifests/audio_licenses.csv` (e.g., `http://creativecommons.org/licenses/by/3.0/`) shows `classify_license_id()` returns `UNRECOGNIZED_OR_UNVERIFIED` for non-ND URLs and `EXPLICIT_ND_RESTRICTED` for ND URLs (`by-nd`/`by-nc-nd`). Wait: all `7` MTG `license_name` values (`Creative Commons Attribution-Non-Commercial-Share-Alike license`, etc.) classify properly. Phase `2B.2` adapters MUST pass normalized license names (or extend `classify_license_id` with exact canonical CC URL regexes matching `src/ingestion/licenses.py:17-24`).

---

## 3. Audit of `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` & Phase 2A Policy Alignment (`HIGH-03`)

### 3.1 Verified Policy Behavior (`INTERNAL_POC_ELIGIBLE_DATASETS`)
- [`INTERNAL_POC_ELIGIBLE_DATASETS`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L170) contains only `{"gtzan"}`.
- Callers of `allow_internal_poc`: only `CanonicalSchemaV2Validator` (`validate_canonical_v2_dataframe`, `validate_canonical_v2_record`, and [`inspect_schema_compatibility()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1762,L1775) where `allow_internal_poc=False`). Zero production training or adapter callers set `allow_internal_poc=True`.
- Verified protections: `gtzan` with `is_eligible=True` and `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` fails when `allow_internal_poc=False` across all modes; `fma_small`, `mtg_jamendo`, `magnatagatune`, and unknown datasets fail even when `allow_internal_poc=True`; `commercial_use_allowed`, `derivatives_allowed`, and `redistribution_allowed` must all be `False`.

### 3.2 Documented Mismatches with Phase 2A Dataset Decisions (**Static-Analysis & Test Evidence**)
Comparing [`canonical_schema_v2.py`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L83-L97,L1546-L1557) against Phase `2A.6` & `2A.7.4` binding governance dispositions (`PHASE_2A7_4_ARCHITECTURE_DECISIONS.md:48-55`):

| Dataset | Binding Phase `2A` Disposition | Current `canonical_schema_v2.py` Policy | Alignment Assessment |
|---|---|---|---|
| **`gtzan`** | `INTERNAL_POC_ONLY` (no formal license, zero `artist_id`, `models/experiments/gtzan/` only, no redistribution) | Allowed in `strict`, `training`, `catalog_audit` **only** if `allow_internal_poc=True`, `artist_id=None`, `provenance_status="PARTIAL_MISSING_ARTIST_ID"`, `comm/deriv/redist=False`. `inspect_schema_compatibility()` keeps `ready_for_v2_training=False`. | **Aligned for POC guard**, but permitting `validation_mode="training"` under `allow_internal_poc=True` means Phase `2B.2+` callers must enforce experiment-tier output isolation (`models/experiments/gtzan/`, never `models/trained/`), and note theoretical tension that `derivatives_allowed=False` coexists with `is_eligible=True` for internal POC feature/model experiments (`PHASE_2A7_4_CANONICAL_SCHEMA_V2.md:57`). |
| **`fma_small`** | `CONDITIONAL_RESEARCH_CANDIDATE` (filter `2,809` ND/Art Libre/Unknown/Sampling+ tracks; verify `fma_small.zip` locally; CC track licenses only, audio not redistributable) | ND/Unknown/Art Libre/Sampling+ tracks fail closed (`EXPLICIT_ND_RESTRICTED`/`AMBIGUOUS_OR_OTHER`); valid CC tracks require `audio_status="PASS"` + non-null SHA-256 + `artist_id` + `metadata_sha256` (`metadata_only` rows excluded). | **Aligned** (except `NEW-HIGH-01` suffix gap and `NEW-MEDIUM-02` `redistribution_allowed=True` gap on `ELIGIBLE_NC_SA`). |
| **`magnatagatune`** | **`HOLD`** (unresolved license conflict `RESEARCH_ONLY_ATTRIBUTION` vs doc `CC BY-NC-SA 3.0`; `230` vs `270` artist discrepancy; missing audio) | Present in `SUPPORTED_DATASET_IDS`; **`validate_canonical_v2_record(..., validation_mode="training")` returns `valid=True, eligible_record_count=1`** and **`inspect_schema_compatibility()` returns `ready_for_v2_training=True`** when given `"CC BY-NC-SA 3.0"` / `ELIGIBLE_NC_SA` (blocked only if `"Magnatune"`/`"RESEARCH_ONLY_UNCLEAR_COPYRIGHT"` string is supplied). | **MISMATCH (`NEW-MEDIUM-02`):** Validator does NOT enforce or warn on the Phase `2A` dataset-level `HOLD` disposition if a caller tags Magna clips with `CC BY-NC-SA 3.0`. |
| **`mtg_jamendo`** | `HISTORICAL_REFERENCE_ONLY` (`0` local MP3s, preserve read-only) | Present in `SUPPORTED_DATASET_IDS`; real `audio_status="PASS"` rows validate in `training` if synthetic/mocked audio hashes are supplied, while `MISSING` historical rows pass `catalog_audit` only (`eligible_record_count=0`). | **Acceptable** for schema contract, provided Phase `2B.2+` runtime guards continue enforcing disk audio verification (`audio_status="BLOCKED"`). |

---

## 4. Limitations & Open Assumptions

- Open-ended regex tolerance for non-jurisdiction CC parenthetical notes (e.g., FMA Vimeo note) cannot safely distinguish benign informational notes from restrictive legal caveats without an exact curated mapping table.
- Schema v2's `31` fields intentionally exclude separate `audio_license_verified_externally` or `metadata_vs_audio_license_scope` columns; preserving strict fail-closed text allowlisting and explicit rights booleans inside the 31-field contract is essential until legal clearance closes.
