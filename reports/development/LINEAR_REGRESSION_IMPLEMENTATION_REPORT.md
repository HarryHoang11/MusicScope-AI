# BÁO CÁO TRIỂN KHAI LINEAR REGRESSION ANALYSIS — MUSICSCOPE AI

**Feature:** `pages/15_Linear_Regression.py` (**Linear Regression Analysis**, `y = ax + b`)  
**Repository:** `D:\CSA\MusicScope AI` (`phase-8-accuracy-reliability`)  
**Final Verdict:** **`COMPLETE_WITH_LIMITATIONS`**

---

## 1. Files Created & Modified

### Created Files (`4`)
1. `src/statistical_analysis/linear_regression.py` — Pure statistical OLS regression core (`LinearRegression`, `prepare_regression_pair`, `run_simple_linear_regression`, `predict_linear_value`, `format_linear_equation`, `format_number_adaptive`).
2. `src/services/linear_regression_service.py` — Shared dataset discovery (`list_regression_datasets`, `load_regression_dataset`, `apply_regression_filters`), valid continuous numeric filtering, schema-adaptive suggested variable pairs, and unit metadata resolution.
3. `src/i18n/regression_i18n.py` — Full bilingual (`vi` / `en`) dictionary covering all Page 15 UI controls, metrics, warnings, methodology notes, and provenance labels.
4. `pages/15_Linear_Regression.py` — Dark-Navy Streamlit page integrating dataset selection, filtering, X/Y selectors, dynamic equation banner, KPI metrics, interactive Plotly scatter/line + residual scatter & histogram, range-checked prediction panel, methodology, provenance JSON, and zero-disk-write CSV download.
5. `tests/unit/test_linear_regression_phase15.py` — Comprehensive test suite covering OLS exactness, `R²/MAE/MSE/RMSE`, `NaN`/`Inf`/duplicate handling, insufficient/non-numeric/Boolean/constant-X rejection, in-range vs extrapolated prediction, zero test-set leakage invariance, real vs metadata vs synthetic provenance isolation, VI/EN i18n AppTest, metadata-only fallback, and zero `outputs/exports/` writes.

*(Báo cáo triển khai này: `reports/development/LINEAR_REGRESSION_IMPLEMENTATION_REPORT.md` — tổng cộng `5` tệp mã/test/trang mới + `1` báo cáo).*

### Modified Files (`4`)
1. `src/i18n/vi.py` — Bổ sung tuyến thứ 16 vào `NAV_PAGES` (`("pages/15_Linear_Regression.py", "📏", "Linear Regression Analysis — Phân tích Hồi quy Tuyến tính")`) và `PAGE_TEXT["15"]`. Giữ nguyên toàn bộ 15 route cũ (`app.py`, `01..14`).
2. `src/visualization/plotly_charts.py` — Bổ sung `linear_regression_scatter_plot()` (scatter + OLS line + `y = ax + b` annotation + units + optional predicted diamond point) và `linear_regression_residual_plots()` (Residuals vs Fitted `ŷ` có đường `residual = 0` & `residual_mean` + Residual distribution histogram) sử dụng `apply_scientific_theme()`.
3. `tests/dashboard/test_streamlit_smoke.py` — Thêm `"pages/15_Linear_Regression.py"` vào `ALL_SCRIPTS` (`16` routes).
4. `tests/unit/test_localization_vi.py` — Cập nhật `len(NAV_PAGES) == 16`, `len(PAGE_TEXT) == 16` kèm kiểm tra nhãn `Linear Regression Analysis`, giữ nguyên các ràng buộc đối với 15 trang cũ.

---

## 2. Architecture Integration

- **Zero separate pipeline / no schema mutations:** Tái sử dụng `backup_dataset_service.load_real_cached_features("gtzan")`, `load_metadata_catalog()`, `load_or_create_synthetic_demo()`, `analytics_service.get_feature_dataset_for_page()`, `get_feature_catalog_df()`, `build_csv_export_bytes()`, `init_page()`, `render_kpi_card()`, `render_plotly_chart()`, và `render_synthetic_warning_banner()`.
- **Navigation & Theme:** Tích hợp vào `NAV_PAGES` trên `dashboard/components/sidebar.py` với giao diện Dark-Navy (`#0B1120` / `#111827` / `#22D3EE`). Toàn bộ 15 route cũ giữ nguyên tên tệp vật lý và không bị thay đổi hành vi.
- **Zero render-time disk writes:** Xuất CSV đi qua `build_csv_export_bytes()` trong bộ nhớ; các tệp trong `outputs/exports/` không bị ghi mới khi render hoặc chạy test.
- **Dependency neutrality:** Chỉ sử dụng `scikit-learn`, `scipy`, `numpy`, `pandas`, `plotly`, `streamlit` sẵn có trong `requirements.txt` (`0` gói mới).

