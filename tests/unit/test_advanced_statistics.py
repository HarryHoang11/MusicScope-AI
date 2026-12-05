"""Kiểm thử đơn vị cho Workstream A — Thống kê suy diễn nâng cao (src/services/advanced_statistics.py)."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from src.services.advanced_statistics import (
    DESCRIPTIVE_METRIC_DOCS,
    check_test_assumptions,
    compute_advanced_correlation,
    compute_comprehensive_descriptive_stats,
    compute_confidence_intervals,
    compute_pairwise_advanced_correlations_fdr,
    run_hypothesis_test,
)


def test_descriptive_stats_ground_truth_and_missing_handling() -> None:
    assert len(DESCRIPTIVE_METRIC_DOCS) == 13
    df = pd.DataFrame(
        {
            "metric_a": [10.0, 20.0, 30.0, 40.0, 50.0, np.nan, np.inf],
            "const_zero": [5.0, 5.0, 5.0, 5.0, 5.0, 5.0, 5.0],
        }
    )
    out = compute_comprehensive_descriptive_stats(df, ["metric_a", "const_zero"])
    row_a = out[out["feature"] == "metric_a"].iloc[0]
    assert int(row_a["count"]) == 5
    assert int(row_a["missing_count"]) == 2
    assert row_a["mean"] == pytest.approx(30.0)
    assert row_a["median"] == pytest.approx(30.0)
    assert row_a["range"] == pytest.approx(40.0)
    assert row_a["variance"] == pytest.approx(250.0)
    assert row_a["std"] == pytest.approx(math.sqrt(250.0))
    assert row_a["cv_pct"] == pytest.approx(100.0 * math.sqrt(250.0) / 30.0)

    row_c = out[out["feature"] == "const_zero"].iloc[0]
    assert row_c["std"] == 0.0
    assert row_c["range"] == 0.0


def test_confidence_intervals_and_edge_cases() -> None:
    too_small = compute_confidence_intervals([42.0])
    assert too_small["valid"] is False

    zero_var = compute_confidence_intervals([7.0, 7.0, 7.0, 7.0])
    assert zero_var["valid"] is False

    rng = np.random.default_rng(123)
    normal_sample = rng.normal(loc=100.0, scale=15.0, size=60)
    ci_t = compute_confidence_intervals(normal_sample, method="student_t")
    assert ci_t["valid"] is True
    assert ci_t["std_error"] == pytest.approx(ci_t["std_dev"] / math.sqrt(60))
    widths = [item["half_width"] for item in ci_t["intervals"]]
    assert widths[0] < widths[1] < widths[2]

    skewed = rng.exponential(scale=10.0, size=20)
    ci_boot = compute_confidence_intervals(skewed, method="auto")
    assert ci_boot["valid"] is True
    assert "Bootstrap" in ci_boot["method_used"]


def test_assumption_checks_and_all_nine_hypothesis_tests() -> None:
    rng = np.random.default_rng(42)
    g1 = rng.normal(10.0, 1.5, size=35)
    g2 = rng.normal(13.5, 1.5, size=35)
    g3 = rng.normal(16.0, 5.5, size=35)  # khác phương sai rõ rệt

    assump_unequal = check_test_assumptions([g1, g3])
    assert assump_unequal.details["levene_p_value"] < 0.05
    assert any("Welch" in rec for rec in assump_unequal.recommendations)

    # 1. independent_t
    res_t = run_hypothesis_test("independent_t", groups=[g1, g2])
    assert res_t["reject_H0"] is True and res_t["p_value"] < 0.001
    assert abs(res_t["effect_size_value"]) > 0.8

    # 2. paired_t
    paired_before = np.array([10.0, 12.0, 14.0, 16.0, 18.0, 20.0])
    paired_after = paired_before + np.array([2.1, 1.9, 2.3, 2.0, 1.8, 2.2])
    res_pt = run_hypothesis_test("paired_t", groups=[paired_after, paired_before])
    assert res_pt["reject_H0"] is True and res_pt["df"] == 5

    # 3 & 4. one_way_anova & welch_anova
    res_aov = run_hypothesis_test("one_way_anova", groups=[g1, g2, g3])
    res_waov = run_hypothesis_test("welch_anova", groups=[g1, g2, g3])
    assert res_aov["reject_H0"] is True and 0.0 <= res_aov["effect_size_value"] <= 1.0
    assert res_waov["reject_H0"] is True and res_waov["df"][0] == 2

    # 5. chi_square
    res_chi = run_hypothesis_test("chi_square", contingency_table=np.array([[30, 5], [6, 29]]))
    assert res_chi["reject_H0"] is True and res_chi["effect_size_value"] > 0.5

    # 6 & 7. mann_whitney_u & kruskal_wallis
    res_mw = run_hypothesis_test("mann_whitney_u", groups=[g1, g2])
    res_kw = run_hypothesis_test("kruskal_wallis", groups=[g1, g2, g3])
    assert res_mw["reject_H0"] is True
    assert res_kw["reject_H0"] is True

    # 8 & 9. shapiro_wilk & levene
    res_sw = run_hypothesis_test("shapiro_wilk", groups=[g1])
    res_lev = run_hypothesis_test("levene", groups=[g1, g3])
    assert res_sw["test_type"] == "shapiro_wilk"
    assert res_lev["reject_H0"] is True

    with pytest.raises(ValueError):
        run_hypothesis_test("shapiro_wilk", groups=[np.array([5.0, 5.0, 5.0])])


def test_kendall_partial_correlation_and_fdr() -> None:
    rng = np.random.default_rng(7)
    n = 120
    confounder_z = rng.normal(0.0, 1.0, size=n)
    # X và Y phụ thuộc hoàn toàn vào confounder_z + nhiễu độc lập
    x = 2.5 * confounder_z + rng.normal(0.0, 0.3, size=n)
    y = -1.8 * confounder_z + rng.normal(0.0, 0.3, size=n)
    df = pd.DataFrame({"x": x, "y": y, "z": confounder_z})

    res = compute_advanced_correlation(df, "x", "y", control_cols=["z"])
    assert res["valid"] is True
    assert abs(res["pearson_r"]) > 0.85
    assert res["kendall_tau"] < -0.6
    # Khi kiểm soát biến Z, tương quan phần dư giữa X và Y phải rơi về gần 0
    assert abs(res["partial_r"]) < 0.25

    fdr_df = compute_pairwise_advanced_correlations_fdr(df, ["x", "y", "z"], method="kendall")
    assert len(fdr_df) == 3
    assert "adjusted_p_value_fdr_bh" in fdr_df.columns
    assert "causation" not in fdr_df.columns
    assert (fdr_df["adjusted_p_value_fdr_bh"] >= fdr_df["p_value"] - 1e-12).all()
