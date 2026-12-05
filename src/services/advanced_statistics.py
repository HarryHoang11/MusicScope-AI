"""Dịch vụ Phân tích Thống kê Suy diễn Nâng cao (CI 90/95/99%, Kiểm định Giả định & 9 Phép kiểm định, Effect Size, Kendall & Partial Correlation)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import combinations
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

DESCRIPTIVE_METRIC_DOCS: tuple[dict[str, str], ...] = (
    {
        "metric": "mean",
        "label": "Trung bình (Mean)",
        "definition": "Giá trị trung bình cộng của toàn bộ các quan sát hợp lệ.",
        "formula": r"\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i",
        "practical_meaning": "Đo tâm phân bố trọng tâm vật lý; nhạy cảm với giá trị ngoại lai.",
        "reading_guide": "So sánh với Trung vị: nếu |Mean - Median| lớn, phân bố bị lệch.",
    },
    {
        "metric": "median",
        "label": "Trung vị (Median)",
        "definition": "Giá trị đứng giữa khi sắp xếp mẫu theo thứ tự tăng dần (phân vị 50%).",
        "formula": r"Q_2 = x_{(n+1)/2}",
        "practical_meaning": "Thước đo vị trí trung tâm bền vững trước ngoại lai.",
        "reading_guide": "Ưu tiên dùng khi biến âm học có đuôi dài hoặc ngoại lai mạnh.",
    },
    {
        "metric": "mode_approx",
        "label": "Yếu vị xấp xỉ (Mode)",
        "definition": "Giá trị xuất hiện phổ biến nhất (làm tròn 3 chữ số với biến liên tục).",
        "formula": r"\operatorname{argmax}_x f(x)",
        "practical_meaning": "Phản ánh vùng giá trị tập trung mật độ cao nhất.",
        "reading_guide": "Hữu ích để nhận ra đỉnh kép hoặc giá trị chuẩn hóa phổ biến.",
    },
    {
        "metric": "std",
        "label": "Độ lệch chuẩn (Standard Deviation)",
        "definition": "Căn bậc hai của phương sai mẫu hiệu chỉnh bậc tự do (ddof=1).",
        "formula": r"s = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar{x})^2}",
        "practical_meaning": "Đo độ phân tán điển hình quanh trung bình theo cùng đơn vị biến.",
        "reading_guide": "s càng lớn cho thấy độ biến thiên giữa các bản nhạc càng rộng.",
    },
    {
        "metric": "variance",
        "label": "Phương sai (Variance)",
        "definition": "Trung bình bình phương độ lệch so với trung bình mẫu (ddof=1).",
        "formula": r"s^2 = \frac{1}{n-1}\sum_{i=1}^{n}(x_i-\bar{x})^2",
        "practical_meaning": "Nền tảng tính ANOVA, Levene và kiểm định tham số.",
        "reading_guide": "So sánh tỷ lệ phương sai giữa các nhóm để kiểm tra đồng nhất phương sai.",
    },
    {
        "metric": "min",
        "label": "Giá trị nhỏ nhất (Min)",
        "definition": "Quan sát nhỏ nhất trong tập dữ liệu hợp lệ.",
        "formula": r"\min_i x_i",
        "practical_meaning": "Xác định cận dưới thực tế của đặc trưng âm học.",
        "reading_guide": "Kiểm tra các giá trị âm bất hợp lý (ví dụ BPM <= 0).",
    },
    {
        "metric": "max",
        "label": "Giá trị lớn nhất (Max)",
        "definition": "Quan sát lớn nhất trong tập dữ liệu hợp lệ.",
        "formula": r"\max_i x_i",
        "practical_meaning": "Xác định cận trên thực tế của đặc trưng.",
        "reading_guide": "Giúp phát hiện cực trị hoặc lỗi trích xuất bất thường.",
    },
    {
        "metric": "range",
        "label": "Biên độ (Range)",
        "definition": "Hiệu số giữa giá trị lớn nhất và giá trị nhỏ nhất.",
        "formula": r"R = \max(x) - \min(x)",
        "practical_meaning": "Phản ánh toàn bộ độ trải rộng tuyệt đối của dữ liệu.",
        "reading_guide": "Rất nhạy với 1 điểm ngoại lai; cần đọc kèm IQR.",
    },
    {
        "metric": "q25_q75",
        "label": "Tứ phân vị (Q1, Q3)",
        "definition": "Phân vị thứ 25% (Q1) và 75% (Q3) chia dữ liệu thành 4 phần bằng nhau.",
        "formula": r"Q_1 = P_{25},\; Q_3 = P_{75}",
        "practical_meaning": "Khoanh vùng 50% dữ liệu nằm ở trung tâm phân bố.",
        "reading_guide": "Dùng trực tiếp để xác định ngưỡng ngoại lai Tukey 1.5 × IQR.",
    },
    {
        "metric": "iqr",
        "label": "Khoảng tứ phân vị (IQR)",
        "definition": "Độ chênh lệch giữa tứ phân vị trên Q3 và tứ phân vị dưới Q1.",
        "formula": r"\text{IQR} = Q_3 - Q_1",
        "practical_meaning": "Thước đo độ phân tán bền vững ít chịu tác động ngoại lai.",
        "reading_guide": "IQR nhỏ cho thấy nửa giữa tập mẫu tập trung dày đặc.",
    },
    {
        "metric": "skewness",
        "label": "Độ lệch (Skewness)",
        "definition": "Đo mức độ bất đối xứng của phân bố quanh trung bình (đã hiệu chỉnh chệch).",
        "formula": r"\gamma_1 = \frac{m_3}{s^3}",
        "practical_meaning": "Phân bố lệch phải (>0) hay lệch trái (<0).",
        "reading_guide": "|Skewness| > 1 báo hiệu lệch mạnh, nên ưu tiên kiểm định phi tham số.",
    },
    {
        "metric": "kurtosis",
        "label": "Độ nhọn dư (Excess Kurtosis)",
        "definition": "Đo độ dày đuôi và độ nhọn đỉnh so với phân bố chuẩn (Fisher = 0 với chuẩn).",
        "formula": r"\gamma_2 = \frac{m_4}{s^4} - 3",
        "practical_meaning": "Giá trị > 0 cho thấy đuôi nặng và nhiều cực trị hơn phân bố chuẩn.",
        "reading_guide": "Độ nhọn cao dễ làm t-test/ANOVA kém ổn định ở mẫu nhỏ.",
    },
    {
        "metric": "cv_pct",
        "label": "Hệ số biến thiên (Coefficient of Variation)",
        "definition": "Tỷ lệ phần trăm giữa độ lệch chuẩn và trị tuyệt đối trung bình.",
        "formula": r"\text{CV (\%)} = \frac{s}{|\bar{x}|} \times 100",
        "practical_meaning": "Cho phép so sánh mức độ phân tán giữa các đặc trưng khác đơn vị (Hz vs BPM).",
        "reading_guide": "Chỉ hợp lệ khi trung bình khác 0 rõ rệt và biến nằm trên thang tỷ lệ.",
    },
)


def _clean_array(values: Any) -> np.ndarray:
    s = pd.to_numeric(pd.Series(values), errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    return s.to_numpy(dtype=float)


def compute_comprehensive_descriptive_stats(
    df: pd.DataFrame,
    numeric_cols: list[str] | None = None,
) -> pd.DataFrame:
    """Tính toàn bộ 13 nhóm chỉ số thống kê mô tả bao gồm Range và CV (%)."""
    cols = numeric_cols or list(df.select_dtypes(include=[np.number]).columns)
    rows: list[dict[str, Any]] = []
    for col in cols:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
        missing_count = int(series.isna().sum())
        arr = series.dropna().to_numpy(dtype=float)
        n = int(arr.size)
        if n == 0:
            continue
        q25, median, q75 = np.percentile(arr, [25, 50, 75])
        min_v = float(np.min(arr))
        max_v = float(np.max(arr))
        mean_v = float(np.mean(arr))
        std_v = float(np.std(arr, ddof=1)) if n > 1 else 0.0
        var_v = float(np.var(arr, ddof=1)) if n > 1 else 0.0
        iqr_v = float(q75 - q25)
        rounded_mode = pd.Series(np.round(arr, 3)).mode()
        mode_v = float(rounded_mode.iloc[0]) if not rounded_mode.empty else float(median)
        cv_v = float(100.0 * std_v / abs(mean_v)) if abs(mean_v) > 1e-12 else float("nan")
        rows.append(
            {
                "feature": col,
                "count": n,
                "missing_count": missing_count,
                "mean": mean_v,
                "median": float(median),
                "mode_approx": mode_v,
                "std": std_v,
                "variance": var_v,
                "min": min_v,
                "max": max_v,
                "range": max_v - min_v,
                "q25": float(q25),
                "q75": float(q75),
                "iqr": iqr_v,
                "skewness": float(stats.skew(arr, bias=False)) if n > 2 and std_v > 0 else 0.0,
                "kurtosis": float(stats.kurtosis(arr, bias=False)) if n > 3 and std_v > 0 else 0.0,
                "cv_pct": cv_v,
            }
        )
    return pd.DataFrame(rows)


def compute_confidence_intervals(
    values: Any,
    levels: tuple[float, ...] = (0.90, 0.95, 0.99),
    method: str = "auto",
    n_bootstrap: int = 1000,
    random_state: int = 42,
) -> dict[str, Any]:
    """Tính khoảng tin cậy 90/95/99% phân biệt rõ SD, SE và CI, tự chọn Student-t hoặc Bootstrap."""
    arr = _clean_array(values)
    n = int(arr.size)
    if n < 2:
        return {
            "valid": False,
            "reason": "Cần ít nhất 2 quan sát hợp lệ để tính sai số chuẩn (SE) và khoảng tin cậy.",
            "n": n,
            "intervals": [],
        }

    mean_v = float(np.mean(arr))
    median_v = float(np.median(arr))
    sd_v = float(np.std(arr, ddof=1))
    se_v = float(sd_v / math.sqrt(n))
    if sd_v <= 1e-12:
        return {
            "valid": False,
            "reason": "Phương sai bằng 0 (các giá trị giống hệt nhau) — không thể dựng khoảng tin cậy có ý nghĩa.",
            "n": n,
            "mean": mean_v,
            "std_dev": 0.0,
            "std_error": 0.0,
            "intervals": [],
        }

    skew_v = float(stats.skew(arr, bias=False)) if n > 2 else 0.0
    norm_p = float(stats.shapiro(arr).pvalue) if 3 <= n <= 5000 else float(stats.normaltest(arr).pvalue if n >= 8 else 1.0)
    use_bootstrap = (method == "bootstrap") or (method == "auto" and (n < 30 and norm_p < 0.05 or abs(skew_v) > 1.0))

    method_used = "Bootstrap Percentile (1000 lần lặp, bền vững với phân bố lệch)" if use_bootstrap else "Student-t Parametric (tính trên sai số chuẩn SE = SD / √n)"
    boot_means = None
    if use_bootstrap:
        rng = np.random.default_rng(random_state)
        indices = rng.integers(0, n, size=(n_bootstrap, n))
        boot_means = np.mean(arr[indices], axis=1)

    intervals: list[dict[str, Any]] = []
    for lvl in levels:
        if use_bootstrap and boot_means is not None:
            alpha = 1.0 - lvl
            lo = float(np.percentile(boot_means, 100.0 * (alpha / 2.0)))
            hi = float(np.percentile(boot_means, 100.0 * (1.0 - alpha / 2.0)))
        else:
            lo, hi = (float(v) for v in stats.t.interval(lvl, df=n - 1, loc=mean_v, scale=se_v))
        intervals.append(
            {
                "confidence_level_pct": int(round(lvl * 100)),
                "estimate_mean": mean_v,
                "ci_low": lo,
                "ci_high": hi,
                "half_width": (hi - lo) / 2.0,
                "method": method_used,
            }
        )

    return {
        "valid": True,
        "n": n,
        "mean": mean_v,
        "median": median_v,
        "std_dev": sd_v,
        "std_error": se_v,
        "skewness": skew_v,
        "normality_p_value": norm_p,
        "method_used": method_used,
        "distinction_note": (
            "Phân biệt: Độ lệch chuẩn (SD) đo độ phân tán giữa từng bản nhạc; "
            "Sai số chuẩn (SE = SD/√n) đo độ bất định của giá trị trung bình mẫu; "
            "Khoảng tin cậy (CI) là dải kỳ vọng chứa tham số tổng thể ở mức tin cậy 90/95/99%."
        ),
        "intervals": intervals,
    }


@dataclass(frozen=True)
class AssumptionReport:
    """Kết quả kiểm tra giả định thống kê trước khi chạy phép kiểm định."""

    passed: bool
    warnings: tuple[str, ...]
    recommendations: tuple[str, ...]
    details: dict[str, Any]


def check_test_assumptions(
    groups: list[np.ndarray],
    paired: bool = False,
    alpha: float = 0.05,
) -> AssumptionReport:
    """Kiểm tra cỡ mẫu, giá trị thiếu/ngoại lai, phân bố chuẩn (Shapiro–Wilk) và đồng nhất phương sai (Levene)."""
    warnings: list[str] = []
    recommendations: list[str] = []
    norm_p_values: list[float] = []
    outlier_counts: list[int] = []

    for idx, g in enumerate(groups, start=1):
        n = int(g.size)
        if n < 3:
            warnings.append(f"Nhóm {idx} chỉ có n={n} (< 3), không đủ kiểm tra phân bố chuẩn ổn định.")
            continue
        q25, q75 = np.percentile(g, [25, 75])
        iqr = float(q75 - q25)
        outliers = int(np.sum((g < q25 - 1.5 * iqr) | (g > q75 + 1.5 * iqr)))
        outlier_counts.append(outliers)
        if outliers > 0:
            warnings.append(f"Nhóm {idx} có {outliers} điểm ngoại lai theo quy tắc 1.5 × IQR.")
        if float(np.std(g)) <= 1e-12:
            warnings.append(f"Nhóm {idx} có phương sai bằng 0.")
        else:
            p_n = float(stats.shapiro(g).pvalue) if n <= 5000 else float(stats.normaltest(g).pvalue)
            norm_p_values.append(p_n)
            if p_n < alpha:
                warnings.append(f"Nhóm {idx} bác bỏ giả định phân bố chuẩn (p={p_n:.4g} < {alpha}).")

    levene_p = float("nan")
    if not paired and len(groups) >= 2 and all(len(g) >= 2 for g in groups):
        if any(float(np.std(g)) > 0 for g in groups):
            _, lev_p = stats.levene(*groups, center="median")
            levene_p = float(lev_p)
            if levene_p < alpha:
                warnings.append(f"Kiểm định Levene cho thấy phương sai giữa các nhóm KHÔNG đồng nhất (p={levene_p:.4g} < {alpha}).")

    if any(p < alpha for p in norm_p_values) or any(len(g) < 15 for g in groups):
        if paired:
            recommendations.append("Khuyên dùng kiểm định phi tham số Wilcoxon Signed-Rank hoặc Bootstrap CI thay cho Paired t-test.")
        elif len(groups) == 2:
            recommendations.append("Khuyên dùng Mann–Whitney U Test (phi tham số) thay cho Independent t-test.")
        else:
            recommendations.append("Khuyên dùng Kruskal–Wallis Test (phi tham số) khi giả định chuẩn bị vi phạm.")
    if not math.isnan(levene_p) and levene_p < alpha:
        if len(groups) == 2:
            recommendations.append("Khuyên dùng Welch's t-test (equal_var=False) hoặc Mann–Whitney U.")
        elif len(groups) > 2:
            recommendations.append("Khuyên dùng Welch's ANOVA hoặc Kruskal–Wallis thay cho One-way ANOVA cổ điển.")

    warnings.append("Giả định độc lập (Independence): cần bảo đảm các quan sát không trùng nghệ sĩ hoặc phiên lặp lại gây phụ thuộc.")
    passed = len([w for w in warnings if "Giả định độc lập" not in w and "ngoại lai" not in w]) == 0
    return AssumptionReport(
        passed=passed,
        warnings=tuple(warnings),
        recommendations=tuple(dict.fromkeys(recommendations)),
        details={"normality_p_values": norm_p_values, "levene_p_value": levene_p, "outlier_counts": outlier_counts},
    )


def _magnitude_cohen_d(d: float) -> str:
    mag = abs(d)
    if mag >= 0.8:
        return "Lớn (Large)"
    if mag >= 0.5:
        return "Trung bình (Medium)"
    if mag >= 0.2:
        return "Nhỏ (Small)"
    return "Không đáng kể"


def _magnitude_eta_sq(eta2: float) -> str:
    if eta2 >= 0.14:
        return "Lớn (Large)"
    if eta2 >= 0.06:
        return "Trung bình (Medium)"
    if eta2 >= 0.01:
        return "Nhỏ (Small)"
    return "Không đáng kể"


def _magnitude_r(r: float) -> str:
    mag = abs(r)
    if mag >= 0.5:
        return "Mạnh (Large)"
    if mag >= 0.3:
        return "Trung bình (Medium)"
    if mag >= 0.1:
        return "Nhỏ (Small)"
    return "Không đáng kể"


def _welch_anova_arrays(groups: list[np.ndarray]) -> tuple[float, float, float, float, float]:
    """Tính Welch's One-Way ANOVA (thống kê F, df1, df2, p-value, omega/eta2 xấp xỉ)."""
    k = len(groups)
    ns = np.array([g.size for g in groups], dtype=float)
    means = np.array([np.mean(g) for g in groups], dtype=float)
    vars_ = np.array([np.var(g, ddof=1) for g in groups], dtype=float)
    if np.any(vars_ <= 1e-15):
        raise ValueError("Có nhóm có phương sai bằng 0 — không thể tính Welch's ANOVA.")

    weights = ns / vars_
    w_sum = float(np.sum(weights))
    mean_w = float(np.sum(weights * means) / w_sum)
    num = float(np.sum(weights * (means - mean_w) ** 2) / (k - 1))
    lambda_term = float(np.sum(((1.0 - weights / w_sum) ** 2) / (ns - 1.0)))
    denom = 1.0 + (2.0 * (k - 2.0) / (k * k - 1.0)) * lambda_term
    f_welch = num / denom
    df1 = float(k - 1)
    df2 = float((k * k - 1.0) / (3.0 * lambda_term)) if lambda_term > 1e-12 else float(np.sum(ns) - k)
    p_val = float(stats.f.sf(f_welch, df1, df2))

    all_vals = np.concatenate(groups)
    ss_total = float(np.sum((all_vals - np.mean(all_vals)) ** 2))
    ss_between = float(np.sum(ns * (means - np.mean(all_vals)) ** 2))
    eta2 = ss_between / ss_total if ss_total > 0 else 0.0
    return float(f_welch), p_val, df1, df2, float(eta2)


