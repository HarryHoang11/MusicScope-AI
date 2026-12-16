# GLOBAL UI ERROR, WARNING & RAW DEBUG OUTPUT AUDIT — MUSICSCOPE AI

**Audit Scope:** `app.py`, `pages/01_Overview.py` → `pages/15_Linear_Regression.py` (all 16 Streamlit routes), `dashboard/components/*.py`, `src/i18n/*`, and runtime UI data/error formatters  
**Audit Date:** 2026-12-14  
**Baseline Commit:** `2b88c0b4627fa53842e83d95f520a9697d814cc2` (`phase-8-accuracy-reliability`)  
**Policy:** Strict read-only code & AST inventory; zero fabrication; full Dark-Navy Modern Scientific Analytics and VI/EN localization alignment.

---

## 1. Taxonomy & Classification Key

| Category | Meaning | Required Remediation |
|---|---|---|
| `RAW_JSON_OUTPUT` | Raw Python `dict`/`list` rendered via `st.json(...)` directly in user-facing UI | Replace with structured provenance summary card / key-value table (`render_provenance_summary` or formatted KPI/DataFrame) + optional JSON download button for technical export |
| `RAW_DEBUG_OUTPUT` | Raw Python exception strings (`{exc}`, `{err}`), Windows internal paths, or internal boolean/code tokens (`artist_disjoint_verified=False`, `DEPENDENCY_UNAVAILABLE`, `metadata_catalog.parquet`) | Sanitize user message via `render_user_error(...)` with short Error ID and server-side logging; strip raw paths, internal filenames, and traceback leaks |
| `USER_FACING_ERROR` | Alarming `st.error(...)` used where a structured status notice, localized error card, or validation banner belongs | Use standardized `render_user_error(...)` or localized status panel (`render_status_panel(...)`), keeping critical gate warnings truthful without panic styling |
| `RESEARCH_STATUS` | Normal expected scientific availability status (`METADATA_ONLY`, `AUDIO_MISSING`, `INTERNAL_POC_ONLY`, `NOT_TRAINED`, `BLOCKED_BY_LICENSE`) rendered with inconsistent prefixes (`SUCCESS ·`, `BLOCKED ·`, `REAL AUDIO FEATURES NOT AVAILABLE`) | Map uniformly through centralized status dictionary (standardized VI/EN label, severity, badge, explanation, scientific boundary) |
| `DUPLICATE_NOTICE` | Redundant/repeated warning banners rendered twice on the same screen | Consolidate into a single non-redundant banner per boundary |
| `LOCALIZATION_ISSUE` | Unlocalized English status prefixes/subtitles or technical enums leaking into Vietnamese pages | Standardize through centralized VI/EN presentation helpers |
| `SCIENTIFIC_INTEGRITY_ISSUE` | Messaging ambiguity between verified real metadata, `INTERNAL_POC_ONLY` GTZAN audio, FMA precomputed features (no raw MP3), and isolated `SYNTHETIC_ONLY` fixtures | Enforce explicit 3-tier provenance badges and zero ambiguity in metrics, exports, and pages |
| `EXPECTED_EMPTY_STATE` | Empty filter/search/chart states | Render clean localized empty-state cards (`render_empty_state(...)`) |

---

## 2. Executive Metrics Summary

