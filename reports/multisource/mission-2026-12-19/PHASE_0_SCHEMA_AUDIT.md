# Phase 0 — Baseline & Independent Schema Audit

**Phase Status:** `VERIFIED`  
**Audit Date:** `2026-12-13`  
**Branch / HEAD:** `phase-8-accuracy-reliability` @ `73f7ac27ff444595f909bdb3351f3645da25230a`

---

## 1. Baseline & Protected Asset Verification

| Asset / Check | Baseline Value Verified |
|---|---|
| Repository Root | `D:\CSA\MusicScope AI` |
| Staged Count / `git diff --check` | `0` staged / exit `0` |
| Protected ZIP (`dist/MusicScope_AI_Complete.zip`) | `1,500,082` bytes; SHA-256 `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d` |
| Checksum File (`dist/MusicScope_AI_SHA256.txt`) | `94` bytes; SHA-256 `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243` |
| Worktrees (`4`) | `MusicScope AI` (`73f7ac2`), baseline (`4e1c667`), PR #5 (`eca86bd`), pandas-fix (`e57970c`) |

---

## 2. Independent Verification of Phase 2B.1 Findings & Newly Discovered Defects

1. **`HIGH-01` (Boolean Validation / `numpy.bool_`):** [`_strict_bool_value()`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L612-L616) converts strictly `bool` and `np.bool_` to Python `bool` while rejecting `0`, `1`, `"true"`, `"false"`, `None`, and `nan`. Verified `PASS` across all 6 boolean fields (`120+` checks).
2. **`HIGH-02` (License Validation):** Standalone restricted/missing strings fail closed, **but independent adversarial testing uncovered `ERR-001` (`HIGH`)**: `_CC_PERMISSIVE_RE` and `_CC_NC_RE` used open suffix matching `[\s:().a-zA-Z0-9_-]*` after `<major>.<minor>`, allowing **`"CC BY 4.0 (ND)"`**, **`"CC BY 4.0 Commercial Forbidden"`**, **`"CC BY 4.0 - Unknown Terms"`**, and **`"CC BY-NC-SA 4.0 (Draft - Unverified)"`** to pass as verified CC licenses (`valid=True`, `ready_for_v2_training=True`). Also observed **`ERR-004`** (`ELIGIBLE_PERMISSIVE` allowed `derivatives_allowed=False`/`commercial_use_allowed=False`; `ELIGIBLE_NC_SA` allowed `redistribution_allowed=True`).
3. **`HIGH-03` (`RESEARCH_ONLY_UNCLEAR_COPYRIGHT`):** [`INTERNAL_POC_ELIGIBLE_DATASETS`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L170) isolates internal POC exclusively to `{"gtzan"}` when `allow_internal_poc=True` and `comm/deriv/redist=False`. Verified `90` matrix combinations across `5` datasets × `3` modes × `2` POC flags. However, **`ERR-004` (`MEDIUM`)** revealed Phase `2A` `HOLD` dataset `magnatagatune` could still validate in `training` mode if passed `"CC BY-NC-SA 3.0"` / `ELIGIBLE_NC_SA`.
4. **`MEDIUM-01` (Duplicate Columns):** Exact and case-colliding columns no longer crash (`_iter_col_series()`). However, independent audit uncovered **`ERR-002` (`HIGH`)**: single extra synthetic columns with unnormalized casing/whitespace (`"IS_SYNTHETIC"`, `" Is_Synthetic "`, `"DATA_ORIGIN"`) bypassed both validator and compatibility inspector (`ready_for_v2_training=True`) AND **`ERR-003` (`MEDIUM`)**: schema-level `ERROR`s did not zero `eligible_record_count`.
5. **`MEDIUM-02` (Training Readiness):** One-way DAG separation works cleanly on tested bad rows, but inherited `ERR-001` and `ERR-002` false-positive paths until fixed in Phase 0.
6. **`MEDIUM-03` (Normalization & Types):** Prefix normalization, mixed dataset/taxonomy errors, `[44100.0, None]` float rejection, and Pandas `Int64` pass cleanly; fixed `eligible_record_count` reset via `ERR-003`. Note operational Pandas caveat: `[44100, None]` plain dicts auto-upcast to `float64`, so Phase `2` adapters must explicitly use `"Int64"`.
7. **`LOW-01` (Artist Placeholders):** All fake tokens (`"0"`, `"-1"`, `"missing"`, `"undefined"`, `"not available"`, `"unavailable"`, `"tbd"`, `""`, `"N/A"`, `"anon"`) rejected cleanly with `0` false positives across FMA (`16,341` artists), MTG (`3,565`), and Magna (`270`).

---

## 3. Existing Pipeline & Adapter Audit (`ERR-005`, `ERR-006`)

Inspected existing adapters (`base_adapter.py`, `gtzan_adapter.py`, `fma_adapter.py`, `magnatagatune_adapter.py`, `mtg_adapter.py`), [`src/feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py), [`src/classification/benchmark.py`](file:///d:/CSA/MusicScope%20AI/src/classification/benchmark.py), [`src/preprocessing/dataset_builder.py`](file:///d:/CSA/MusicScope%20AI/src/preprocessing/dataset_builder.py), [`src/config.py`](file:///d:/CSA/MusicScope%20AI/src/config.py), [`src/services/analytics_service.py`](file:///d:/CSA/MusicScope%20AI/src/services/analytics_service.py), and [`src/reporting/generator.py`](file:///d:/CSA/MusicScope%20AI/src/reporting/generator.py):
- `GTZANAdapter` outputs `15`-column legacy schema with `artist_id=""`, fallback `duration_seconds=30.0`, and splits before SHA-256 deduplication (`ERR-005` — targeted in Phases 2–3).
- `feature_extraction/pipeline.py` keys cache by `(track_id, audio_size_bytes, CACHE_SCHEMA_VERSION)` without `(audio_sha256, extractor_fingerprint)` or atomic staging, and embeds splits/labels inside `features.parquet` (targeted in Phase 4).
- `dataset_builder.FORBIDDEN_MODEL_COLUMNS` lacks `20` new Schema v2 fields (targeted in Phase 2).
- `config.py` / `generator.py` / `analytics_service.py` hardcode MTG references (targeted in Phases 6–7).
