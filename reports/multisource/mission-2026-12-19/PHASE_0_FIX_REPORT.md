# Phase 0 — Schema Defect Remediation Report

**Target Files Modified:**
- [`src/data/canonical_schema_v2.py`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py)
- [`tests/unit/test_canonical_schema_v2.py`](file:///d:/CSA/MusicScope%20AI/tests/unit/test_canonical_schema_v2.py)

---

## Fixes Applied (`ERR-001` through `ERR-004`)

1. **`ERR-001` (`HIGH` — Closed CC Grammar + Word-Boundary ND/Caveat Checks):**
   - Replaced open trailing quantifier `[\s:().a-zA-Z0-9_-]*` in `_CC_PERMISSIVE_RE` and `_CC_NC_RE` (`L255-269`) with bounded `_CC_VERSION_PATTERN` (`1.0|2.0|2.1|2.5|3.0|4.0`), `_CC_JURISDICTION_PATTERN` (explicit ported jurisdictions + `international`/`generic`/`unported`), and exact known FMA note `(will not appear in vimeo music store)`.
   - Added `_ND_WORD_RE = re.compile(r"\bnd\b")` + `"sa-nd"` to block `"CC BY 4.0 (ND)"`, plus `_UNVERIFIED_CAVEAT_RE` blocking embedded `unknown`, `unverified`, `unspecified`, `draft`, `forbidden`, `restrict*`, `fake`, `custom`, `no redistribution`, `research only`, `commercial forbidden`.
   - Added strict canonical CC URL regexes (`_CC_URL_PERMISSIVE_RE`, `_CC_URL_NC_RE`) aligned with `creativecommons.org/licenses/...` while keeping arbitrary external URLs rejected (`https://example.com/...` -> `UNRECOGNIZED_OR_UNVERIFIED`).
2. **`ERR-002` (`HIGH` — Case/Whitespace Extra-Column Synthetic Isolation):**
   - Updated [`_check_synthetic_contamination()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1074-L1115) to match `"is_synthetic"` and `"data_origin"` via `.strip().lower()` across `extra_cols` in both `validate_dataframe()` and `validate_record()`.
   - Updated [`_iter_col_series()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1640+) & `_detect_synthetic_fixture()` (`case_insensitive=True`) so `'IS_SYNTHETIC'`, `' Is_Synthetic '`, and `'DATA_ORIGIN'` fail both validator (`valid=False, eligible=0`) and compatibility inspector (`is_synthetic=True, ready_for_v2_training=False`).
3. **`ERR-003` (`MEDIUM` — Reset `eligible_record_count` on Schema-Level Failure):**
   - Updated `validate_dataframe()` to set `eligible_count = 0` alongside `valid_record_count = 0` when `missing_cols` or any schema-level `ERROR` (`DUPLICATE_COLUMNS`, `AMBIGUOUS_DUPLICATE_COLUMNS`, `MIXED_DATASETS_IN_DATAFRAME`, `MIXED_TAXONOMY_VERSIONS_IN_DATAFRAME`) triggers.
4. **`ERR-004` (`MEDIUM` — Governance `HOLD` Gate & Permissive/NC Rights Flags):**
   - Added `HOLD_DATASETS: frozenset[str] = frozenset({"magnatagatune"})` + `allow_held_datasets: bool = False` option; rejects `is_eligible=True` on held datasets (`DATASET_ON_HOLD_CANNOT_BE_ELIGIBLE`) unless overridden, while allowing auditable excluded rows (`is_eligible=False`) in `catalog_audit`.
   - Enforced `ELIGIBLE_PERMISSIVE` requires `commercial_use_allowed` & `derivatives_allowed` not `False`, and `ELIGIBLE_NC_SA` prohibits unrestricted `redistribution_allowed=True`.
