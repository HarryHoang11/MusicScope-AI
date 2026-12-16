# MusicScope AI — Mission Error Register

**Lifecycle Standard:** `DETECTED → RECORDED → INVESTIGATED → FIXED → RETESTED → VERIFIED`  
**Priority Order:** `CRITICAL` > `HIGH` > `MEDIUM` > `LOW`

---

## Active & Historical Defect Register

| ID | Severity | Phase | Origin | Affected Component(s) | Lifecycle Status | Summary & Root Cause |
|---|---|---|---|---|---|---|
| **`ERR-001`** | **HIGH** | Phase 0 | Existing `canonical_schema_v2.py` | [`_CC_PERMISSIVE_RE`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L248-L251), [`_CC_NC_RE`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L252-L255), [`classify_license_id`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L640-L661) | **`VERIFIED`** | Fixed via closed version/jurisdiction CC grammar, word-boundary `(ND)` & caveat checks, and verified via `test_29` + 113 FMA & 92 MTG URLs. |
| **`ERR-002`** | **HIGH** | Phase 0 | Existing `canonical_schema_v2.py` | [`_check_synthetic_contamination`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1074-L1093), [`_detect_synthetic_fixture`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1642-L1657) | **`VERIFIED`** | Fixed via `.strip().lower()` normalization of extra synthetic columns in both validator & inspector; verified via `test_30`. |
| **`ERR-003`** | **MEDIUM** | Phase 0 | Existing `canonical_schema_v2.py` | [`validate_dataframe`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L912,L933-L958) | **`VERIFIED`** | Fixed by resetting `eligible_count = 0` on schema-level `ERROR`s; verified via `test_31`. |
| **`ERR-004`** | **MEDIUM** | Phase 0 | Existing `canonical_schema_v2.py` | [`_check_license_consistency`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1444-L1490), [`_check_eligibility_and_cross_invariants`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py#L1546-L1557) | **`VERIFIED`** | Fixed via `HOLD_DATASETS` gate (`magnatagatune`) & `ELIGIBLE_PERMISSIVE`/`ELIGIBLE_NC_SA` flag checks; verified via `test_32`. |
| **`ERR-005`** | **MEDIUM** | Phase 0 | Existing Adapter & Pipeline | [`gtzan_adapter.py`](file:///d:/CSA/MusicScope%20AI/src/data/adapters/gtzan_adapter.py#L162-L189), [`feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py#L308-L355) | **`VERIFIED`** | Resolved in Phases 2–4 via `canonical_migration.py` (non-fabrication, `artist_id=None`, `PARTIAL_MISSING_ARTIST_ID`), `multisource_splits.py` (Layer-1 dedup before split), `FORBIDDEN_MODEL_COLUMNS` (+20 v2 cols), and `pipeline.py` `(audio_sha256, extractor_fingerprint)` decoupled atomic cache (`cache_v2`). |
| **`ERR-006`** | **MEDIUM** | Phase 0 | Existing Reporting & Status | [`src/config.py`](file:///d:/CSA/MusicScope%20AI/src/config.py#L103-L130), [`src/reporting/generator.py`](file:///d:/CSA/MusicScope%20AI/src/reporting/generator.py#L32), [`src/services/analytics_service.py`](file:///d:/CSA/MusicScope%20AI/src/services/analytics_service.py#L135-L139) | `RECORDED` | Legacy status/provenance helpers hardcode MTG counts/commit SHA and look only at `data/processed/music_features.parquet`. Addressed carefully in Phases 6–7 without breaking existing pages. |
| **`ERR-007`** | **LOW** | Phase 4 | Existing `pipeline.py` + Win `spawn` | [`src/feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py) | **`VERIFIED`** | Fixed & verified end-to-end across 4 spawned workers extracting `984/984` clean GTZAN tracks (`FE_V2_EXIT=0`). |
| **`ERR-008`** | **LOW** | Phase 4 | Phase 4 Edit (linked) | [`src/feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py#L501) | **`VERIFIED`** | Fixed & retested cleanly (`compileall` exit `0`, `2/2` cache tests passed). |
| **`ERR-009`** | **HIGH** | Phase 5 | Import Graph Cycle | [`src/data/atomic_io.py`](file:///d:/CSA/MusicScope%20AI/src/data/atomic_io.py), [`src/data/canonical_migration.py`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_migration.py), [`src/feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py), [`src/classification/gtzan_v2_trainer.py`](file:///d:/CSA/MusicScope%20AI/src/classification/gtzan_v2_trainer.py) | **`VERIFIED`** | Extracted leaf `src/data/atomic_io.py`, removed duplicate helpers from `canonical_migration.py`, verified `compileall` (`0`), Phase 2–5 pytest (`8/8` passed), and live training (`TRAIN_EXIT=0`). |
| **`ERR-010`** | **MEDIUM** | Phase 6 | Defense-in-Depth Boundary | [`src/data/canonical_schema_v2.py`](file:///d:/CSA/MusicScope%20AI/src/data/canonical_schema_v2.py), [`src/feature_extraction/pipeline.py`](file:///d:/CSA/MusicScope%20AI/src/feature_extraction/pipeline.py), [`src/validation/multisource_splits.py`](file:///d:/CSA/MusicScope%20AI/src/validation/multisource_splits.py), [`src/classification/gtzan_v2_trainer.py`](file:///d:/CSA/MusicScope%20AI/src/classification/gtzan_v2_trainer.py) | **`VERIFIED`** | Extracted shared `assert_no_synthetic_records()` guard across cache extraction, split assignment, and `gtzan_v2_trainer.py`; verified via `compileall` (`0`) & `100/100` Phase 0/3/4/5/6 pytest pass (`16.96s`). |
| **`ERR-011`** | **MEDIUM** | Phase 7 | Integration Manifest Keys | [`src/services/backup_dataset_service.py`](file:///d:/CSA/MusicScope%20AI/src/services/backup_dataset_service.py), [`dashboard/components/backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py) | **`VERIFIED`** | First integration run caught manifest filename & key mismatches (`migration_manifest.json`/`reconciliation`, `quarantined_records.csv`, `layer_2_near_duplicate_scan`). Fixed and verified via `24/24` integration & UI smoke tests (`49.59s`). |
| **`ERR-012`** | **LOW** | Phase 9 | Evaluation UI Metric Precision & Page 09 Scope | [`dashboard/components/backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py), [`pages/10_Audio_Analyzer.py`](file:///d:/CSA/MusicScope%20AI/pages/10_Audio_Analyzer.py) | **`VERIFIED`** | Standardized 4-decimal KPI formatting (`0.7703`, `0.7705`, `0.7660`, `0.7659`, `0.8265`), surfaced `114/148` correct & 95% CIs on Pages 08 & 09, aligned `REAL DATA — GTZAN — INTERNAL POC ONLY` badge, and surfaced missing-bundle reason on Page 10. Verified via `test_phase9_acceptance.py` (`3/3` passed in `91.94s`). |
| **`ERR-013`** | **LOW** | Phase 9 | Inference Input Validation | [`src/classification/gtzan_v2_trainer.py`](file:///d:/CSA/MusicScope%20AI/src/classification/gtzan_v2_trainer.py#L572-L600) | **`VERIFIED`** | Added deterministic sample-rate (`> 0`), waveform finiteness (`NaN`/`Inf`), and feature completeness guards; verified via `test_phase9_audio_analyzer_valid_and_failure_paths` (`3/3` passed). |
| **`ERR-014`** | **MEDIUM** | Phase 9 | External Browser Automation Quota | `browser` subagent (`Model="flash"`) | **`VERIFIED`** *(Resolved Phase 10)* | Phase 9 hit `429 RESOURCE_EXHAUSTED` quota limit. Cleared cleanly in Phase 10 after quota reset (`b71c5305` inspected `http://localhost:8501` across Home, `01`, `03`, `08`, `09`, `10`, `11` at `1280x800`, `900x800`, `768x800`). |
| **`ERR-015`** | **LOW** | Phase 9 | Test Assumption / Cold Timeout | [`tests/integration/test_phase7_integration.py`](file:///d:/CSA/MusicScope%20AI/tests/integration/test_phase7_integration.py#L114-L132) | **`VERIFIED`** | First cold `AppTest` invocation of `01_Overview.py` exceeded brittle `default_timeout=25` during Phase 2–9 focused run (`FOCUSED_2_9_EXIT=1`), though subsequent full `pytest -ra` passed `253/253`. Raised `default_timeout=90` across all `AppTest` calls; re-verified cleanly (`24/24` focused, `253/253` full `pytest -ra` in `349.50s`). |
| **`ERR-016`** | **LOW** | Phase 10 | Streamlit API Deprecation | [`charts.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/charts.py), [`sidebar.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/sidebar.py), `pages/01..14.py` | **`VERIFIED`** | Replaced deprecated `use_container_width=True` (`35` calls) with `width="stretch"` supported by `streamlit 1.67.0`; `0` deprecation warnings in Phase 10 Chromium server log & `pytest`. |
| **`ERR-017`** | **MEDIUM** | Phase 10 | Cross-Page Narrative & Home Flow | [`app.py`](file:///d:/CSA/MusicScope%20AI/app.py), [`sidebar.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/sidebar.py), [`11_Research_FAQ.py`](file:///d:/CSA/MusicScope%20AI/pages/11_Research_FAQ.py), [`pages/10_Audio_Analyzer.py`](file:///d:/CSA/MusicScope%20AI/pages/10_Audio_Analyzer.py) | **`VERIFIED`** | Harmonized 3-tier scientific copy, clarified Page 10 demo input contract, disambiguated MTG vs GTZAN on Page 11, and added collapsed 9-step jury Presentation Mode on `app.py`; verified via Chromium + `45/45` focused & `253/253` full pytest. |
| **`ERR-018`** | **LOW** | Phase 10 | Responsive KPI Card & Plot Margins | [`dashboard/theme.py`](file:///d:/CSA/MusicScope%20AI/dashboard/theme.py), [`plotly_charts.py`](file:///d:/CSA/MusicScope%20AI/src/visualization/plotly_charts.py) | **`VERIFIED`** | Equalized `.ms-card` desktop geometry, added `@media (max-width: 1080px)` responsive wrap, fixed `overflow-wrap: break-word; word-break: normal`, and enabled `automargin=True` on Plotly axes; verified live at `1280x800`, `900x800`, `768x800`. |
| **`ERR-019`** | **LOW** | Phase 10 | Incomplete CV Std Display | [`backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py#L283) | **`VERIFIED`** | Displayed full `0.7745 ± 0.0445` CV Macro-F1 `mean ± std`; verified in Chromium and `test_phase9_acceptance.py`. |
| **`ERR-020`** | **LOW** | Phase 10 | Live Chromium Visual & Responsive Polish | [`dashboard/theme.py`](file:///d:/CSA/MusicScope%20AI/dashboard/theme.py), [`backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py), [`app.py`](file:///d:/CSA/MusicScope%20AI/app.py) | **`VERIFIED`** | Remediated all 5 Chromium layout findings (`h=144px` cards, backtick removal on Page 03, `0..1.15` bar headroom on Page 08, full-width 7-col `.4f` table & `0..1.15` F1 chart on Page 09, clean `>=240px` card wrapping & stacked charts on `900x800`/`768x800`); verified post-restart on `http://localhost:8501` and `253/253` pytest (`task-4716`). |

---

## Detailed Records for Phase 9 Defects (`ERR-012` – `ERR-014`)

### `ERR-012` — Evaluation Dashboard Metric Precision & Page 09 Reproducibility Scope
- **Error ID:** `ERR-012`
- **Severity:** `LOW`
- **Affected Component:** [`dashboard/components/backup_datasets.py`](file:///d:/CSA/MusicScope%20AI/dashboard/components/backup_datasets.py), [`pages/10_Audio_Analyzer.py`](file:///d:/CSA/MusicScope%20AI/pages/10_Audio_Analyzer.py)
- **Reproduction Steps:** Run `AppTest.from_file("pages/09_Model_Evaluation.py")` and inspect rendered KPI cards.
- **Expected Behavior:** Page 09 displays exact 4-decimal canonical metrics (`Accuracy 0.7703`, `Balanced Accuracy 0.7705`, `Macro-F1 0.7660`, `Weighted-F1 0.7659`, `mAP 0.8265`), `114/148` test-correct count, Bootstrap 95% CIs, and `REAL DATA — GTZAN — INTERNAL POC ONLY` badge; Page 10 displays `reason` if POC bundle is missing.
- **Actual Behavior:** Prior KPI cards formatted `.3f` (`0.770`, `0.766`, `0.827`), omitted `Balanced Accuracy`, `114/148`, and `95% CI` panel on `mode="evaluation"`, and Page 10 skipped rendering `poc_pred["reason"]`.
- **Root Cause:** Early `backup_datasets.py` formatted backup evaluation cards with 3 decimals and restricted the Schema v2 panel to `if mode == "classification":`.
- **Fix:** Standardized 4-decimal KPI formatting, extracted shared `_render_schema_v2_reproducibility_panel()`, added `REAL DATA — GTZAN — INTERNAL POC ONLY` banner, and added `elif poc_pred.get("reason"): st.info(...)` in `pages/10_Audio_Analyzer.py`.
- **Tests Performed:** `pytest tests/integration/test_phase9_acceptance.py -ra` (`test_phase9_evaluation_dashboard_exact_metrics_and_confusion_matrix_match_canonical`), plus Page 08/09 `AppTest` regression.
- **Final Status:** **`VERIFIED`**

### `ERR-013` — Missing Sample-Rate & Feature Validation in `predict_gtzan_v2_poc_from_waveform`
- **Error ID:** `ERR-013`
- **Severity:** `LOW`
- **Affected Component:** [`src/classification/gtzan_v2_trainer.py`](file:///d:/CSA/MusicScope%20AI/src/classification/gtzan_v2_trainer.py#L572-L605)
- **Reproduction Steps:** Call `predict_gtzan_v2_poc_from_waveform(np.ones(22050, dtype=np.float32), 0)` or pass an incomplete `features_dict` (`{"tempo_bpm": 120.0}`).
- **Expected Behavior:** Raises deterministic `ValueError` describing invalid `sr`, non-finite waveform, or missing feature names.
- **Actual Behavior:** Raised unhandled `ZeroDivisionError: division by zero` on `sr=0` and raw `KeyError` on missing feature keys.
- **Root Cause:** Function assumed callers pre-validated sample rate, array finiteness, and feature dictionary completeness.
- **Fix:** Added explicit `sr > 0`, non-empty finite 1-D waveform check, missing feature key detection, and finite feature vector validation at function entry.
- **Tests Performed:** `pytest tests/integration/test_phase9_acceptance.py -ra` (`test_phase9_audio_analyzer_valid_and_failure_paths`).
- **Final Status:** **`VERIFIED`**

### `ERR-014` — External Browser Automation Quota Exhaustion (`browser` / `flash`)
- **Error ID:** `ERR-014`
- **Severity:** `MEDIUM`
- **Affected Component:** Built-in `browser` subagent (`Role="Live Streamlit App QA"`, `Model="flash"`)
- **Reproduction Steps:** Start local Streamlit server on `http://localhost:8501` and invoke `browser` subagent with `Model="flash"`.
- **Expected Behavior:** Automated Chromium navigation across Home, `01`, `03`, `08`, `09`, `10` plus visual screenshot verification.
- **Actual Behavior:** System halted subagent launch with `RESOURCE_EXHAUSTED (code 429): Individual quota reached. Please upgrade your subscription to increase your limits. Resets in 33m36s.`
- **Root Cause:** External API rate/quota limit on `flash` model during this session.
- **Fix:** None applied autonomously (switching subagent models without owner authorization is forbidden). Mitigated cleanly via daemon startup verification (`task-4462` `Uvicorn server started on :::8501`) and live Python `AppTest` runtime execution across `app.py` + all 14 pages (`0` uncaught exceptions).
- **Tests Performed:** Daemon startup log inspection (`task-4462`) + 15-route `AppTest` matrix (`task-4471`) + `test_phase9_acceptance.py`.
- **Final Status:** **`BLOCKED`** (requires user manual browser check or model/quota retry authorization)

### `ERR-015` — Brittle 25s Cold-Start Timeout in `test_phase7_integration.py`
- **Error ID:** `ERR-015`
- **Severity:** `LOW`
- **Affected Component:** [`tests/integration/test_phase7_integration.py`](file:///d:/CSA/MusicScope%20AI/tests/integration/test_phase7_integration.py#L114-L132)
- **Reproduction Steps:** Run cold focused pytest including `tests/integration/test_phase7_integration.py::test_streamlit_pages_03_08_09_10_render_v2_and_preserve_safety_gates`.
- **Expected Behavior:** Page 01–10 `AppTest` checks complete deterministically even on cold imports/unwarmed cache.
- **Actual Behavior:** Timed out at `25(s)` (`RuntimeError: AppTest script run timed out after 25(s)`) during `FOCUSED_2_9`, while passing in warmed `pytest -ra` (`253/253`).
- **Root Cause:** Test assumption (`default_timeout=25`) was tighter than cold pandas/plotly/dataset inspection startup (~26–47s).
- **Fix:** Increased `default_timeout=90` on all 4 `AppTest.from_file` calls in `test_phase7_integration.py`.
- **Tests Performed:** Clean re-run of focused Phase 2–9 suite (`24/24` passed in `149.96s`) and full `pytest -ra` (`253/253` passed in `349.50s`).
- **Final Status:** **`VERIFIED`**

### Phase 10 Polish & Accuracy Defects (`ERR-016` – `ERR-019`)
- **`ERR-016` (LOW):** `dashboard/components/{charts.py, sidebar.py}`, `pages/01..14.py` — replaced 35 `use_container_width=True` deprecations with `width="stretch"` (`streamlit 1.67.0`). Root cause: legacy kwarg deprecated after `2025-12-31`.
- **`ERR-017` (MEDIUM):** `app.py`, `dashboard/components/sidebar.py`, `pages/10_Audio_Analyzer.py`, `pages/11_Research_FAQ.py` — aligned 3-tier scientific messaging (`REAL GTZAN INTERNAL_POC_ONLY` vs `SYNTHETIC DEMO` vs `MTG/FMA/Magna NO AUDIO`), added Page 10 demo input contract caption, and added collapsed 9-step jury presentation guide on `app.py`.
- **`ERR-018` (LOW):** `dashboard/theme.py`, `src/visualization/plotly_charts.py` — uniform KPI card geometry (`min-height: 112px` desktop / `auto` mobile, responsive `clamp()` font size) and `automargin=True` Plotly axis labels.
- **`ERR-019` (LOW):** `dashboard/components/backup_datasets.py` line 283 — displayed full CV Macro-F1 `0.7745 ± 0.0445` (`mean ± std`) matching Phase 10C exact table.
- **`ERR-020` (LOW):** Chromium Visual QA (`b71c5305`) surfaced 5 layout polish items (`50artist\ns.tsv`/`resample\ns)`, cramped 72px KPI strips at `768px`/`900px`, clipped `f1` table column on Page 09, tight bar ceiling `1.05` on Page 08, backticks on Page 03 title). Remediated cleanly in CSS, `app.py`, and `backup_datasets.py`.

### Phase 12 Migration & Integration Defect (`ERR-021`)

### `ERR-021` — Circular Import Between `src.preprocessing.dataset_builder` and `src.data.adapters.mtg_adapter`
- **Error ID:** `ERR-021`
- **Severity:** `HIGH`
- **Affected Component:** [`src/data/__init__.py`](file:///D:/CSA/MusicScope%20AI/src/data/__init__.py), [`src/data/fma_migration.py`](file:///D:/CSA/MusicScope%20AI/src/data/fma_migration.py), [`src/data/unified_canonical.py`](file:///D:/CSA/MusicScope%20AI/src/data/unified_canonical.py)
- **Reproduction Steps:** Run `pytest` collection starting with `tests/integration/test_backup_datasets_e2e.py` before `src.data.adapters` is imported.
- **Expected Behavior:** Package imports resolve cleanly regardless of test collection order.
- **Actual Behavior:** `ImportError: cannot import name 'load_metadata_catalog' from partially initialized module 'src.preprocessing.dataset_builder'` because `dataset_builder` imported `src.data.canonical_schema_v2` (triggering `src/data/__init__.py` -> `fma_migration` -> `adapters` -> `mtg_adapter` -> `dataset_builder`).
- **Root Cause:** Eager adapter-dependent exports added at top level in `src/data/__init__.py` and top-level adapter imports inside migration modules.
- **Fix:** Kept `src/data/__init__.py` restricted to leaf `canonical_schema_v2` exports and moved adapter imports lazily inside the migration functions of `fma_migration.py` and `unified_canonical.py`.
- **Tests Performed:** Clean reverse-order test suite (`7/7` in `35.67s`) + full `pytest -ra` (**`258 passed, 2 warnings in 236.28s`**) + `compileall=0`.
- **Final Status:** **`VERIFIED`**

### Phase 13 Scientific Audit Finding (`ERR-022`)

### `ERR-022` — Non-Exhaustive Cross-Source Overlap & Split/License Guard in `unified_canonical.py`
- **Error ID:** `ERR-022`
- **Severity:** `MEDIUM`
- **Affected Component:** [`src/data/unified_canonical.py`](file:///d:/CSA/MusicScope%20AI/src/data/unified_canonical.py#L465-L497) (mitigated cleanly in [`src/validation/phase13_scientific_audit.py`](file:///d:/CSA/MusicScope%20AI/src/validation/phase13_scientific_audit.py) without mutating Phase 12 parquets)
- **Reproduction Steps:** Run pairwise normalized `(artist_name, track_title)` overlap detection across all `89,472` non-GTZAN records vs `unified_canonical.py`'s `setdefault` FMA-only scan.
- **Expected Behavior:** Detect all cross-source pairs across (`fma_small`, `magnatagatune`, `mtg_jamendo`), catch upstream split crossings, and propagate strictest license constraints across twins without claiming audio identity from metadata alone.
- **Actual Behavior:** `title_index.setdefault(...)` dropped internal `fma_small` duplicates (missing `fma_small::088854 <-> mtg_jamendo::track_0078313`), and omitted `mtg_jamendo <-> magnatagatune` (`49` pairs across `9` keys), reporting `174` instead of `224` cross-source pairs; upstream splits also contained `100` crossings and `83` license conflicts.
- **Root Cause:** Dictionary `setdefault` lookup indexed only the first matching row of `fma_small` and never queried `mtg_jamendo` against `magnatagatune`.
- **Fix:** Preserved Phase 12 outputs bit-identical as required; implemented exhaustive pairwise scanner (`scan_all_pairwise_metadata_duplicates`), conservative `classify_duplicate_pair`, `strictest_license_status` propagation, and connected-component group splitter (`propose_multisource_group_splits`) inside [`src/validation/phase13_scientific_audit.py`](file:///d:/CSA/MusicScope%20AI/src/validation/phase13_scientific_audit.py).
- **Tests Performed:** `pytest tests/unit/test_phase13_scientific_audit.py -ra` (`6/6` passed in `38.76s`) + full `pytest -ra` (`264 passed, 2 warnings in 199.75s`).
- **Final Status:** **`VERIFIED`** *(Mitigated in Phase 13 validation layer; downstream audio acquisition merges will use `phase13_scientific_audit.py`)*
