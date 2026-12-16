# MusicScope AI — UI/UX, Responsiveness & Accessibility Audit Report

**Audit Date:** 2026-12-14  
**Live Browser Evidence:** `https://musicscope-ai.streamlit.app/Overview` across all 16 live routes (`visited_origins` host-verified; latest mobile screenshot inspected at `browser_evidence/.../final_step_51.png`)  
**Theme System:** `dashboard/theme.py` + `.streamlit/config.toml` (`#0B1120`, `#111827`, `#22D3EE`, `#E2E8F0`)

---

## 1. Visual Design & Dark-Navy Cohesion (Desktop)

- Desktop Dark-Navy Scientific Analytics palette renders cleanly (`#0B1120` deep slate background, `#0F172A` surface cards, `#22D3EE` cyan focal accents, subtle borders, zero harsh white blocks).
- Standardized `render_page_header()` renders hero header + 4-pill governance status ribbon (`DATASET`, `AUDIO`, `ML`, `SPOTIFY`) on all pages.
- Zero raw `st.json()` or Python traceback leaks (`jsonCount: 0`, `stException: 0` across all 16 live routes).

---

## 2. Critical & Medium UI/UX Defects Found

### A. Severe Mobile (`375x812`) Horizontal Overflow (`ISS-002` — High / Critical UX)
- **Live Browser Measurement:** `iframe` rendered at `~862.4px` wide inside a `375px` viewport (`+487.4px` horizontal overflow). Even with the `300px` sidebar collapsed (`final_step_51.png`), Plotly containers (`819.2px`), side-by-side multi-column blocks (`st.columns([3, 2])`, `st.columns(4)`, `st.columns(5)`), and wide tables push outside mobile viewport bounds.
- **Root Cause (`dashboard/theme.py:209-221`):**
  ```css
  @media (max-width: 1080px) {
      [data-testid="stHorizontalBlock"] > div {
          min-width: 240px !important;
      }
  }
  ```
  There is **no `@media (max-width: 768px)` rule** setting `flex: 1 1 100% !important; min-width: 0 !important; width: 100% !important;`, no `max-width: 100%` constraint on `.stPlotlyChart` / `[data-testid="stDataFrame"]` / hero titles, and no mobile-safe horizontal wrapping rule for pill ribbons.

### B. Sidebar Navigation Prefix & Truncation Inconsistency (`ISS-010` — Medium)
- **Source (`src/i18n/vi.py:8-25`):**
  - Routes `01–10`: `"01 · Tổng quan"` .. `"10 · Phân tích tệp âm thanh"` (consistent `NN ·` prefix, concise).
  - Routes `11–14`: Omit prefix (`"Research & FAQ — Câu hỏi và phương pháp nghiên cứu"`, `"Listener Trends — Phân tích xu hướng và hành vi người nghe"`, etc.) and are long enough to ellipsis-truncate inside the `300px` sidebar (`final_step_51.png`).
  - Route `15`: Sidebar uses `"Linear Regression Analysis — Phân tích Hồi quy Tuyến tính"` (no `15 ·`), whereas `PAGE_TEXT["15"]["hero_title"]` (`vi.py:162`) shows `"15 · Linear Regression Analysis — ..."`.

### C. Page 01 Raw Sanitized Filepath & Untranslated English (`ISS-004` — High)
- **Source:** `backup_datasets.py:167-182` + `backup_dataset_service.py:25, 87-88, 189`.
- **Observed Live Defect:** Inside GTZAN manifest expander on Page 01 (`Overview`), `LibsndfileError` path sanitization leaves malformed fragment `///data////backup////gtzan////genres////jazz////jazz.00054.wav`, accompanied by untranslated English sentences (`GTZAN lacks upstream artist identifiers...`, `Formal redistribution license...`).

### D. Remaining English Technical Strings & Raw Enums (`ISS-009`, `ISS-011` — Medium)
- **Page 15 Language Switch Lag (`pages/15_Linear_Regression.py:32-52`):** `init_page` renders Hero H1/subtitle *before* `st.radio(..., key="lr_lang")` runs at line 43, delaying header translation by 1 click.
- **Page 15 Hardcoded English Subtitles (`L314, L316`):** `"OLS mean ≈ 0 on fit split"` and `"Outliers preserved"` stay English even when `lang="vi"`.
- **Internal Enums Exposed to End Users:** `INTERNAL_POC_ONLY`, `REAL_AUDIO_FEATURES_INTERNAL_POC_ONLY`, `TIER_1_PRODUCTION_BLOCKED` (`backup_datasets.py:257`), `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`, `FAIL_SOUNDFILE_DECODE`, `Optional dependency 'xgboost'/'torch' is not installed...` (`benchmark.py:75`).

### E. Plotly Chart Readability & Grid Compression (`ISS-012` — Medium)
- `src/visualization/plotly_charts.py`: fixed `height` values (`320–560px`) without responsive margin reduction or horizontal bottom legend fallback when legends contain 10 classes.
- `pages/02_Dataset_Explorer.py:114` places 3 charts in 1 row (`st.columns(3)`), `pages/06_KMeans_Clustering.py:81` places 2 charts in `[3, 2]`, and `pages/08` (`ml_leader_gtzan`) renders 10 verbose model names vertically on a narrow bar chart.

---

## 3. Accessibility Audit Summary

| Check | Status | Observations |
|---|---|---|
| Color Contrast (`#E2E8F0` / `#F8FAFC` on `#0B1120` / `#0F172A`) | **PASS** | High contrast ratio across headings, body copy, and cyan highlights (`#22D3EE`). |
| Landmark & Semantic Roles | **GOOD** | `.ms-hero` uses `<h1>`; global governance bar uses `role="status"` & `aria-label`; synthetic alert uses `role="alert"`. |
| Chart & Table Alternatives | **PARTIAL** | Backup tables in `backup_datasets.py` set `alt=...`; primary tables/charts across `01`–`15` rely on captions/markdown headings without screen-reader alt/ARIA summaries (`ISS-018`). |
| Keyboard & Zoom / `375px` Reflow | **FAIL** | Severe horizontal scrolling & crushed multi-column blocks violate WCAG 2.1 Level AA `1.4.10 Reflow` (`ISS-002`). |
| Internationalization (`vi` consistency) | **PARTIAL** | Core UI is Vietnamese, but `ISS-004`, `ISS-009`, `ISS-011` leak English technical fragments. |