| Pattern Audited | Count Found | Primary Affected Files |
|---|---|---|
| `st.json(...)` raw dictionary dumps | **9** | `pages/01` (`L89`), `pages/02` (`L160`), `pages/03` (`L49`), `pages/04` (`L95, L106`), `pages/12` (`L176`), `pages/14` (`L166`), `pages/15` (`L251, L358`) |
| Raw `{exc}` / `{err}` exposed directly in alert text | **3** | `pages/04_Statistical_Analysis.py:179`, `pages/10_Audio_Analyzer.py:69`, `pages/15_Linear_Regression.py:179` |
| `st.exception(...)` / `st.code(...)` / `st.write(dict)` / UI `print()` | **0** | Clean across `app.py`, `pages/*.py`, `dashboard/**/*.py` |
| Raw internal enum strings & mixed-English prefixes in regular prose/badges | **19+** | `app.py:75-77`, `dashboard/components/status.py:15-33`, `dashboard/components/backup_datasets.py:233-236,394,431`, `pages/11:284,345`, `pages/12:61,83,187,341`, `pages/13:32,54,127`, `pages/14:93` |
| Raw internal paths / parquet filenames shown in regular UI | **6** | `pages/01:29,36`, `pages/13:56`, `pages/11:306,321`, `pages/09:32` (`models/trained/` kept only inside explicit governance/policy gate context) |
| Duplicate warning/banner emissions on same route | **2** | `pages/08_Genre_Classification.py:29` (emits additional `st.warning` right after `require_feature_dataset_or_preview` already calls `render_synthetic_warning_banner()`), `pages/13_Music_Similarity.py:31` + `L55` (stacked warnings before radio clarification) |
| Direct legacy `load_metadata_catalog()` UI imports (remediated in Priority 2) | **3 pages** | `pages/02_Dataset_Explorer.py`, `pages/12_Listener_Trends.py`, `pages/13_Music_Similarity.py` (already migrated to `load_unified_mtg_catalog_view`) |

---

## 3. Complete Route-by-Route & Component Inventory

### A. Shared Components (`dashboard/components/`)

1. **`dashboard/components/status.py:15-33`** — `LOCALIZATION_ISSUE` / `RESEARCH_STATUS`
   - Renders raw `"SUCCESS · ..."`, `"BLOCKED · ..."`, and `"BLOCKED · AUDIO_BLOCKED_BANNER (Đang bị chặn)"` inline inside the global HTML top ribbon (`render_global_status_banner()`).
   - **Remediation:** Replace `SUCCESS ·` / `BLOCKED ·` prefixes with standardized Vietnamese pill statuses (`Sẵn sàng`, `Chưa khả dụng / Chưa có âm thanh`, `Không dùng Spotify`), keeping semantic CSS badges cleanly localized.

2. **`dashboard/components/page_helpers.py:30`** — `RESEARCH_STATUS` / `USER_FACING_ERROR`
   - Uses `st.error(...)` whenever `get_feature_dataset_for_page(use_synthetic_preview=False)` returns blocked because MTG-Jamendo raw audio is missing on disk.
   - **Remediation:** Render a structured status panel (`render_status_panel(status_code="AUDIO_MISSING", ...)`) instead of a fatal-looking error alarm, while preserving synthetic opt-in separation and zero silent fallback.

3. **`dashboard/components/backup_datasets.py:233-236, 394, 431, 458-466, 475`** — `RAW_DEBUG_OUTPUT` / `LOCALIZATION_ISSUE`
   - `L233-236`: Unified Canonical comparison table injects raw codes `"METADATA_VERIFIED_AUDIO_BLOCKED"` and `"INTERNAL_POC_ONLY"` verbatim into the `"Trạng thái"` column without human-readable labels, and omits the complete 5-source reconciliation (`MagnaTagATune`, `FMA Small`, isolated `Synthetic`).
   - `L394`: Displays raw Python boolean `(\`artist_disjoint_verified=False\`)` directly in Markdown text.
   - `L431`: Displays raw token `"Không khả dụng (DEPENDENCY_UNAVAILABLE)"` directly in optional backend status table.
   - **Remediation:** Map status column through standardized UI status helper + show unified 5-dataset reconciliation metrics cleanly; replace raw `artist_disjoint_verified=False` and `DEPENDENCY_UNAVAILABLE` with clear localized governance phrases (`Chưa xác minh tách biệt nghệ sĩ từ nguồn gốc` / `Chưa cài đặt trong môi trường này`).
   - **Contract Preserved:** Keep `"REAL DATA — GTZAN — INTERNAL_POC_ONLY"`, `"984"`, and `"INTERNAL_POC_ONLY"` in the explicit GTZAN POC policy header/caption (`L181, L214, L461`) plus `"không fallback"` notice required by `test_phase9_acceptance.py` and `test_cloud_hardening_phase_b_e.py`.

---

### B. Entrypoint & Individual Pages (`app.py`, `pages/01` → `pages/15`)

