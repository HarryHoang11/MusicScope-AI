"""Bilingual (Vietnamese & English) UI translations for Page 15: Linear Regression Analysis."""

from __future__ import annotations

REGRESSION_TEXT: dict[str, dict[str, str]] = {
    "vi": {
        "page_title": "Linear Regression Analysis",
        "hero_title": "15 · Linear Regression Analysis — Phân tích Hồi quy Tuyến tính (y = ax + b)",
        "hero_sub": (
            "Mô hình hóa liên kết tuyến tính đơn biến giữa các đặc trưng âm thanh hoặc siêu dữ liệu đã xác minh. "
            "Đây là công cụ phân tích thống kê (Exploratory / Train-Test OLS), KHÔNG phải mô hình phân loại thể loại nhạc."
        ),
        "lang_label": "Ngôn ngữ giao diện (Page 15 UI Language)",
        "scope_banner": (
            "**Phạm vi Khoa học:** Hồi quy tuyến tính đơn giản (`y = ax + b`) đo mức độ liên kết tuyến tính và sai số dự đoán tuyến tính. "
            "Hệ số tương quan/hồi quy **không chứng minh quan hệ nhân quả (Causation)** và chỉ số **R² không phải % độ chính xác phân loại**."
        ),
        "spotify_note": (
            "**Ghi chú về tên biến gợi ý:** MusicScope AI **cấm sử dụng dữ liệu Spotify API** nên các cột độc quyền như `energy`, `loudness`, "
            "`acousticness`, `danceability`, `valence`, `speechiness` không tồn tại trong kho dữ liệu thật. Các cặp gợi ý bên dưới ánh xạ trung thực tới "
            "đặc trưng vật lý Librosa (`rms_mean`, `tempo_bpm`, `spectral_centroid_mean`, `spectral_contrast_mean`, ...) hoặc metadata thực có."
        ),
        "metadata_warning": (
            "**LƯU Ý NGUỒN SIÊU DỮ LIỆU (`METADATA_ONLY`):** Phân tích đang chạy trực tiếp trên biến danh mục/metadata "
            "(`duration_seconds`, `n_genre_tags`, ...), **KHÔNG phải đặc trưng trích xuất từ tín hiệu waveform âm thanh**."
        ),
        "sec_dataset": "1. Chọn Nguồn dữ liệu, Bộ lọc & Biến Hồi quy (X → Y)",
        "dataset_label": "Chọn Bộ dữ liệu Phân tích",
        "split_label": "Lọc theo Tập chia (Split)",
        "category_label": "Lọc theo Thể loại / Giấy phép",
        "all_opt": "Tất cả (ALL)",
        "preset_label": "Cặp biến Gợi ý Phù hợp Tập dữ liệu",
        "preset_custom": "Tùy chọn thủ công (X / Y bên dưới)",
        "x_label": "Biến Độc lập X (Independent Variable)",
        "y_label": "Biến Phụ thuộc Y (Dependent Variable)",
        "eval_mode_label": "Chế độ Đánh giá Hồi quy",
        "eval_exploratory": "Exploratory fit (Khớp toàn bộ dữ liệu để mô tả xu hướng)",
        "eval_train_test": "Train / Test evaluation (Tách tập kiểm thử chống rò rỉ)",
        "test_size_label": "Tỷ lệ Tập Test",
        "dedup_label": "Loại bỏ các dòng trùng lặp chính xác (X, Y) trước khi fit",
        "insufficient_numeric": "Dataset hiện tại không có đủ tối thiểu 2 cột số (numeric) hợp lệ.",
        "sec_equation": "2. Phương trình Hồi quy & Chỉ số Đánh giá Chính",
        "mode_badge_exp": "CHẾ ĐỘ EXPLORATORY FIT — Khớp mô tả trên toàn bộ tập sạch (không dùng dự đoán ngoài mẫu).",
        "mode_badge_tt": "CHẾ ĐỘ TRAIN / TEST EVALUATION — Fit hoàn toàn trên Train (`random_state=42`); các chỉ số chính đánh giá trên tập Test độc lập.",
        "eq_caption": "Phương trình hồi quy tuyến tính (hệ số tính ở độ chính xác đầy đủ float64):",
        "kpi_r2_lbl": "Chất lượng khớp (R²)",
        "kpi_r2_sub": "Fit quality: Tỷ lệ phương sai Y được giải thích tuyến tính (KHÔNG phải % độ chính xác)",
        "kpi_mae_lbl": "Sai số Tuyệt đối TB (MAE)",
        "kpi_mae_sub": "Prediction error: Độ lệch |y - ŷ| trung bình cùng đơn vị Y",
        "kpi_rmse_lbl": "Sai số Toàn phương Căn (RMSE)",
        "kpi_rmse_sub": "Prediction error: Nhạy với phần dư lớn | MSE = {mse}",
        "kpi_n_lbl": "Số Quan sát Hợp lệ",
        "kpi_n_sub": "Fit={fit_n} · Eval={eval_n} (Pearson r = {r_str})",
        "sec_cleaning": "Báo cáo Tiền xử lý & Toàn vẹn Mẫu (Không tự động xóa Outliers)",
        "sec_scatter": "3. Đồ thị Phân tán Tương tác & Đường Hồi quy",
        "sec_residuals": "4. Phân tích Phần dư (Residual Analysis: eᵢ = yᵢ - ŷᵢ)",
        "res_mean_lbl": "Trung bình Phần dư (Residual Mean)",
        "res_std_lbl": "Độ lệch chuẩn Phần dư",
        "res_max_lbl": "|eᵢ| Lớn nhất",
        "res_note": (
            "**Giải thích phần dư:** Điểm có phần dư $|e_i| = |y_i - \\hat y_i|$ lớn phản ánh những bản nhạc khó dự đoán bằng mô hình đường thẳng "
            "hoặc mối liên hệ giữa hai biến mang tính phi tuyến / nhiều nhiễu. Hệ thống **KHÔNG tự động xóa ngoại lai (Outliers)** để làm đẹp $R^2$."
        ),
        "sec_predict": "5. Dự đoán Thử nghiệm Theo Giá trị X Nhập vào",
        "predict_x_label": "Nhập giá trị biến X để tính ŷ = a·X + b",
        "pred_y_lbl": "Giá trị Dự đoán (ŷ)",
        "pred_bounds_lbl": "Phạm vi X quan sát trong tập fit",
        "pred_status_lbl": "Trạng thái Phạm vi",
        "pred_in_range": "Trong phạm vi (Nội suy)",
        "pred_extrap": "NGOẠI SUY (Ngoài phạm vi fit)",
        "pred_extrap_warn": (
            "⚠️ **Cảnh báo Ngoại suy (Extrapolation):** Giá trị X = `{x}` nằm ngoài khoảng quan sát `[{lo}, {hi}]` của dữ liệu khớp mô hình. "
            "Đường hồi quy có thể sai lệch nghiêm trọng ngoài miền dữ liệu — **KHÔNG coi kết quả ngoại suy là đáng tin cậy**."
        ),
        "pred_interval_note": (
            "Đây là **ước lượng điểm (Point Estimate)** từ đường thẳng OLS; hệ thống không tự ý gán làm Khoảng tin cậy (Confidence Interval) "
            "hay Khoảng dự đoán (Prediction Interval)."
        ),
        "sec_method": "6. Phân biệt Khái niệm, Giới hạn & Nguồn gốc Dữ liệu (Provenance)",
        "method_body": (
            "- **Chất lượng khớp (`R²` — Fit Quality):** Phản ánh tỷ lệ biến thiên của `Y` được mô hình `y = ax + b` giải thích trên tập đánh giá; `R²` có thể âm trên tập Test nếu đường thẳng tệ hơn dự đoán bằng trung bình.\n"
            "- **Sai số dự đoán (`MAE`, `MSE`, `RMSE`):** Đo độ lớn sai lệch giữa giá trị thực `y_i` và giá trị dự đoán `ŷ_i` theo đơn vị của `Y`.\n"
            "- **Liên kết thống kê (`Pearson r`, `p-value`):** Đo mức độ đồng biến/nghịch biến tuyến tính giữa hai biến — **không suy ra X gây ra Y (Causation)**.\n"
            "- **Tách biệt mô hình:** Trang này chỉ phục vụ hồi quy tuyến tính thống kê, độc lập hoàn toàn với các bộ phân loại thể loại GTZAN v2 (`HybridSoftVoting_257d`)."
        ),
        "export_btn": "Tải xuống Bảng Quan sát & Phần dư Hồi quy (CSV)",
        "error_prefix": "Không thể thực hiện hồi quy trên tổ hợp biến hiện tại",
    },
    "en": {
        "page_title": "Linear Regression Analysis",
        "hero_title": "15 · Linear Regression Analysis — Univariate OLS Trend & Diagnostics (y = ax + b)",
        "hero_sub": (
            "Statistical association, linear fit quality, prediction error, residual diagnostics, and range-checked estimation "
            "on verified MusicScope AI features or metadata. Statistical analysis only — NOT a music genre classifier."
        ),
        "lang_label": "Interface Language (Page 15 UI Language)",
        "scope_banner": (
            "**Scientific Scope:** Simple linear regression (`y = ax + b`) quantifies linear association and linear prediction error only. "
            "Regression coefficients **do NOT establish causality**, and **R² is NOT classification accuracy**."
        ),
        "spotify_note": (
            "**Variable Preset Transparency:** Because MusicScope AI prohibits Spotify Web API data, proprietary Spotify columns (`energy`, `loudness`, "
            "`acousticness`, `danceability`, `valence`, `speechiness`) are absent from real datasets. Suggestions adapt dynamically to actual "
            "Librosa DSP features (`rms_mean`, `tempo_bpm`, `spectral_centroid_mean`, ...) or verified catalog metadata present."
        ),
        "metadata_warning": (
            "**METADATA-ONLY NOTICE (`METADATA_ONLY`):** This regression uses catalog metadata descriptors "
            "(`duration_seconds`, tag counts), **NOT acoustic features extracted directly from audio waveforms**."
        ),
        "sec_dataset": "1. Dataset Selection, Filters & Variable Pair (X → Y)",
        "dataset_label": "Select Dataset",
        "split_label": "Filter by Split",
        "category_label": "Filter by Genre / License",
        "all_opt": "ALL",
        "preset_label": "Suggested Variable Pair (Adapted to Schema)",
        "preset_custom": "Custom selection (choose X / Y below)",
        "x_label": "Independent Variable (X)",
        "y_label": "Dependent Variable (Y)",
        "eval_mode_label": "Evaluation Mode",
        "eval_exploratory": "Exploratory fit (fit on all valid observations for descriptive association)",
        "eval_train_test": "Train / Test evaluation (strict split with zero test leakage into fit)",
        "test_size_label": "Test Split Fraction",
        "dedup_label": "Drop exact duplicate (X, Y) value pairs before fitting",
        "insufficient_numeric": "The filtered dataset does not contain at least 2 valid continuous numeric columns.",
        "sec_equation": "2. Regression Equation & Evaluation Metrics",
        "mode_badge_exp": "EXPLORATORY FIT MODE — Descriptive fit on all clean observations (not an out-of-sample benchmark).",
        "mode_badge_tt": "TRAIN / TEST EVALUATION MODE — Fit strictly on Train (`random_state=42`); headline metrics reported on held-out Test.",
        "eq_caption": "Fitted OLS regression equation (coefficients computed at full float64 precision):",
        "kpi_r2_lbl": "Fit Quality (R²)",
        "kpi_r2_sub": "Variance explained on evaluated Y (NOT classification accuracy %)",
        "kpi_mae_lbl": "Mean Absolute Error (MAE)",
        "kpi_mae_sub": "Prediction error: mean |y - ŷ| in Y units",
        "kpi_rmse_lbl": "Root Mean Squared Error (RMSE)",
        "kpi_rmse_sub": "Prediction error sensitive to large residuals | MSE = {mse}",
        "kpi_n_lbl": "Clean Observations (n)",
        "kpi_n_sub": "Fit={fit_n} · Eval={eval_n} (Pearson r = {r_str})",
        "sec_cleaning": "Cleaning & Data Integrity Summary (Outliers Preserved)",
        "sec_scatter": "3. Interactive Scatter Plot & Regression Line",
        "sec_residuals": "4. Residual Diagnostics (eᵢ = yᵢ - ŷᵢ)",
        "res_mean_lbl": "Residual Mean",
        "res_std_lbl": "Residual Std Dev",
        "res_max_lbl": "Max |eᵢ|",
        "res_note": (
            "**Residual Interpretation:** Large residuals $|e_i| = |y_i - \\hat y_i|$ indicate tracks poorly approximated by a straight line "
            "or potential non-linear structure. **Outliers are NEVER automatically removed** to inflate R²."
        ),
        "sec_predict": "5. Point Prediction from Custom X Input",
        "predict_x_label": "Enter value for X to estimate ŷ = a·X + b",
        "pred_y_lbl": "Predicted Y (ŷ)",
        "pred_bounds_lbl": "Observed Fit X Range",
        "pred_status_lbl": "Range Check",
        "pred_in_range": "Within Observed Range",
        "pred_extrap": "EXTRAPOLATION (Outside Fit Range)",
        "pred_extrap_warn": (
            "⚠️ **Extrapolation Warning:** Input X = `{x}` falls outside observed fit range `[{lo}, {hi}]`. "
            "Linear relationships may break down outside observed support — **do NOT treat extrapolated predictions as reliable**."
        ),
        "pred_interval_note": (
            "Displayed prediction is an **OLS point estimate only**; it must NOT be interpreted as a confidence interval or prediction interval."
        ),
        "sec_method": "6. Methodology, Scientific Guardrails & Provenance",
        "method_body": (
            "- **Fit Quality (`R²`):** Fraction of variance in `Y` captured by the straight line on the evaluated split; `R²` can be negative on held-out Test if the line underperforms the test mean.\n"
            "- **Prediction Error (`MAE`, `MSE`, `RMSE`):** Quantify error magnitude (`y - ŷ`) in target units rather than association strength.\n"
            "- **Statistical Association (`Pearson r`, `p-value`):** Measure linear co-variation only — **never infer causal effect (`X causes Y`)**.\n"
            "- **Model Separation:** Isolated statistical module independent from GTZAN v2 genre classification (`HybridSoftVoting_257d`)."
        ),
        "export_btn": "Download Regression Observations & Residuals (CSV)",
        "error_prefix": "Cannot compute linear regression on the current selection",
    },
}