---

## 3. Regression Methodology & Metrics Implemented

- **Estimator:** `sklearn.linear_model.LinearRegression` trên một biến độc lập `X` và một biến phụ thuộc `Y` liên tục, tính toàn bộ bằng `float64` trước khi định dạng hiển thị (`format_number_adaptive()`).
- **Strict data validation (`prepare_regression_pair`):**
  - Chặn cột `bool` (`pd.api.types.is_bool_dtype`), cột không phải số (`~is_numeric_dtype`), và `x_col == y_col`.
  - Loại bỏ có kiểm đếm `NaN`/`None` (`missing_dropped`) và `±Inf` (`inf_dropped`), báo cáo số cặp `(X, Y)` trùng lặp (`duplicate_pair_rows`) kèm tùy chọn dedup rõ ràng (`deduplicate_exact_pairs`, mặc định `False`).
  - **Không bao giờ tự động xóa outliers (`outliers_removed = 0`).**
  - Chặn tập quá nhỏ (`n < 3` ở Exploratory; `n < 10` hoặc train `< 3` / test `< 2` ở Train/Test) và chặn biến `X` hằng số (`std(X) <= 1e-12` / `ptp(X) == 0`).
- **Evaluation modes:**
  - `Exploratory fit`: Khớp trên toàn bộ dữ liệu sạch để phân tích xu hướng mô tả.
  - `Train / Test evaluation`: `train_test_split(..., test_size=..., random_state=42)` chạy **trước** `model.fit(X_train, y_train)`; các chỉ số chính (`R²`, `MAE`, `MSE`, `RMSE`, `Residual Mean/Std`, `Max |eᵢ|`) báo cáo trên tập Test độc lập, đồng thời đối chiếu bảng Train vs Test để minh bạch hoàn toàn và chống leakage.
- **Scientific framing & Prediction (`predict_linear_value`):**
  - Phân biệt rõ **Fit quality (`R²`)**, **Prediction error (`MAE`, `MSE`, `RMSE`)**, và **Statistical association (`Pearson r`, `p-value`)**.
  - Không diễn giải `R²` là độ chính xác phân loại và không suy ra quan hệ nhân quả (`Causation`).
  - Tính `ŷ = a·X + b` kèm phát hiện ngoại suy `X < x_min_fit` hoặc `X > x_max_fit`, phát cảnh báo nếu ngoài phạm vi quan sát và ghi rõ đây chỉ là **point estimate** (không tự gán thành confidence/prediction interval).

---

## 4. Dataset & Provenance Handling

| Nguồn dữ liệu khám phá (`list_regression_datasets`) | Trạng thái & Cờ Provenance | Số bản nhạc & Cột số khả dụng | Ghi chú hiển thị trên UI |
|---|---|---|---|
| `gtzan_cache_v2` | `REAL_AUDIO_FEATURES_INTERNAL_POC_ONLY` (`is_synthetic=False`) | `984` tracks · `67` cột số (`65` Librosa DSP + `duration_seconds`, `tempo_stability_score`; loại trừ ID/bytes/SR hằng số) | Ghi nhãn `INTERNAL_POC_ONLY`, lọc theo `split` & `primary_label` |
| `fma_small_precomputed` | `REAL_PRECOMPUTED_FEATURES_AUDIO_MISSING` (`is_synthetic=False`) | `8,000` tracks · `518` đặc trưng âm học tính sẵn (`fma_track_id` đã loại) | Dùng bản features-only cho thống kê; lọc theo `split`/`primary_label` |
| `mtg_pilot_real` *(chỉ bật nếu `audio_status == "VERIFIED"`)* | `MTG_JAMENDO_VERIFIED_PILOT` | Chưa kích hoạt (`0` MP3 cục bộ -> không ngụy tạo) | Tự ẩn khi bị chặn |
| `mtg_metadata` | `METADATA_ONLY_VERIFIED` (`is_synthetic=False`, `is_metadata_only=True`) | `55,609` tracks · `5` cột (`duration_seconds`, `n_genre_tags`, `n_instrument_tags`, `n_mood_theme_tags`, `n_total_tags`) | Bắt buộc hiện cảnh báo `METADATA_ONLY` (không chạy trên waveform) |
| `synthetic_demo` | `SYNTHETIC_DEMO` (`is_synthetic=True`) | `240` tracks · `65` đặc trưng Librosa tổng hợp | Bắt buộc hiện `render_synthetic_warning_banner()`, tách biệt khỏi dữ liệu thật |