def run_hypothesis_test(
    test_type: str,
    groups: list[Any] | None = None,
    contingency_table: pd.DataFrame | np.ndarray | None = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Thực thi 9 phép kiểm định thống kê kèm kiểm tra giả định, H0/H1, DOF, CI và Effect Size chuẩn."""
    significance_note = (
        "Phân biệt: (1) Ý nghĩa thống kê (Statistical Significance: p < α) cho biết kết quả khó do ngẫu nhiên thuần túy; "
        "(2) Kích thước ảnh hưởng (Effect Size: Cohen's d, Hedges' g, η², Cramér's V) đo độ lớn thực sự không phụ thuộc cỡ mẫu; "
        "(3) Ý nghĩa thực tiễn (Practical Significance) xem xét độ lớn ấy có giá trị ứng dụng âm nhạc hay không."
    )

    if test_type == "chi_square":
        if contingency_table is None:
            raise ValueError("Kiểm định Chi-square yêu cầu bảng chéo (contingency_table).")
        arr_ct = np.asarray(contingency_table, dtype=float)
        if arr_ct.ndim != 2 or arr_ct.shape[0] < 2 or arr_ct.shape[1] < 2:
            raise ValueError("Bảng chéo Chi-square phải có kích thước tối thiểu 2 × 2.")
        n_total = float(np.sum(arr_ct))
        if n_total <= 0:
            raise ValueError("Tổng tần suất bảng chéo phải > 0.")
        chi2, p_val, dof, expected = stats.chi2_contingency(arr_ct)
        min_dim = max(1, min(arr_ct.shape[0] - 1, arr_ct.shape[1] - 1))
        cramers_v = float(math.sqrt(chi2 / (n_total * min_dim)))
        low_exp_pct = float(100.0 * np.mean(expected < 5.0))
        warns = ["Bảng chéo có >20% ô mang tần suất kỳ vọng < 5; nên gộp nhóm hoặc thận trọng diễn giải." ] if low_exp_pct > 20.0 else []
        if np.any(expected < 1.0):
            warns.append("Tồn tại ô có tần suất kỳ vọng < 1, vi phạm giả định Chi-square.")

        reject = bool(p_val < alpha)
        return {
            "test_type": "chi_square",
            "test_name": "Chi-square Test of Independence",
            "H0": "Hai biến phân loại độc lập thống kê (không có mối liên kết phân bố).",
            "H1": "Hai biến phân loại có mối liên kết phụ thuộc (phân bố tỷ lệ khác nhau giữa các nhóm).",
            "statistic_name": "χ²",
            "statistic": float(chi2),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": int(dof),
            "confidence_interval": None,
            "effect_size_name": "Cramér's V",
            "effect_size_value": cramers_v,
            "effect_size_magnitude": _magnitude_r(cramers_v),
            "assumptions": {"passed": len(warns) == 0, "warnings": warns, "recommendations": ["Dùng Fisher's Exact Test cho bảng 2×2 có ô nhỏ."] if warns else []},
            "reject_H0": reject,
            "conclusion": (
                f"{'Bác bỏ H0' if reject else 'Chưa đủ cơ sở bác bỏ H0'} tại α={alpha} "
                f"(χ²({dof})={chi2:.3f}, p={p_val:.4g}, Cramér's V={cramers_v:.3f} — {_magnitude_r(cramers_v)})."
            ),
            "significance_explanation": significance_note,
        }

    if not groups or len(groups) == 0:
        raise ValueError("Cần cung cấp dữ liệu nhóm cho kiểm định giả thuyết.")

    if test_type == "paired_t":
        if len(groups) != 2:
            raise ValueError("Paired Samples t-test yêu cầu đúng 2 dãy ghép cặp.")
        s1 = pd.to_numeric(pd.Series(groups[0]), errors="coerce").replace([np.inf, -np.inf], np.nan).to_numpy(dtype=float)
        s2 = pd.to_numeric(pd.Series(groups[1]), errors="coerce").replace([np.inf, -np.inf], np.nan).to_numpy(dtype=float)
        if len(s1) != len(s2):
            raise ValueError("Paired Samples t-test yêu cầu hai dãy ban đầu có cùng độ dài để không sai lệch cặp.")
        pair_mask = np.isfinite(s1) & np.isfinite(s2)
        g1, g2 = s1[pair_mask], s2[pair_mask]
        if len(g1) < 2:
            raise ValueError("Paired Samples t-test yêu cầu ít nhất 2 cặp quan sát hợp lệ cùng lúc.")
        diffs = g1 - g2
        sd_d = float(np.std(diffs, ddof=1))
        if sd_d <= 1e-12:
            raise ValueError("Sai khác giữa hai mẫu ghép cặp có phương sai bằng 0 — không thể chạy Paired t-test.")
        assump = check_test_assumptions([diffs], paired=True, alpha=alpha)
        t_stat, p_val = stats.ttest_rel(g1, g2)
        n = len(diffs)
        se_d = sd_d / math.sqrt(n)
        t_crit = float(stats.t.ppf(1.0 - alpha / 2.0, df=n - 1))
        mean_d = float(np.mean(diffs))
        ci_diff = (mean_d - t_crit * se_d, mean_d + t_crit * se_d)
        cohen_dz = mean_d / sd_d
        hedges_gz = cohen_dz * (1.0 - 3.0 / max(1.0, 4.0 * (n - 1) - 1.0))
        reject = bool(p_val < alpha)
        return {
            "test_type": "paired_t",
            "test_name": "Paired Samples t-test",
            "H0": "Trung bình sai khác giữa hai điều kiện ghép cặp bằng 0 (μ_diff = 0).",
            "H1": "Trung bình sai khác giữa hai điều kiện ghép cặp khác 0 (μ_diff ≠ 0).",
            "statistic_name": "t",
            "statistic": float(t_stat),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": n - 1,
            "confidence_interval": ci_diff,
            "effect_size_name": "Cohen's d_z / Hedges' g_z",
            "effect_size_value": float(cohen_dz),
            "hedges_g": float(hedges_gz),
            "effect_size_magnitude": _magnitude_cohen_d(cohen_dz),
            "assumptions": {"passed": assump.passed, "warnings": list(assump.warnings), "recommendations": list(assump.recommendations)},
            "reject_H0": reject,
            "conclusion": (
                f"{'Bác bỏ H0' if reject else 'Chưa đủ cơ sở bác bỏ H0'} (t({n-1})={t_stat:.3f}, p={p_val:.4g}, "
                f"Cohen's d_z={cohen_dz:.3f}, Hedges' g={hedges_gz:.3f})."
            ),
            "significance_explanation": significance_note,
        }

    clean_groups = [_clean_array(g) for g in groups]

    if test_type == "shapiro_wilk":
        g0 = clean_groups[0]
        if len(g0) < 3 or len(g0) > 5000:
            raise ValueError("Shapiro–Wilk chỉ hợp lệ khi 3 <= n <= 5000.")
        if float(np.std(g0)) <= 1e-12:
            raise ValueError("Mẫu có phương sai bằng 0 — không thể chạy Shapiro–Wilk.")
        stat_v, p_val = stats.shapiro(g0)
        reject = bool(p_val < alpha)
        return {
            "test_type": "shapiro_wilk",
            "test_name": "Shapiro–Wilk Normality Test",
            "H0": "Mẫu dữ liệu tuân theo phân bố chuẩn (Normal Distribution).",
            "H1": "Mẫu dữ liệu không tuân theo phân bố chuẩn.",
            "statistic_name": "W",
            "statistic": float(stat_v),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": len(g0),
            "confidence_interval": None,
            "effect_size_name": "1 - W (Độ lệch chuẩn hóa)",
            "effect_size_value": float(1.0 - stat_v),
            "effect_size_magnitude": "Đánh giá độ khớp đường thẳng Q-Q",
            "assumptions": {"passed": True, "warnings": ["Shapiro–Wilk rất nhạy với sai lệch nhỏ khi n lớn (>500)."], "recommendations": []},
            "reject_H0": reject,
            "conclusion": f"{'Bác bỏ H0 — Không chuẩn' if reject else 'Chưa bác bỏ H0 — Phù hợp phân bố chuẩn'} (W={stat_v:.4f}, p={p_val:.4g}).",
            "significance_explanation": significance_note,
        }

    if test_type == "levene":
        if len(clean_groups) < 2 or any(len(g) < 2 for g in clean_groups):
            raise ValueError("Levene's Test yêu cầu ít nhất 2 nhóm với mỗi nhóm >= 2 mẫu.")
        stat_v, p_val = stats.levene(*clean_groups, center="median")
        df1 = len(clean_groups) - 1
        df2 = sum(len(g) for g in clean_groups) - len(clean_groups)
        reject = bool(p_val < alpha)
        return {
            "test_type": "levene",
            "test_name": "Levene's Test (Brown–Forsythe Homogeneity of Variance)",
            "H0": "Phương sai của các nhóm bằng nhau (đồng nhất phương sai).",
            "H1": "Có ít nhất một nhóm khác phương sai so với các nhóm còn lại.",
            "statistic_name": "W (Levene F)",
            "statistic": float(stat_v),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": (df1, df2),
            "confidence_interval": None,
            "effect_size_name": "Variance Ratio (Max/Min)",
            "effect_size_value": float(max(np.var(g, ddof=1) for g in clean_groups) / max(1e-12, min(np.var(g, ddof=1) for g in clean_groups))),
            "effect_size_magnitude": "Tỷ số phương sai giữa nhóm lớn nhất và nhỏ nhất",
            "assumptions": {"passed": True, "warnings": [], "recommendations": ["Nếu p < α, hãy dùng Welch's t-test hoặc Welch's ANOVA."] if reject else []},
            "reject_H0": reject,
            "conclusion": f"{'Bác bỏ H0 — Phương sai không đồng nhất' if reject else 'Chưa bác bỏ H0 — Phương sai đồng nhất'} (F({df1},{df2})={stat_v:.4f}, p={p_val:.4g}).",
            "significance_explanation": significance_note,
        }

    if test_type == "independent_t":
        if len(clean_groups) != 2 or any(len(g) < 2 for g in clean_groups):
            raise ValueError("Independent Samples t-test yêu cầu đúng 2 nhóm với >= 2 quan sát mỗi nhóm.")
        g1, g2 = clean_groups
        assump = check_test_assumptions(clean_groups, paired=False, alpha=alpha)
        lev_p = assump.details.get("levene_p_value", 1.0)
        equal_var = math.isnan(lev_p) or (lev_p >= alpha)
        n1, n2 = len(g1), len(g2)
        v1, v2 = float(np.var(g1, ddof=1)), float(np.var(g2, ddof=1))
        if v1 <= 1e-12 and v2 <= 1e-12:
            raise ValueError("Cả hai nhóm đều có phương sai bằng 0 — không thể chạy Independent t-test hợp lệ.")
        t_stat, p_val = stats.ttest_ind(g1, g2, equal_var=equal_var)
        diff = float(np.mean(g1) - np.mean(g2))
        if equal_var:
            df_val: float = float(n1 + n2 - 2)
            sp = math.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / max(1.0, df_val))
            se_diff = sp * math.sqrt(1.0 / n1 + 1.0 / n2)
        else:
            se_diff = math.sqrt(v1 / n1 + v2 / n2)
            num_df = (v1 / n1 + v2 / n2) ** 2
            den_df = ((v1 / n1) ** 2) / (n1 - 1) + ((v2 / n2) ** 2) / (n2 - 1)
            df_val = num_df / max(1e-12, den_df)
            sp = math.sqrt((v1 + v2) / 2.0)

        t_crit = float(stats.t.ppf(1.0 - alpha / 2.0, df=df_val))
        ci_diff = (diff - t_crit * se_diff, diff + t_crit * se_diff)
        cohen_d = diff / sp if sp > 1e-12 else 0.0
        j_corr = 1.0 - (3.0 / max(1.0, 4.0 * (n1 + n2 - 2) - 1.0))
        hedges_g = cohen_d * j_corr
        reject = bool(p_val < alpha)
        return {
            "test_type": "independent_t",
            "test_name": "Independent Samples t-test" + ("" if equal_var else " (Welch)"),
            "H0": "Trung bình tổng thể của hai nhóm bằng nhau (μ₁ = μ₂).",
            "H1": "Trung bình tổng thể của hai nhóm khác nhau (μ₁ ≠ μ₂).",
            "statistic_name": "t",
            "statistic": float(t_stat),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": round(df_val, 2),
            "confidence_interval": ci_diff,
            "effect_size_name": "Cohen's d / Hedges' g",
            "effect_size_value": float(cohen_d),
            "hedges_g": float(hedges_g),
            "effect_size_magnitude": _magnitude_cohen_d(cohen_d),
            "assumptions": {"passed": assump.passed, "warnings": list(assump.warnings), "recommendations": list(assump.recommendations)},
            "reject_H0": reject,
            "conclusion": (
                f"{'Bác bỏ H0' if reject else 'Chưa đủ cơ sở bác bỏ H0'} (t({df_val:.1f})={t_stat:.3f}, p={p_val:.4g}, "
                f"Cohen's d={cohen_d:.3f}, Hedges' g={hedges_g:.3f} — {_magnitude_cohen_d(cohen_d)})."
            ),
            "significance_explanation": significance_note,
        }

    if test_type == "one_way_anova":
        if len(clean_groups) < 2 or any(len(g) < 2 for g in clean_groups):
            raise ValueError("One-way ANOVA yêu cầu ít nhất 2 nhóm với >= 2 mẫu mỗi nhóm.")
        assump = check_test_assumptions(clean_groups, paired=False, alpha=alpha)
        f_stat, p_val = stats.f_oneway(*clean_groups)
        k = len(clean_groups)
        n_tot = sum(len(g) for g in clean_groups)
        all_vals = np.concatenate(clean_groups)
        grand_mean = float(np.mean(all_vals))
        ss_between = float(sum(len(g) * (np.mean(g) - grand_mean) ** 2 for g in clean_groups))
        ss_within = float(sum(np.sum((g - np.mean(g)) ** 2) for g in clean_groups))
        ss_total = ss_between + ss_within
        eta2 = ss_between / ss_total if ss_total > 0 else 0.0
        partial_eta2 = ss_between / (ss_between + ss_within) if (ss_between + ss_within) > 0 else 0.0
        reject = bool(p_val < alpha)
        return {
            "test_type": "one_way_anova",
            "test_name": "One-way ANOVA",
            "H0": "Trung bình của mọi nhóm đều bằng nhau (μ₁ = μ₂ = ... = μ_k).",
            "H1": "Có ít nhất một cặp nhóm có trung bình khác nhau.",
            "statistic_name": "F",
            "statistic": float(f_stat),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": (k - 1, n_tot - k),
            "confidence_interval": None,
            "effect_size_name": "Eta-squared (η²) / Partial η²",
            "effect_size_value": float(eta2),
            "partial_eta_squared": float(partial_eta2),
            "effect_size_magnitude": _magnitude_eta_sq(eta2),
            "assumptions": {"passed": assump.passed, "warnings": list(assump.warnings), "recommendations": list(assump.recommendations)},
            "reject_H0": reject,
            "conclusion": f"{'Bác bỏ H0' if reject else 'Chưa đủ cơ sở bác bỏ H0'} (F({k-1},{n_tot-k})={f_stat:.3f}, p={p_val:.4g}, η²={eta2:.4f} — {_magnitude_eta_sq(eta2)}).",
            "significance_explanation": significance_note,
        }

    if test_type == "welch_anova":
        if len(clean_groups) < 2 or any(len(g) < 2 for g in clean_groups):
            raise ValueError("Welch's ANOVA yêu cầu ít nhất 2 nhóm với >= 2 mẫu mỗi nhóm.")
        assump = check_test_assumptions(clean_groups, paired=False, alpha=alpha)
        f_w, p_val, df1, df2, eta2 = _welch_anova_arrays(clean_groups)
        reject = bool(p_val < alpha)
        return {
            "test_type": "welch_anova",
            "test_name": "Welch's ANOVA (Robust to Unequal Variances)",
            "H0": "Trung bình của mọi nhóm đều bằng nhau (không giả định phương sai bằng nhau).",
            "H1": "Có ít nhất một nhóm khác trung bình so với nhóm còn lại.",
            "statistic_name": "F (Welch)",
            "statistic": f_w,
            "p_value": p_val,
            "alpha": alpha,
            "df": (int(df1), round(df2, 2)),
            "confidence_interval": None,
            "effect_size_name": "Eta-squared (η²) / Partial η²",
            "effect_size_value": eta2,
            "partial_eta_squared": eta2,
            "effect_size_magnitude": _magnitude_eta_sq(eta2),
            "assumptions": {"passed": assump.passed, "warnings": list(assump.warnings), "recommendations": list(assump.recommendations)},
            "reject_H0": reject,
            "conclusion": f"{'Bác bỏ H0' if reject else 'Chưa đủ cơ sở bác bỏ H0'} (Welch F({int(df1)},{df2:.1f})={f_w:.3f}, p={p_val:.4g}, η²={eta2:.4f}).",
            "significance_explanation": significance_note,
        }

    if test_type == "mann_whitney_u":
        if len(clean_groups) != 2 or any(len(g) < 1 for g in clean_groups):
            raise ValueError("Mann–Whitney U Test yêu cầu đúng 2 nhóm không rỗng.")
        g1, g2 = clean_groups
        u_stat, p_val = stats.mannwhitneyu(g1, g2, alternative="two-sided")
        n1, n2 = len(g1), len(g2)
        # Rank-biserial correlation: r_rb = 2*U/(n1*n2) - 1 (chiều g1 > g2)
        rank_biserial = float((2.0 * u_stat) / (n1 * n2) - 1.0)
        reject = bool(p_val < alpha)
        return {
            "test_type": "mann_whitney_u",
            "test_name": "Mann–Whitney U Test (Phi tham số)",
            "H0": "Hai nhóm có phân bố đồng nhất (xác suất P(X₁ > X₂) = 0.5).",
            "H1": "Một nhóm có xu hướng mang giá trị lớn hơn nhóm kia.",
            "statistic_name": "U",
            "statistic": float(u_stat),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": None,
            "confidence_interval": None,
            "effect_size_name": "Rank-Biserial Correlation (r_rb)",
            "effect_size_value": rank_biserial,
            "effect_size_magnitude": _magnitude_r(rank_biserial),
            "assumptions": {"passed": True, "warnings": ["Kiểm định phi tham số không yêu cầu phân bố chuẩn; vẫn yêu cầu tính độc lập."], "recommendations": []},
            "reject_H0": reject,
            "conclusion": f"{'Bác bỏ H0' if reject else 'Chưa đủ cơ sở bác bỏ H0'} (U={u_stat:.1f}, p={p_val:.4g}, r_rb={rank_biserial:.3f}).",
            "significance_explanation": significance_note,
        }

    if test_type == "kruskal_wallis":
        if len(clean_groups) < 2 or any(len(g) < 1 for g in clean_groups):
            raise ValueError("Kruskal–Wallis Test yêu cầu ít nhất 2 nhóm không rỗng.")
        h_stat, p_val = stats.kruskal(*clean_groups)
        k = len(clean_groups)
        n_tot = sum(len(g) for g in clean_groups)
        eps2 = float(max(0.0, (h_stat - k + 1.0) / max(1, n_tot - k)))
        reject = bool(p_val < alpha)
        return {
            "test_type": "kruskal_wallis",
            "test_name": "Kruskal–Wallis H Test (Phi tham số)",
            "H0": "Trung vị thứ bậc của các nhóm bằng nhau.",
            "H1": "Có ít nhất một nhóm khác biệt vị trí thứ bậc so với nhóm khác.",
            "statistic_name": "H",
            "statistic": float(h_stat),
            "p_value": float(p_val),
            "alpha": alpha,
            "df": k - 1,
            "confidence_interval": None,
            "effect_size_name": "Epsilon-squared (ε² / η²_H)",
            "effect_size_value": eps2,
            "effect_size_magnitude": _magnitude_eta_sq(eps2),
            "assumptions": {"passed": True, "warnings": ["Kiểm định phi tham số không yêu cầu phân bố chuẩn; vẫn yêu cầu độc lập giữa các nhóm."], "recommendations": []},
            "reject_H0": reject,
            "conclusion": f"{'Bác bỏ H0' if reject else 'Chưa đủ cơ sở bác bỏ H0'} (H({k-1})={h_stat:.3f}, p={p_val:.4g}, ε²={eps2:.4f}).",
            "significance_explanation": significance_note,
        }

    raise ValueError(f"Phép kiểm định chưa hỗ trợ: {test_type!r}")


def _fisher_ci(r: float, n: int, z_crit: float = 1.959964) -> tuple[float, float]:
    if n <= 3 or abs(r) >= 0.999999:
        return (float(r), float(r))
    z = 0.5 * math.log((1.0 + r) / (1.0 - r))
    se = 1.0 / math.sqrt(n - 3)
    return (float(math.tanh(z - z_crit * se)), float(math.tanh(z + z_crit * se)))


def compute_advanced_correlation(
    df: pd.DataFrame,
    col_x: str,
    col_y: str,
    control_cols: list[str] | None = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Tính Pearson, Spearman, Kendall tau-b, Partial Correlation và CI 95% kèm cảnh báo nhân quả."""
    cols = [col_x, col_y, *(control_cols or [])]
    sub = df[cols].apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    n = len(sub)
    if n < 4 or sub[col_x].nunique() < 2 or sub[col_y].nunique() < 2:
        return {"valid": False, "reason": "Không đủ cặp quan sát hợp lệ có biến thiên (>3 mẫu).", "n": n}

    x = sub[col_x].to_numpy(dtype=float)
    y = sub[col_y].to_numpy(dtype=float)
    r_p, p_p = stats.pearsonr(x, y)
    r_s, p_s = stats.spearmanr(x, y)
    tau_k, p_k = stats.kendalltau(x, y)

    out: dict[str, Any] = {
        "valid": True,
        "n": n,
        "pearson_r": float(r_p),
        "pearson_p": float(p_p),
        "pearson_ci95": _fisher_ci(float(r_p), n),
        "spearman_rho": float(r_s),
        "spearman_p": float(p_s),
        "spearman_ci95": _fisher_ci(float(r_s), n),
        "kendall_tau": float(tau_k),
        "kendall_p": float(p_k),
        "effect_size_label": _magnitude_r(float(r_p)),
        "partial_r": None,
        "partial_p": None,
        "control_cols": control_cols or [],
        "causation_warning": "Tương quan (Pearson/Spearman/Kendall/Partial) CHỈ đo mức liên kết thống kê, KHÔNG đồng nghĩa quan hệ nhân quả.",
    }

    ctrls = [c for c in (control_cols or []) if c not in {col_x, col_y}]
    if ctrls:
        if n <= len(ctrls) + 4:
            out["partial_note"] = "Không đủ bậc tự do để tính tương quan riêng phần."
        else:
            Z = np.column_stack([np.ones(n), sub[ctrls].to_numpy(dtype=float)])
            rank_z = int(np.linalg.matrix_rank(Z))
            beta_x, _, _, _ = np.linalg.lstsq(Z, x, rcond=None)
            beta_y, _, _, _ = np.linalg.lstsq(Z, y, rcond=None)
            res_x = x - Z @ beta_x
            res_y = y - Z @ beta_y
            if np.std(res_x) > 1e-12 and np.std(res_y) > 1e-12:
                r_part, _ = stats.pearsonr(res_x, res_y)
                df_part = max(1, n - 2 - max(0, rank_z - 1))
                t_part = float(r_part) * math.sqrt(df_part / max(1e-12, 1.0 - float(r_part) ** 2))
                p_part = float(2.0 * stats.t.sf(abs(t_part), df=df_part))
                out["partial_r"] = float(r_part)
                out["partial_p"] = p_part
                out["partial_ci95"] = _fisher_ci(float(r_part), n - len(ctrls))
                if rank_z < Z.shape[1]:
                    out["partial_note"] = "Phát hiện đa cộng tuyến giữa các biến kiểm soát (ma trận suy biến); đã xử lý qua OLS giả nghịch đảo."
            else:
                out["partial_note"] = "Biến kiểm soát giải thích hết phương sai của X hoặc Y (dư lượng bằng 0)."
    return out


def compute_pairwise_advanced_correlations_fdr(
    df: pd.DataFrame,
    feature_cols: list[str],
    method: str = "kendall",
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Tính tương quan từng cặp (pearson / spearman / kendall) kèm BH-FDR q-value."""
    clean = df[feature_cols].apply(pd.to_numeric, errors="coerce")
    fn_map = {"pearson": stats.pearsonr, "spearman": stats.spearmanr, "kendall": stats.kendalltau}
    if method not in fn_map:
        raise ValueError(f"Phương pháp không hợp lệ: {method!r}")
    fn = fn_map[method]

    rows: list[dict[str, Any]] = []
    for a, b in combinations(feature_cols, 2):
        pair = clean[[a, b]].replace([np.inf, -np.inf], np.nan).dropna()
        n = int(len(pair))
        if n < 4 or pair[a].nunique() < 2 or pair[b].nunique() < 2:
            continue
        val, p_val = fn(pair[a].to_numpy(), pair[b].to_numpy())
        v_f = float(val)
        ci_lo, ci_hi = _fisher_ci(v_f, n)
        rows.append(
            {
                "feature_a": a,
                "feature_b": b,
                "method": method,
                "n": n,
                "correlation": v_f,
                "abs_correlation": abs(v_f),
                "effect_size": _magnitude_r(v_f),
                "ci_95_low": ci_lo,
                "ci_95_high": ci_hi,
                "p_value": float(p_val),
            }
        )
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    reject, adj_p, _, _ = multipletests(out["p_value"].to_numpy(), alpha=alpha, method="fdr_bh")
    out["adjusted_p_value_fdr_bh"] = adj_p
    out["significant_fdr_bh"] = reject
    out["note"] = "Chỉ phản ánh mức liên kết; tương quan không suy ra nhân quả."
    return out.sort_values("abs_correlation", ascending=False).reset_index(drop=True)
