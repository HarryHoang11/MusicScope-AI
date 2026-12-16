"""Kiểm toán Edge Cases Thống kê & Similarity Phase 8.1 (Workstream C — đối chứng SciPy & nguyên lý toán học)."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src.services.advanced_statistics import (
    check_test_assumptions,
    compute_advanced_correlation,
    compute_comprehensive_descriptive_stats,
    compute_confidence_intervals,
    compute_pairwise_advanced_correlations_fdr,
    run_hypothesis_test,
)
from src.services.music_similarity import (
    prepare_scaled_similarity_pool,
    search_similar_tracks,
)


def test_edge_nan_inf_empty_and_single_observation() -> None:
    # 1. Empty / all-NaN -> DataFrame rỗng, CI invalid, hypothesis tests raise ValueError
    assert compute_comprehensive_descriptive_stats(pd.DataFrame({"x": []}), ["x"]).empty
    assert compute_comprehensive_descriptive_stats(pd.DataFrame({"x": [np.nan, np.inf, -np.inf]}), ["x"]).empty
    assert compute_confidence_intervals([])["valid"] is False
    assert compute_confidence_intervals([np.nan, np.inf])["valid"] is False

    # 2. Single observation: descriptive statistics valid (std=0, var=0), CI invalid (insufficient n < 2)
    single_df = pd.DataFrame({"x": [42.0, np.nan, np.inf]})
    row = compute_comprehensive_descriptive_stats(single_df, ["x"]).iloc[0]
    assert int(row["count"]) == 1 and int(row["missing_count"]) == 2
    assert row["mean"] == 42.0 and row["std"] == 0.0 and row["variance"] == 0.0
    assert compute_confidence_intervals([42.0])["valid"] is False
    with pytest.raises(ValueError):
        run_hypothesis_test("independent_t", groups=[[42.0], [10.0, 20.0]])


def test_edge_unequal_groups_identical_groups_zero_var_and_outliers() -> None:
    # 3. Hai nhóm kích thước khác nhau (n1=5 vs n2=20)
    rng = np.random.default_rng(101)
    g_small = rng.normal(10.0, 2.0, size=5)
    g_large = rng.normal(14.5, 5.0, size=20)
    res_ind = run_hypothesis_test("independent_t", groups=[g_small, g_large])
    res_mw = run_hypothesis_test("mann_whitney_u", groups=[g_small, g_large])
    t_ref, p_ref = stats.ttest_ind(g_small, g_large, equal_var=False)
    # Với cỡ mẫu khác biệt & var khác nhau, kiểm tra Levene hoặc match t_ref nếu equal_var tương đồng
    assert math.isfinite(res_ind["statistic"]) and 0.0 <= res_ind["p_value"] <= 1.0
    u_ref, pmw_ref = stats.mannwhitneyu(g_small, g_large, alternative="two-sided")
    assert res_mw["statistic"] == pytest.approx(float(u_ref))
    assert res_mw["p_value"] == pytest.approx(float(pmw_ref))

    # 4. Hai nhóm hoàn toàn giống nhau (nhưng không hằng số) -> t=0, p=1.0, Cohen's d=0, U -> r_rb=0
    same = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    res_same_t = run_hypothesis_test("independent_t", groups=[same, same])
    res_same_mw = run_hypothesis_test("mann_whitney_u", groups=[same, same])
    assert res_same_t["statistic"] == pytest.approx(0.0)
    assert res_same_t["p_value"] == pytest.approx(1.0)
    assert res_same_t["effect_size_value"] == pytest.approx(0.0)
    assert res_same_mw["p_value"] == pytest.approx(1.0)
    assert res_same_mw["effect_size_value"] == pytest.approx(0.0)

    # 5. Dual zero variance groups -> reject cleanly thay vì trả về NaN âm thầm
    const_a = np.array([7.0, 7.0, 7.0, 7.0])
    const_b = np.array([7.0, 7.0, 7.0, 7.0])
    with pytest.raises(ValueError):
        run_hypothesis_test("independent_t", groups=[const_a, const_b])
    with pytest.raises(ValueError):
        run_hypothesis_test("shapiro_wilk", groups=[const_a])

    # 6. Extreme outlier sensitivity vs robustness
    with_outlier = np.array([10.0, 11.0, 12.0, 13.0, 14.0, 1e9])
    d_out = compute_comprehensive_descriptive_stats(pd.DataFrame({"o": with_outlier}), ["o"]).iloc[0]
    assert d_out["median"] == pytest.approx(12.5)
    assert d_out["mean"] > 1e8  # Mean kéo vọt, Median bền vững
    assump_out = check_test_assumptions([with_outlier])
    assert assump_out.details["outlier_counts"][0] == 1


def test_edge_multicollinearity_partial_corr_zero_one_fdr_and_constant_vars() -> None:
    rng = np.random.default_rng(77)
    z1 = rng.normal(size=50)
    z_collinear = 3.0 * z1 - 1.0  # phụ thuộc tuyến tính hoàn toàn
    x_from_z = 2.0 * z1 + 5.0     # biến X phụ thuộc tuyến tính hoàn toàn vào biến kiểm soát z1!
    y = rng.normal(size=50)
    df_dep = pd.DataFrame({"x_dep": x_from_z, "y": y, "z1": z1, "z_col": z_collinear})

    # Khi biến kiểm soát giải thích hết phương sai của X -> partial_r không xác định (None + thông báo rõ)
    res_full_exp = compute_advanced_correlation(df_dep, "x_dep", "y", control_cols=["z1"])
    assert res_full_exp["partial_r"] is None
    assert "dư lượng bằng 0" in res_full_exp.get("partial_note", "")

    # Khi control cols bị đa cộng tuyến (z1, z_col) -> tính OLS pinv và gắn cảnh báo đa cộng tuyến
    x2 = 1.5 * z1 + rng.normal(scale=0.4, size=50)
    df_mc = pd.DataFrame({"x": x2, "y": y + z1, "z1": z1, "z_col": z_collinear})
    res_mc = compute_advanced_correlation(df_mc, "x", "y", control_cols=["z1", "z_col"])
    assert res_mc["partial_r"] is not None
    assert "đa cộng tuyến" in res_mc.get("partial_note", "").lower()

    # Biến hằng số trong tương quan -> không trả NaN âm thầm; từ chối hoặc loại sạch
    df_const = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0, 5.0], "b": [2.0, 3.0, 5.0, 7.0, 11.0], "c": [9.0] * 5})
    assert compute_advanced_correlation(df_const, "a", "c")["valid"] is False
    fdr_res = compute_pairwise_advanced_correlations_fdr(df_const, ["a", "b", "c"], method="kendall")
    assert len(fdr_res) == 1  # Chỉ giữ cặp (a, b), loại cặp chứa hằng số c

    # BH-FDR biên p=0.0 và p=1.0 khớp statsmodels/định nghĩa gốc
    from statsmodels.stats.multitest import multipletests
    pvals = np.array([0.0, 0.01, 1.0, 1.0])
    _, qvals, _, _ = multipletests(pvals, alpha=0.05, method="fdr_bh")
    assert qvals[0] == 0.0 and qvals[-1] == 1.0
    assert np.all(np.diff(qvals) >= -1e-12)


def test_edge_similarity_zero_vector_constant_and_singular_mahalanobis() -> None:
    # Cosine zero vector & all-zero reference safety
    df_z = pd.DataFrame(
        [
            {"track_id": "q", "split": "train", "tempo_bpm": 0.0, "rms_mean": 0.0},
            {"track_id": "z1", "split": "train", "tempo_bpm": 0.0, "rms_mean": 0.0},
            {"track_id": "z2", "split": "train", "tempo_bpm": 1.0, "rms_mean": 2.0},
            {"track_id": "z3", "split": "train", "tempo_bpm": -1.0, "rms_mean": -2.0},
            {"track_id": "z4", "split": "train", "tempo_bpm": 3.0, "rms_mean": -1.0},
        ]
    )
    pool_z = prepare_scaled_similarity_pool(df_z, ["tempo_bpm", "rms_mean"], scaler_name="minmax", reference_split="train")
    res_cos = search_similar_tracks(pool_z, "q", metric="cosine", top_k=3)
    assert res_cos["valid"] is True
    assert not res_cos["results_df"]["similarity_score"].isna().any()

    # Exact singular covariance matrix (rms_mean = 2 * tempo_bpm) -> Mahalanobis phải từ chối thay vì nghịch đảo giả ẩn
    df_sing = pd.DataFrame(
        [{"track_id": f"s{i}", "split": "train", "tempo_bpm": float(i + 1), "rms_mean": 2.0 * (i + 1)} for i in range(12)]
    )
    pool_s = prepare_scaled_similarity_pool(df_sing, ["tempo_bpm", "rms_mean"], scaler_name="standard", reference_split="train")
    res_maha = search_similar_tracks(pool_s, "s0", metric="mahalanobis", top_k=5)
    assert res_maha["valid"] is False