---

## 5. Verification Results (Windows Python 3.14.8 & WSL Linux Python 3.12.16)

1. **Full Repository Suite — Windows `.venv` (`Python 3.14.8`, `scikit-learn 1.9.1`, `streamlit 1.67.0`):**
   - `compileall -q app.py src dashboard pages tests`: **Exit `0`**.
   - `pip check`: **`No broken requirements found.`**
   - `pytest -ra` toàn bộ kho (`steps/6102`): **`283 passed, 0 failed, 0 skipped, 176 warnings in 256.18s (0:04:16)`** *(gồm `8` tests mới trong `test_linear_regression_phase15.py`, `3` trong `test_localization_vi.py`, `20` trong `test_streamlit_smoke.py` với 16/16 routes).*
2. **Linux Python 3.12.16 Clean Clone Simulation (WSL, `CPython 3.12.16` qua `uv`, `streamlit 1.68.0`, `scikit-learn 1.9.1`, `pandas 3.1.2`):**
   - `compileall -q app.py src dashboard pages tests`: **Exit `0`**.
   - `pytest tests/unit/test_linear_regression_phase15.py tests/unit/test_localization_vi.py tests/dashboard/test_streamlit_smoke.py -v` (`steps/6097`): **`31 passed, 0 failed in 40.38s`**, xác nhận **16/16 routes** (`app.py` + `pages/01..15`) render sạch không exception và `model_bundle.joblib` không có mặt trong bản mô phỏng Cloud vẫn chạy bình thường.

---

## 6. Known Limitations & Unresolved Repository State

1. **Không tồn tại các cột Spotify (`energy`, `loudness`, `acousticness`, `danceability`, `valence`, `speechiness`, `instrumentalness`):** MusicScope AI cấm dùng dữ liệu Spotify nên các tập thật không có tên cột đó. Hệ thống tự động gợi ý các cặp đại lượng vật lý tương ứng (`rms_mean -> spectral_contrast_mean`, `tempo_bpm -> onset_strength_mean`, `spectral_centroid_mean -> spectral_rolloff_mean`, v.v.) hoặc metadata (`duration_seconds -> n_total_tags`), và vẫn tự nhận diện cặp tên Spotify nếu đầu vào bảng dữ liệu có sẵn các cột đó.
2. **Audio thô MTG-Jamendo vẫn bị chặn (`BLOCKED`):** Phân tích trên MTG-Jamendo ở Trang 15 hiện chỉ thực hiện trên biến siêu dữ liệu (`METADATA_ONLY`), không phải đặc trưng tín hiệu waveform MTG-Jamendo.
3. **Phạm vi i18n trên Sidebar chung:** Toàn bộ nội dung trên Page 15 chuyển đổi song ngữ đầy đủ `VI / EN` (`lr_lang`), trong khi thanh điều hướng sidebar dùng chung (`dashboard/components/sidebar.py` & `src/i18n/vi.py`) giữ nguyên tiếng Việt theo kiến trúc đa trang hiện tại của dự án.
4. **Ước lượng điểm (`Point Estimate`):** Chưa tính khoảng tin cậy (`Confidence Interval`) hay khoảng dự đoán (`Prediction Interval`) trong bảng Prediction để tránh công thức xấp xỉ sai giả định khi phần dư không đồng nhất phương sai.
5. **Trạng thái Git chưa commit/push/deploy (theo giới hạn nhiệm vụ):** Các tệp mới của Trang 15 (`linear_regression.py`, `linear_regression_service.py`, `regression_i18n.py`, `15_Linear_Regression.py`, tests, báo cáo này) hiện nằm trên working tree (`M`/`??` bên cạnh 58 tệp đã stage ở lượt chuẩn bị trước), **chưa commit, chưa push và chưa kiểm thử trực tiếp trên live Streamlit Community Cloud**. Toàn bộ 6 tài sản bảo vệ giữ nguyên SHA-256.
