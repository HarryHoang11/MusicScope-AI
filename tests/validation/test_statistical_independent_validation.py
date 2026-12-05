"""Kiểm toán Toán học & Thống kê Độc lập Phase 8 (Reference Implementations từ First Principles)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.services.advanced_statistics import (
    DESCRIPTIVE_METRIC_DOCS,
    check_test_assumptions,
    compute_advanced_correlation,
    compute_comprehensive_descriptive_stats,
    compute_confidence_intervals,
    compute_pairwise_advanced_correlations_fdr,
    run_hypothesis_test,
)


# ---------------------------------------------------------------------------
# Pure first-principles independent mathematical reference helpers
# (KHÔNG gọi bất kỳ hàm nào từ src.services.advanced_statistics)
# ---------------------------------------------------------------------------

def ref_descriptive_first_principles(vals: list[float]) -> dict[str, float]:
    n = len(vals)
    s = sorted(vals)
    mean = sum(s) / n
    mid = n // 2
    median = s[mid] if n % 2 == 1 else (s[mid - 1] + s[mid]) / 2.0
    ss = sum((x - mean) ** 2 for x in s)
    pop_var = ss / n
    samp_var = ss / (n - 1) if n > 1 else 0.0
    samp_sd = math.sqrt(samp_var)
    pop_sd = math.sqrt(pop_var)

    # Linear interpolation percentile matching NumPy default
    def _pct(p: float) -> float:
        idx = (p / 100.0) * (n - 1)
        lo = int(math.floor(idx))
        hi = int(math.ceil(idx))
        frac = idx - lo
        return s[lo] * (1.0 - frac) + s[hi] * frac

    q25 = _pct(25.0)
    q75 = _pct(75.0)
    # Fisher-Pearson adjusted skewness G1 and excess kurtosis G2 (bias=False)
    m2 = ss / n
    m3 = sum((x - mean) ** 3 for x in s) / n
    m4 = sum((x - mean) ** 4 for x in s) / n
    g1 = (math.sqrt(n * (n - 1)) / (n - 2)) * (m3 / (m2 ** 1.5)) if n > 2 and m2 > 0 else 0.0
    g2 = ((n - 1) / ((n - 2) * (n - 3))) * ((n + 1) * (m4 / (m2 ** 2) - 3.0) + 6.0) if n > 3 and m2 > 0 else 0.0
    cv_pct = 100.0 * samp_sd / abs(mean) if abs(mean) > 1e-12 else float("nan")
    return {
        "mean": mean,
        "median": median,
        "sample_var": samp_var,
        "pop_var": pop_var,
        "sample_sd": samp_sd,
        "pop_sd": pop_sd,
        "min": s[0],
        "max": s[-1],
        "range": s[-1] - s[0],
        "q25": q25,
        "q75": q75,
        "iqr": q75 - q25,
        "skewness_g1": g1,
        "kurtosis_g2": g2,
        "cv_pct": cv_pct,
    }


def ref_bh_fdr(p_values: list[float]) -> list[float]:
    """Định lý Benjamini–Hochberg 1995 từ nguyên lý gốc với monotone step-up."""
    m = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda kv: kv[1])
    raw_adj = [0.0] * m
    prev = 1.0
    for rank_idx in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_idx]
        rank = rank_idx + 1
        candidate = min(prev, min(1.0, (m / rank) * p))
        prev = candidate
        raw_adj[orig_idx] = max(0.0, min(1.0, candidate))
    return raw_adj


def ref_kendall_tau_b(x: np.ndarray, y: np.ndarray) -> float:
    """Tính độc lập Kendall tau-b đếm cặp thuận/nghịch và hiệu chỉnh đồng hạng."""
    n = len(x)
    c = d = tx = ty = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[i] - x[j]
            dy = y[i] - y[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tx += 1
            elif dy == 0:
                ty += 1
            elif dx * dy > 0:
                c += 1
            else:
                d += 1
    denom = math.sqrt((c + d + tx) * (c + d + ty))
    return (c - d) / denom if denom > 0 else 0.0


def ref_partial_corr_projection(x: np.ndarray, y: np.ndarray, Z: np.ndarray) -> float:
    """Phép chiếu trực giao OLS bằng ma trận phần dư M = I - Z_aug (Z_aug^T Z_aug)^+ Z_aug^T."""
    Z_aug = np.column_stack([np.ones(len(x)), Z])
    P = Z_aug @ np.linalg.pinv(Z_aug)
    rx = x - P @ x
    ry = y - P @ y
    denom = float(np.linalg.norm(rx) * np.linalg.norm(ry))
    return float((rx @ ry) / denom) if denom > 1e-12 else float("nan")


# ---------------------------------------------------------------------------
# A1. Descriptive Statistics Validation
# ---------------------------------------------------------------------------

def test_a1_descriptive_hand_calc_and_conventions() -> None:
    assert len(DESCRIPTIVE_METRIC_DOCS) == 13
    hand = [1.0, 2.0, 3.0, 4.0, 5.0]
    ref = ref_descriptive_first_principles(hand)
    assert ref["pop_var"] == pytest.approx(2.0)
    assert ref["sample_var"] == pytest.approx(2.5)
    assert ref["pop_sd"] == pytest.approx(math.sqrt(2.0))
    assert ref["sample_sd"] == pytest.approx(math.sqrt(2.5))

    df_miss = pd.DataFrame({"x_miss": [1.0, np.nan, 2.0, np.inf, 3.0, 4.0, 5.0], "empty": [np.nan] * 7})
    out_miss = compute_comprehensive_descriptive_stats(df_miss, ["x_miss", "empty"])
    assert len(out_miss) == 1
    assert int(out_miss.iloc[0]["count"]) == 5 and int(out_miss.iloc[0]["missing_count"]) == 2
    df_clean = pd.DataFrame(
        {
            "x": hand,
            "zero_mean": [-2.0, -1.0, 0.0, 1.0, 2.0],
            "const": [4.0, 4.0, 4.0, 4.0, 4.0],
        }
    )
    out = compute_comprehensive_descriptive_stats(df_clean, ["x", "zero_mean", "const"])
    r_x = out[out["feature"] == "x"].iloc[0]
    assert r_x["mean"] == pytest.approx(ref["mean"])
    assert r_x["median"] == pytest.approx(ref["median"])
    # Xác minh quy ước module dùng sample variance (ddof=1) chứ KHÔNG dùng population variance (ddof=0)
    assert r_x["variance"] == pytest.approx(ref["sample_var"])
    assert r_x["std"] == pytest.approx(ref["sample_sd"])
    assert r_x["range"] == pytest.approx(4.0)
    assert r_x["q25"] == pytest.approx(ref["q25"])
    assert r_x["q75"] == pytest.approx(ref["q75"])
    assert r_x["iqr"] == pytest.approx(ref["iqr"])
    assert r_x["skewness"] == pytest.approx(ref["skewness_g1"], abs=1e-9)
    assert r_x["kurtosis"] == pytest.approx(ref["kurtosis_g2"], abs=1e-9)
    assert r_x["cv_pct"] == pytest.approx(ref["cv_pct"], rel=1e-9)

    # Skewed sample kiểm chứng chính xác Fisher G1 và excess G2 không trùng normal
    skew_vals = [1.0, 1.0, 2.0, 3.0, 5.0, 8.0, 20.0]
    ref_sk = ref_descriptive_first_principles(skew_vals)
    out_sk = compute_comprehensive_descriptive_stats(pd.DataFrame({"s": skew_vals}), ["s"]).iloc[0]
    assert out_sk["skewness"] == pytest.approx(ref_sk["skewness_g1"], rel=1e-7)
    assert out_sk["kurtosis"] == pytest.approx(ref_sk["kurtosis_g2"], rel=1e-7)

    # Zero mean -> CV phải là NaN tránh chia 0; Constant variance -> std=0
    r_zm = out[out["feature"] == "zero_mean"].iloc[0]
    assert math.isnan(r_zm["cv_pct"])
    r_c = out[out["feature"] == "const"].iloc[0]
    assert r_c["variance"] == 0.0 and r_c["std"] == 0.0 and r_c["iqr"] == 0.0

    # Empty / all-NaN columns trả DataFrame rỗng an toàn
    df_empty = pd.DataFrame({"all_nan": [np.nan, np.inf, -np.inf]})
    assert compute_comprehensive_descriptive_stats(df_empty, ["all_nan"]).empty


# ---------------------------------------------------------------------------
# A2. Confidence Intervals Validation
# ---------------------------------------------------------------------------

def test_a2_confidence_intervals_student_t_and_bootstrap_reproducibility() -> None:
    vals = [10.0, 12.0, 14.0, 16.0, 18.0, np.nan]
    clean = np.array([10.0, 12.0, 14.0, 16.0, 18.0])
    se_ref = float(np.std(clean, ddof=1) / math.sqrt(len(clean)))

    ci_t = compute_confidence_intervals(vals, levels=(0.90, 0.95, 0.99), method="student_t")
    assert ci_t["valid"] is True and ci_t["n"] == 5
    assert ci_t["std_error"] == pytest.approx(se_ref)
    for lvl, row in zip((0.90, 0.95, 0.99), ci_t["intervals"]):
        t_crit = float(stats.t.ppf(1.0 - (1.0 - lvl) / 2.0, df=4))
        assert row["ci_low"] == pytest.approx(14.0 - t_crit * se_ref)
        assert row["ci_high"] == pytest.approx(14.0 + t_crit * se_ref)

    # Bootstrap reproducibility cùng seed phải khớp chính xác 100%, khác seed phải khác (hoặc gần nhau)
    ci_b1 = compute_confidence_intervals(clean, method="bootstrap", n_bootstrap=500, random_state=99)
    ci_b2 = compute_confidence_intervals(clean, method="bootstrap", n_bootstrap=500, random_state=99)
    assert "Bootstrap Percentile" in ci_b1["method_used"]
    assert "BCa" not in ci_b1["method_used"]  # Không gọi sai tên BCa
    assert ci_b1["intervals"] == ci_b2["intervals"]

    # Degenerate / n<2 / zero variance
    assert compute_confidence_intervals([np.nan, 5.0])["valid"] is False
    assert compute_confidence_intervals([3.0, 3.0, 3.0])["valid"] is False


# ---------------------------------------------------------------------------
# A3 & A4. Hypothesis Tests & Effect Sizes Independent Verification
# ---------------------------------------------------------------------------

def test_a3_a4_hypothesis_tests_paired_alignment_effect_direction_and_assumptions() -> None:
    # 1. Kiểm định hướng Effect Size: g1 > g2 -> Cohen's d > 0 và Rank-Biserial > 0
    g1 = np.array([10.0, 11.0, 12.0, 13.0, 14.0, 15.0])
    g2 = np.array([2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
    t_pos = run_hypothesis_test("independent_t", groups=[g1, g2])
    mw_pos = run_hypothesis_test("mann_whitney_u", groups=[g1, g2])
    assert t_pos["effect_size_value"] > 0 and mw_pos["effect_size_value"] > 0

    t_neg = run_hypothesis_test("independent_t", groups=[g2, g1])
    mw_neg = run_hypothesis_test("mann_whitney_u", groups=[g2, g1])
    assert t_neg["effect_size_value"] == pytest.approx(-t_pos["effect_size_value"])
    assert mw_neg["effect_size_value"] == pytest.approx(-mw_pos["effect_size_value"])

    # 2. Paired t-test: PHẢI bảo toàn căn chỉnh cặp khi có NaN ở vị trí khác nhau
    #    Nếu p1=[10, nan, 30, 40, 50] và p2=[9, 19, nan, 39, 49], các cặp hợp lệ CHỈ là:
    #    (10, 9), (40, 39), (50, 49) -> chênh lệch đều bằng +1.0!
    #    Nếu lọc NaN độc lập từng mảng sẽ bị lệch cặp thành (30, 19) -> sai nghiêm trọng!
    p1 = np.array([10.0, np.nan, 30.0, 40.0, 50.0])
    p2 = np.array([9.0, 19.0, np.nan, 39.0, 49.0])
    with pytest.raises(ValueError):
        run_hypothesis_test("paired_t", groups=[np.array([1.0, 2.0]), np.array([1.0, 2.0, 3.0])])
    # Kiểm chứng đồng thời pairwise filtering đúng với cặp có std khác 0:
    p1_b = np.array([10.0, np.nan, 30.0, 42.0, 53.0])
    p2_b = np.array([9.0, 999.0, np.nan, 39.0, 49.0])
    # Các cặp chung không-NaN thực sự là (10,9), (42,39), (53,49) -> diffs = [1, 3, 4], n=3, df=2
    pt_res = run_hypothesis_test("paired_t", groups=[p1_b, p2_b])
    t_ref, p_ref = stats.ttest_rel([10.0, 42.0, 53.0], [9.0, 39.0, 49.0])
    assert pt_res["df"] == 2
    assert pt_res["statistic"] == pytest.approx(float(t_ref))
    assert pt_res["p_value"] == pytest.approx(float(p_ref))

    # 3. Welch's ANOVA & One-Way ANOVA independent math check
    a1 = np.array([10.0, 12.0, 11.0, 13.0, 9.0, 11.0])
    a2 = np.array([20.0, 25.0, 15.0, 30.0, 12.0, 28.0])
    a3 = np.array([5.0, 6.0, 4.0, 5.5, 4.5, 5.0])
    aov = run_hypothesis_test("one_way_anova", groups=[a1, a2, a3])
    waov = run_hypothesis_test("welch_anova", groups=[a1, a2, a3])
    f_scipy, p_scipy = stats.f_oneway(a1, a2, a3)
    assert aov["statistic"] == pytest.approx(float(f_scipy))
    assert aov["p_value"] == pytest.approx(float(p_scipy))
    assert waov["df"][0] == 2
    # Kiểm tra Hedges' g small-sample bias correction nhỏ hơn |Cohen's d|
    assert abs(t_pos["hedges_g"]) < abs(t_pos["effect_size_value"])

    # 4. Chi-square expected frequency warning & Cramér's V verification
    ct_sparse = np.array([[1, 2], [2, 1]])
    chi_warn = run_hypothesis_test("chi_square", contingency_table=ct_sparse)
    assert not chi_warn["assumptions"]["passed"]
    assert len(chi_warn["assumptions"]["warnings"]) >= 1

    ct_ok = np.array([[40, 10], [15, 35]])
    chi_ok = run_hypothesis_test("chi_square", contingency_table=ct_ok)
    chi2_ref, p_chi_ref, dof_ref, _ = stats.chi2_contingency(ct_ok)
    v_ref = math.sqrt(chi2_ref / np.sum(ct_ok))
    assert chi_ok["statistic"] == pytest.approx(float(chi2_ref))
    assert chi_ok["effect_size_value"] == pytest.approx(v_ref)

    # 5. Kruskal–Wallis H & Epsilon-squared
    kw_res = run_hypothesis_test("kruskal_wallis", groups=[a1, a2, a3])
    h_ref, p_kw_ref = stats.kruskal(a1, a2, a3)
    assert kw_res["statistic"] == pytest.approx(float(h_ref))
    assert kw_res["p_value"] == pytest.approx(float(p_kw_ref))
    assert 0.0 <= kw_res["effect_size_value"] <= 1.0

    # 6. Zero variance identical groups không được trả về NaN âm thầm ở independent_t
    with pytest.raises(ValueError):
        run_hypothesis_test("independent_t", groups=[np.array([5.0, 5.0, 5.0]), np.array([5.0, 5.0, 5.0])])


# ---------------------------------------------------------------------------
# A5 & A6. Correlation, Partial Residualization & BH-FDR Verification
# ---------------------------------------------------------------------------

def test_a5_a6_correlations_partial_and_bh_fdr_exactness() -> None:
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])
    y_pos = 2.0 * x + 1.0
    y_neg = -3.0 * x + 5.0
    df_perf = pd.DataFrame({"x": x, "y_pos": y_pos, "y_neg": y_neg})
    res_p = compute_advanced_correlation(df_perf, "x", "y_pos")
    res_n = compute_advanced_correlation(df_perf, "x", "y_neg")
    assert res_p["pearson_r"] == pytest.approx(1.0)
    assert res_n["pearson_r"] == pytest.approx(-1.0)
    assert res_p["kendall_tau"] == pytest.approx(ref_kendall_tau_b(x, y_pos))

    # Kiểm chứng độc lập Partial Correlation với projection matrix khi Z gây nhiễu và khi Z có collinearity
    rng = np.random.default_rng(2026)
    z1 = rng.normal(size=80)
    z2_dup = 2.0 * z1  # collinearity!
    u = 1.5 * z1 + rng.normal(scale=0.5, size=80)
    v = -0.8 * z1 + rng.normal(scale=0.5, size=80)
    df_mc = pd.DataFrame({"u": u, "v": v, "z1": z1, "z2": z2_dup})
    part_ok = compute_advanced_correlation(df_mc, "u", "v", control_cols=["z1"])
    assert part_ok["partial_r"] == pytest.approx(ref_partial_corr_projection(u, v, z1[:, None]), abs=1e-7)
    part_collinear = compute_advanced_correlation(df_mc, "u", "v", control_cols=["z1", "z2"])
    assert part_collinear["partial_r"] is not None
    assert "đa cộng tuyến" in part_collinear.get("partial_note", "").lower() or abs(part_collinear["partial_r"] - part_ok["partial_r"]) < 1e-6

    # Không đủ bậc tự do cho Partial Correlation -> phải giữ partial_r=None kèm cảnh báo rõ
    df_small = pd.DataFrame({"u": [1.0, 2.0, 3.0, 4.0, 5.0], "v": [2.0, 4.0, 1.0, 3.0, 5.0], "z1": [1.0, 0.0, 1.0, 0.0, 1.0], "z2": [0.0, 1.0, 0.0, 1.0, 0.0]})
    part_low_df = compute_advanced_correlation(df_small, "u", "v", control_cols=["z1", "z2"])
    assert part_low_df["partial_r"] is None and "partial_note" in part_low_df

    # Independent BH-FDR verification trên cả input có constant column & ties
    raw_df = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0], "b": [2.0, 4.0, 5.0, 8.0, 9.0, 13.0], "c": [6.0, 1.0, 5.0, 2.0, 4.0, 3.0], "const": [3.0] * 6})
    fdr_tbl = compute_pairwise_advanced_correlations_fdr(raw_df, ["a", "b", "c", "const"], method="kendall")
    assert "const" not in set(fdr_tbl["feature_a"]) and "const" not in set(fdr_tbl["feature_b"])
    expected_adj = ref_bh_fdr(fdr_tbl["p_value"].tolist())
    assert fdr_tbl["adjusted_p_value_fdr_bh"].tolist() == pytest.approx(expected_adj, abs=1e-12)
    assert ((fdr_tbl["adjusted_p_value_fdr_bh"] >= 0.0) & (fdr_tbl["adjusted_p_value_fdr_bh"] <= 1.0)).all()
