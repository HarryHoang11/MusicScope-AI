# Phương pháp luận Thống kê Suy diễn Nâng cao — MusicScope AI

Tài liệu đặc tả nền tảng toán học, kiểm tra giả định và quy chuẩn diễn giải khoa học của module [`src/services/advanced_statistics.py`](../src/services/advanced_statistics.py), tích hợp trực tiếp tại trang `04 · Thống kê & Kiểm định` và `05 · Phân tích tương quan`.

## 1. Hệ thống 13 Nhóm Chỉ số Thống kê Mô tả

`compute_comprehensive_descriptive_stats()` tính toán đầy đủ trên các quan sát số hợp lệ (loại bỏ `NaN`/`Inf` trước khi tính toán và báo cáo rõ `missing_count`):
- **Xu hướng trung tâm:** `mean` ($\bar{x}$), `median` ($Q_2$), `mode_approx` (làm tròn 3 chữ số).
- **Độ phân tán & Cực trị:** `std` ($s$, `ddof=1`), `variance` ($s^2$), `min`, `max`, `range` ($\max - \min$), `q25`, `q75`, `iqr` ($Q_3 - Q_1$), `cv_pct` ($s/|\bar{x}| \times 100\%$).
- **Hình dạng phân bố:** `skewness` (Fisher-Pearson hiệu chỉnh chệch) và `kurtosis` (Excess Kurtosis, bằng 0 với phân bố chuẩn).

## 2. Khoảng tin cậy (Confidence Intervals) & Phân biệt SD / SE / CI

`compute_confidence_intervals()` xuất đồng thời mức **90%**, **95%**, và **99%**:
- **Độ lệch chuẩn (SD):** đo mức biến thiên giữa từng bản nhạc riêng lẻ quanh trung bình mẫu.
- **Sai số chuẩn (SE = SD / $\sqrt{n}$):** đo độ bất định của thống kê trung bình mẫu khi lặp lại phép lấy mẫu.
- **Khoảng tin cậy (CI):** tự động chọn **Student-$t$ parametric** khi cỡ mẫu đủ lớn hoặc phân bố cân đối, và chuyển sang **Bootstrap Percentile (1.000 lần lặp, seed cố định)** khi $n < 30$ kèm vi phạm chuẩn hoặc $|\text{Skewness}| > 1.0$. Tự động chặn khi $n < 2$ hoặc phương sai bằng 0.

## 3. Kiểm tra Giả định & 9 Phép Kiểm định Giả thuyết

Trước mỗi kiểm định tham số, `check_test_assumptions()` kiểm tra:
1. Cảnh báo cỡ mẫu quá nhỏ ($n < 3$) và phương sai bằng 0.
2. Đếm ngoại lai theo ngưỡng Tukey $1.5 \times \text{IQR}$.
3. Kiểm định phân bố chuẩn bằng **Shapiro–Wilk** ($n \le 5.000$) hoặc **D'Agostino–Pearson** ($n > 5.000$).
4. Kiểm định đồng nhất phương sai bằng **Levene's Test (Brown–Forsythe center='median')**.
5. Tự động khuyến nghị chuyển sang **Welch**, **Mann–Whitney U**, **Kruskal–Wallis** hoặc **Wilcoxon** khi giả định bị vi phạm.

Danh sách 9 phép kiểm định trong `run_hypothesis_test()` đều trả về $H_0$, $H_1$, thống kê kiểm định, bậc tự do (`df`), $p$-value, khoảng tin cậy (nếu có) và **Effect Size** tương ứng:
- `independent_t`: **Cohen's $d$** & **Hedges' $g$** (tự chuyển Welch khi Levene $p < \alpha$).
- `paired_t`: **Cohen's $d_z$** & **Hedges' $g_z$**.
- `one_way_anova` & `welch_anova`: **Eta-squared ($\eta^2$)** & **Partial $\eta^2$**.
- `chi_square`: **Cramér's $V$** + cảnh báo nếu >20% ô có tần suất kỳ vọng < 5.
- `mann_whitney_u`: **Rank-Biserial Correlation ($r_{rb}$)**.
- `kruskal_wallis`: **Epsilon-squared ($\varepsilon^2$)**.
- `shapiro_wilk`: thống kê $W$ và $1 - W$.
- `levene`: thống kê $W/F$ và tỷ số phương sai Max/Min.

## 4. Tương quan Đa dạng & Kiểm soát Tương quan Giả

`compute_advanced_correlation()` và `compute_pairwise_advanced_correlations_fdr()` hỗ trợ **Pearson ($r$)**, **Spearman ($\rho$)**, **Kendall ($\tau_b$)** kèm khoảng tin cậy Fisher-$z$, hiệu chỉnh đa kiểm định **Benjamini–Hochberg FDR**, và **Partial Correlation** (tương quan phần dư OLS sau khi loại bỏ biến kiểm soát). Mọi đầu ra đều nhấn mạnh quy chuẩn **tương quan không đồng nghĩa quan hệ nhân quả**.