4. **`app.py:73-77, 91`** — `RESEARCH_STATUS` / `LOCALIZATION_ISSUE`
   - `L75`: `- **DATA SOURCES NOT AVAILABLE (Production):** ... \`BLOCKED\` ... \`HOLD\`` — unlocalized English heading inside Vietnamese home banner.
   - `L77`: `- **SYNTHETIC DATA (\`DEMONSTRATION ONLY\`):** ...` — mixed raw uppercase enum banner inside a single `st.warning` call covering all 3 tiers.
   - `L91`: Exposes `artist_disjoint_verified=False` raw expression in step 8 of defense script.
   - **Remediation:** Render clean structured 3-tier status summary using localized labels (`Chưa khả dụng cho Production`, `Mô hình thử nghiệm nội bộ`, `Chỉ có dữ liệu mô phỏng`) while preserving technical identifiers (`INTERNAL_POC_ONLY`, `BLOCKED`, `HybridSoftVoting_257d`) cleanly in the structured provenance/audit bullets verified by `test_phase9_acceptance.py:106`.

5. **`pages/01_Overview.py:29, 36, 89`** — `RAW_JSON_OUTPUT` / `RAW_DEBUG_OUTPUT`
   - `L89`: Calls `st.json(split_audit)` dumping raw Python/JSON dictionary (`split_audit.json`) directly in `"Kiểm toán Tập chia & Tính toàn vẹn"`.
   - `L29, L36`: Shows raw internal TSV/tar filenames (`raw_30s_cleantags_50artists.tsv`, `raw_30s_audio-10.tar`) in KPI subtitles for general users.
   - **Remediation:** Replace `st.json(split_audit)` with `render_provenance_summary("Kiểm toán phân tách dữ liệu & Tính toàn vẹn", split_audit, download_filename="split_audit.json", key="ov_split_dl")` (structured key-value summary table + metrics + download button, zero `st.json()`), and humanize KPI subtitles (`Danh mục MTG-Jamendo đã xác minh`, `Kho âm thanh gốc chưa tải cục bộ`).

6. **`pages/02_Dataset_Explorer.py:67, 155, 160`** — `RAW_JSON_OUTPUT` / `EXPECTED_EMPTY_STATE`
   - `L160`: Calls `st.json(prov)` directly after exporting CSV.
   - `L67`: Plain `st.info(...)` empty filter state.
   - **Remediation:** Replace `st.json(prov)` with `render_provenance_summary(...)` + optional JSON download; use `render_empty_state(...)` cleanly when filter matches 0 rows.

7. **`pages/03_Audio_Features.py:49`** — `RAW_JSON_OUTPUT`
   - `L49`: Calls `st.json(prov)` directly after feature catalog CSV export.
   - **Remediation:** Replace `st.json(prov)` with `render_provenance_summary(...)`.

8. **`pages/04_Statistical_Analysis.py:89, 95, 106, 152, 161, 179, 189`** — `RAW_JSON_OUTPUT` / `RAW_DEBUG_OUTPUT` / `EXPECTED_EMPTY_STATE`
   - `L95`: Calls `st.json({"nhóm": ..., "p_value": ..., "cảnh_báo": ...})` directly inside ANOVA/Kruskal summary.
   - `L106`: Calls `st.json(kw)` dumping full Kruskal-Wallis raw dict.
   - `L179`: `st.warning(f"Không thể chạy kiểm định `{ht_choice}` trên tổ hợp dữ liệu hiện tại: {err}")` exposes raw `{err}` string directly to UI.
   - `L89, L152, L161, L189`: Plain empty/validation states.
   - **Remediation:** Replace both `st.json(...)` calls (`L95, L106`) with `render_scientific_metrics(...)` / structured two-column KPI & summary tables; sanitize `{err}` in `L179` through `render_user_error(...)` / sanitized guidance without leaking raw exception trace strings; standardize empty selection states with `render_empty_state(...)`.

9. **`pages/05_Correlation_Analysis.py:114`** — `EXPECTED_EMPTY_STATE`
   - Plain `st.warning` when `< 2` numeric features selected.
   - **Remediation:** Replace with `render_empty_state(...)`.

10. **`pages/06_KMeans_Clustering.py:58`** — `EXPECTED_EMPTY_STATE`
    - Plain `st.warning` when `< 2` features selected.
    - **Remediation:** Replace with `render_empty_state(...)`.

11. **`pages/07_PCA_Analysis.py:52`** — `EXPECTED_EMPTY_STATE`
    - Plain `st.warning` when `< 3` features selected.
    - **Remediation:** Replace with `render_empty_state(...)`.

12. **`pages/08_Genre_Classification.py:29-33`** — `DUPLICATE_NOTICE` / `SCIENTIFIC_INTEGRITY_ISSUE`
    - When `is_synth` is True, `require_feature_dataset_or_preview()` has ALREADY called `render_synthetic_warning_banner()`, yet Page 08 immediately emits a second duplicate `st.warning(...)` (`L29-33`). (Note `test_streamlit_smoke.py:69` currently checks `at8.warning` contains `"SYNTHETIC"`! Check before altering — consolidating the extra warning into one single clean concise `st.warning` OR verifying `test_streamlit_smoke.py:69`!).
    - **Remediation:** Keep non-duplicated clear policy boundary while removing repetitive redundancy; ensure single clear warning when `is_synth` is active.

13. **`pages/09_Model_Evaluation.py:29-36, 57`** — `RESEARCH_STATUS` / `LOCALIZATION_ISSUE`
    - Uses `st.error` on top of page for `"MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN"` (`L29-35`, asserted directly in `test_streamlit_smoke.py:46-47`, `test_phase7_integration.py:137`, `test_phase9_acceptance.py:54`), mixes raw `AUDIO_BLOCKED_BANNER` backticks and internal archive filenames (`raw_30s_audio-10.tar`).
    - **Remediation:** Clean the internal wording & raw tokens inside the blocked gate panel (`L29-35`) into natural localized Vietnamese + structured provenance boundary while preserving the verified safety assertion tokens (`MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN`, `CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ`, `THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN`) and separating clearly from the GTZAN `INTERNAL_POC_ONLY` section below.

14. **`pages/10_Audio_Analyzer.py:56, 69, 78, 121-125`** — `RAW_DEBUG_OUTPUT` / `LOCALIZATION_ISSUE`
    - `L69`: `st.error(f"Giải mã hoặc kiểm định tệp âm thanh thất bại: {exc}", icon="❌")` exposes raw exception `{exc}` verbatim to the UI! Note `test_phase9_acceptance.py:172` specifically verifies dependency unavailability error surface (`"thất bại"` + `"Missing feature extractor dependency"`).
    - `L78, L121-125`: Verbose warnings mixing raw dict fields (`classification_notice`, `poc_pred.get(...)`).
    - **Remediation:** Route `exc` through `render_user_error(...)` using `sanitize_exception_message(exc)` (maps raw file/decode errors to clean localized guidance + Error ID, strips Windows/Unix file paths & stack text, while explicitly preserving clean diagnostic hint `"Missing feature extractor dependency"` ONLY when an actual dependency RuntimeError occurs, with full traceback logged server-side!).

15. **`pages/11_Research_FAQ.py:94, 126, 156, 283-292, 345`** — `RESEARCH_STATUS` / `LOCALIZATION_ISSUE` / `RAW_DEBUG_OUTPUT`
    - `L283-286`: Uses harsh `st.error` (`**AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS**`) for expected MTG audio access status, mixes `SUCCESS ✓` / `WARNING ◐` / `BLOCKED ✕` at `L345`.
    - `L126, L156`: Plain `st.warning` on empty FAQ search results (`EXPECTED_EMPTY_STATE`).
    - **Remediation:** Replace `L283` `st.error` with structured `render_status_panel(...)` card keeping required audit text (`test_research_faq.py:147`), replace `L126, L156` with `render_empty_state(...)`, and localize `L345` pipeline stage prefixes (`Hoàn thành`, `Hoàn thành một phần`, `Đang chờ dữ liệu`).

16. **`pages/12_Listener_Trends.py:61, 83, 165, 176, 180-189, 276, 340`** — `RAW_JSON_OUTPUT` / `RAW_DEBUG_OUTPUT` / `RESEARCH_STATUS` / `LOCALIZATION_ISSUE`
    - `L61`: KPI card subtitle renders raw string `st_listener.listener_data_status` (`INSUFFICIENT REAL LISTENER DATA — ...`).
    - `L83`: Alarming `st.error` renders raw `INSUFFICIENT_REAL_STATUS`.
    - `L165`: Concatenates raw validation errors inline.
    - `L176`: Calls `st.json(receipt)` dumping the raw record dictionary on screen.
    - `L187, L340`: Exposes raw constant `INSUFFICIENT_REAL_STATUS` inside `st.info` and `st.warning`.
    - **Remediation:** Replace `st.json(receipt)` with structured `render_provenance_summary(...)` receipt card; map KPI subtitle & status notices via standardized Vietnamese status (`Chưa đủ dữ liệu người nghe thực tế`) while keeping `INSUFFICIENT REAL LISTENER DATA` in the explicit empty-data policy gate required by `test_phase9_acceptance.py:94` (or localized companion header) cleanly without raw duplicate alerts.

17. **`pages/13_Music_Similarity.py:31-37, 54-60, 120, 127`** — `RAW_DEBUG_OUTPUT` / `RESEARCH_STATUS` / `DUPLICATE_NOTICE` / `LOCALIZATION_ISSUE`
    - `L31-32`: Exposes raw English enum `REAL AUDIO FEATURES NOT AVAILABLE`.
    - `L54-56`: Exposes internal filename ``metadata_catalog.parquet`` (`UNIFIED_CANONICAL_V2` now powers it!) and unlocalized `REAL AUDIO FEATURES NOT AVAILABLE`.
    - `L120`: Exposes raw query failure reason via raw `st.error`.
    - `L127`: KPI subtitle displays `"REAL AUDIO FEATURES NOT AVAILABLE"` literally!
    - **Remediation:** Replace `L31` + `L55` stacked banners with unified localized status panel + metadata-similarity scope note mentioning Unified Canonical Schema v2 MTG-Jamendo (`55.609` tracks, zero audio similarity claim), replace `L127` subtitle with localized `"Phân tích trên siêu dữ liệu (chưa có âm thanh)"` / `"Mô phỏng 65 đặc trưng"`, and route `L120` query errors through clean `render_user_error(...)`.

18. **`pages/14_Research_Reports.py:93, 162, 166`** — `RAW_JSON_OUTPUT` / `RAW_DEBUG_OUTPUT`
    - `L93`: Displays raw internal enum string ``prov['data_status']`` directly inside `st.warning`.
    - `L166`: Calls `st.json(prov)` dumping full 20+ field internal JSON provenance dict in `"Hồ sơ Provenance & SHA-256"`.
    - **Remediation:** Map `prov['data_status']` to human-readable status label in `L93` + replace `st.json(prov)` in `L166` with `render_provenance_summary(...)` (clean bilingual metadata table, SHA-256 fingerprint table, software version badges + JSON download button, zero raw `st.json()`).

19. **`pages/15_Linear_Regression.py:75, 179, 251, 272, 358`** — `RAW_JSON_OUTPUT` / `RAW_DEBUG_OUTPUT` / `LOCALIZATION_ISSUE`
    - `L179`: `st.warning(f"**{t['error_prefix']}:** {exc}", icon="⚠️")` exposes raw `{exc}` exception text directly.
    - `L251`: Calls `st.json(dq)` dumping raw data-cleaning dictionary inside `"Báo cáo làm sạch dữ liệu"`.
    - `L272`: Chart caption includes raw enum string `({prov['data_status']})`.
    - `L358`: Calls `st.json({...})` dumping 13-key regression provenance JSON directly on page bottom.
    - **Remediation:** Sanitize `exc` via `render_user_error(..., lang=lang)` (`L179`); replace `st.json(dq)` (`L251`) with `render_scientific_metrics(...)` structured DataFrame/metric strip; replace `st.json({...})` (`L358`) with `render_provenance_summary(..., lang=lang)` + optional JSON download button; localize `L272` status label cleanly in both VI & EN.

---

## 4. Cleanup Verification Targets (Phase 8 Acceptance Criteria)

1. `st.json(` occurrences across `app.py` + `pages/01..15` + `dashboard/`: **9 → 0**.
2. `st.exception(` / `st.code(` / UI `print(` / raw `{exc}` UI leaks: **3 → 0**.
3. Standardized 11-status mapping implemented centrally for both `vi` and `en`.
4. All 16 routes verified cleanly via `streamlit.testing.v1.AppTest` (`0` exceptions, zero Windows path leaks, zero secrets leaks, real vs synthetic separation 100% preserved).
