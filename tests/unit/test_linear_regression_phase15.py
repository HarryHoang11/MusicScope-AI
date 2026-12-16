"""Comprehensive unit, leakage, provenance, i18n, and AppTest checks for Linear Regression Analysis (Page 15)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from streamlit.testing.v1 import AppTest

from src import config
from src.services import linear_regression_service
from src.statistical_analysis.linear_regression import (
    format_linear_equation,
    predict_linear_value,
    run_simple_linear_regression,
)
from src.visualization.plotly_charts import (
    linear_regression_residual_plots,
    linear_regression_scatter_plot,
)


def test_exact_linear_fit_coefficients_and_all_error_metrics() -> None:
    """Checks 1-4: exact OLS fit, slope, intercept, R^2, MAE, MSE, RMSE on simple & noisy linear data."""
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    y_exact = 3.0 * x + 5.0
    df_exact = pd.DataFrame({"x": x, "y": y_exact})

    res_exact = run_simple_linear_regression(df_exact, "x", "y", evaluation_mode="exploratory")
    assert res_exact["slope"] == pytest.approx(3.0, rel=1e-9, abs=1e-9)
    assert res_exact["intercept"] == pytest.approx(5.0, rel=1e-9, abs=1e-9)
    assert res_exact["r2"] == pytest.approx(1.0, abs=1e-12)
    assert res_exact["mae"] == pytest.approx(0.0, abs=1e-12)
    assert res_exact["mse"] == pytest.approx(0.0, abs=1e-12)
    assert res_exact["rmse"] == pytest.approx(0.0, abs=1e-12)
    assert res_exact["n_observations"] == 6
    assert "3.0000·x + 5.0000" in res_exact["equation"]

    # Non-zero residuals cross-checked analytically
    y_noisy = np.array([4.0, 9.0, 10.0, 15.0, 18.0, 23.0])
    df_noisy = pd.DataFrame({"x": x, "y": y_noisy})
    res_n = run_simple_linear_regression(df_noisy, "x", "y", evaluation_mode="exploratory")

    sk = LinearRegression().fit(x.reshape(-1, 1), y_noisy)
    y_hat = sk.predict(x.reshape(-1, 1))
    errs = y_noisy - y_hat
    expected_mse = float(np.mean(errs**2))
    expected_mae = float(np.mean(np.abs(errs)))
    expected_r2 = float(1.0 - np.sum(errs**2) / np.sum((y_noisy - np.mean(y_noisy)) ** 2))

    assert res_n["slope"] == pytest.approx(float(sk.coef_[0]), rel=1e-12)
    assert res_n["intercept"] == pytest.approx(float(sk.intercept_), rel=1e-12)
    assert res_n["mse"] == pytest.approx(expected_mse, rel=1e-12)
    assert res_n["rmse"] == pytest.approx(float(np.sqrt(expected_mse)), rel=1e-12)
    assert res_n["mae"] == pytest.approx(expected_mae, rel=1e-12)
    assert res_n["r2"] == pytest.approx(expected_r2, rel=1e-12)
    assert res_n["residual_mean"] == pytest.approx(0.0, abs=1e-12)
    assert format_linear_equation(-2.5, -1.25) == "y = -2.5000·x - 1.2500"


def test_missing_values_infinity_and_duplicate_handling() -> None:
    """Checks 5-6: NaN and +/-Inf are dropped and audited cleanly without auto-dropping outliers."""
    df = pd.DataFrame(
        {
            "x": [1.0, 2.0, np.nan, 4.0, np.inf, 2.0, -np.inf, 5.0],
            "y": [2.0, 4.0, 6.0, np.nan, 10.0, 4.0, 12.0, 10.0],
        }
    )
    res = run_simple_linear_regression(df, "x", "y", evaluation_mode="exploratory", deduplicate_exact_pairs=False)
    dq = res["data_quality"]
    assert dq["raw_rows"] == 8
    assert dq["missing_dropped"] == 2
    assert dq["inf_dropped"] == 2
    assert dq["duplicate_pair_rows"] == 1
    assert dq["duplicates_removed"] == 0
    assert dq["outliers_removed"] == 0
    assert res["n_observations"] == 4
    assert res["slope"] == pytest.approx(2.0, abs=1e-9)

    res_dedup = run_simple_linear_regression(df, "x", "y", evaluation_mode="exploratory", deduplicate_exact_pairs=True)
    assert res_dedup["data_quality"]["duplicates_removed"] == 1
    assert res_dedup["n_observations"] == 3


def test_edge_cases_insufficient_non_numeric_and_constant_x() -> None:
    """Checks 7-9: rejects < min observations, non-numeric/boolean columns, self-regression, and constant X."""
    # Insufficient observations (exploratory < 3; train_test < 10)
    with pytest.raises(ValueError, match="Insufficient valid paired observations"):
        run_simple_linear_regression(pd.DataFrame({"x": [1.0, 2.0], "y": [2.0, 4.0]}), "x", "y", evaluation_mode="exploratory")
    with pytest.raises(ValueError, match="Insufficient valid paired observations"):
        run_simple_linear_regression(
            pd.DataFrame({"x": np.arange(8, dtype=float), "y": np.arange(8, dtype=float) * 2}),
            "x",
            "y",
            evaluation_mode="train_test",
        )

    # Non-numeric & Boolean rejection
    bad_str_df = pd.DataFrame({"x": ["a", "b", "c", "d"], "y": [1.0, 2.0, 3.0, 4.0]})
    with pytest.raises(ValueError, match="not numeric"):
        run_simple_linear_regression(bad_str_df, "x", "y")

    bad_bool_df = pd.DataFrame({"x": [True, False, True, False], "y": [1.0, 2.0, 3.0, 4.0]})
    with pytest.raises(ValueError, match="Boolean"):
        run_simple_linear_regression(bad_bool_df, "x", "y")

    # Constant X rejected explicitly
    const_df = pd.DataFrame({"x": [5.0, 5.0, 5.0, 5.0], "y": [1.0, 2.0, 3.0, 4.0]})
    with pytest.raises(ValueError, match="zero variance"):
        run_simple_linear_regression(const_df, "x", "y")

    # Self-regression X == Y rejected
    with pytest.raises(ValueError, match="distinct"):
        run_simple_linear_regression(pd.DataFrame({"x": [1.0, 2.0, 3.0], "y": [1.0, 2.0, 3.0]}), "x", "x")


def test_prediction_in_range_and_out_of_range_extrapolation_guard() -> None:
    """Checks 10-11: exact point prediction plus below_min / above_max extrapolation flags."""
    p_in = predict_linear_value(2.0, 1.0, 5.0, x_min=0.0, x_max=10.0)
    assert p_in["y_predicted"] == pytest.approx(11.0)
    assert p_in["is_extrapolated"] is False
    assert p_in["extrapolation_direction"] == "in_range"
    assert "NONE" in p_in["interval_method"]

    p_low = predict_linear_value(2.0, 1.0, -3.0, x_min=0.0, x_max=10.0)
    assert p_low["y_predicted"] == pytest.approx(-5.0)
    assert p_low["is_extrapolated"] is True
    assert p_low["extrapolation_direction"] == "below_min"

    p_high = predict_linear_value(2.0, 1.0, 12.5, x_min=0.0, x_max=10.0)
    assert p_high["y_predicted"] == pytest.approx(26.0)
    assert p_high["is_extrapolated"] is True
    assert p_high["extrapolation_direction"] == "above_max"

    with pytest.raises(ValueError, match="finite"):
        predict_linear_value(2.0, 1.0, float("nan"), x_min=0.0, x_max=10.0)


def test_train_test_mode_has_zero_test_leakage() -> None:
    """Check 12: mutating held-out test targets must NOT alter fitted slope/intercept."""
    rng = np.random.default_rng(7)
    n = 40
    x = np.linspace(0.0, 20.0, n)
    y = 1.8 * x - 3.0 + rng.normal(0.0, 0.5, size=n)
    df1 = pd.DataFrame({"x": x, "y": y})

    res1 = run_simple_linear_regression(df1, "x", "y", evaluation_mode="train_test", test_size=0.25, random_state=42)

    # Identify exact test indices under the same split and corrupt test Y massively
    idx = np.arange(n)
    _, idx_test = train_test_split(idx, test_size=0.25, random_state=42, shuffle=True)
    df2 = df1.copy()
    df2.loc[idx_test, "y"] = df2.loc[idx_test, "y"] + 10000.0

    res2 = run_simple_linear_regression(df2, "x", "y", evaluation_mode="train_test", test_size=0.25, random_state=42)

    assert res1["slope"] == pytest.approx(res2["slope"], rel=1e-12, abs=1e-12)
    assert res1["intercept"] == pytest.approx(res2["intercept"], rel=1e-12, abs=1e-12)
    assert res1["train_metrics"]["rmse"] == pytest.approx(res2["train_metrics"]["rmse"], rel=1e-12)
    # Test metrics MUST change dramatically when held-out test targets are corrupted
    assert res2["test_metrics"]["rmse"] > 1000.0


def test_dataset_provenance_and_plotly_charts_preserve_real_vs_synthetic() -> None:
    """Check 13: verifies dataset discovery separates real, metadata-only, and synthetic without mixing."""
    ds_list = linear_regression_service.list_regression_datasets()
    keys = [d["key"] for d in ds_list]
    assert "gtzan_cache_v2" in keys
    assert "mtg_metadata" in keys
    assert "synthetic_demo" in keys

    real_b = linear_regression_service.load_regression_dataset("gtzan_cache_v2")
    assert real_b["provenance"]["is_synthetic"] is False
    assert real_b["provenance"]["is_metadata_only"] is False
    assert "tempo_bpm" in real_b["numeric_columns"]
    assert "audio_size_bytes" not in real_b["numeric_columns"]

    meta_b = linear_regression_service.load_regression_dataset("mtg_metadata")
    assert meta_b["provenance"]["is_synthetic"] is False
    assert meta_b["provenance"]["is_metadata_only"] is True
    assert "duration_seconds" in meta_b["numeric_columns"]

    syn_b = linear_regression_service.load_regression_dataset("synthetic_demo")
    assert syn_b["provenance"]["is_synthetic"] is True

    # Chart builders render cleanly on real GTZAN data without raising
    reg = run_simple_linear_regression(real_b["df"], "rms_mean", "spectral_contrast_mean", evaluation_mode="train_test")
    fig_s = linear_regression_scatter_plot(
        reg["observations_df"],
        "rms_mean",
        "spectral_contrast_mean",
        reg["slope"],
        reg["intercept"],
        reg["equation"],
        reg["r2"],
        predicted_point=(reg["x_min_fit"], reg["slope"] * reg["x_min_fit"] + reg["intercept"], False),
        lang="en",
    )
    assert len(fig_s.data) >= 3
    fig_r, fig_h = linear_regression_residual_plots(reg["observations_df"], reg["residual_mean"], y_col="spectral_contrast_mean", lang="en")
    assert len(fig_r.data) >= 2 and len(fig_h.data) >= 1


def test_page_15_linear_regression_apptest_i18n_provenance_and_zero_disk_writes() -> None:
    """Checks 14-15: AppTest covers default load, EN/VI i18n switch, train_test mode, extrapolation warning, synthetic banner, and 0 export writes."""
    exp_dir = config.EXPORTS_DIR
    before_exp = sorted((p.name, p.stat().st_mtime_ns) for p in exp_dir.glob("*")) if exp_dir.exists() else []

    at = AppTest.from_file(str(config.PROJECT_ROOT / "pages" / "15_Linear_Regression.py"), default_timeout=45)
    at.run()
    assert not at.exception
    md_vi = "\n".join(m.value for m in at.markdown)
    assert "Linear Regression Analysis" in md_vi
    assert "y = " in md_vi

    # Toggle English i18n cleanly
    lang_radio = next(r for r in at.radio if r.key == "lr_lang")
    lang_radio.set_value("en").run()
    assert not at.exception
    md_en = "\n".join(m.value for m in at.markdown)
    assert "Dataset Selection" in md_en
    assert "Residual Diagnostics" in md_en

    # Switch to Train / Test mode
    eval_radio = next(r for r in at.radio if r.key == "lr_eval_mode")
    eval_radio.set_value("train_test").run()
    assert not at.exception
    succ_txt = "\n".join(s.value for s in at.success)
    assert "TRAIN / TEST EVALUATION MODE" in succ_txt

    # Enter an extrapolated X value
    pred_num = next(n for n in at.number_input if str(n.key).startswith("lr_pred_x_"))
    pred_num.set_value(999999.0).run()
    assert not at.exception
    warn_txt = "\n".join(w.value for w in at.warning)
    assert "Extrapolation Warning" in warn_txt

    # Switch dataset to synthetic_demo -> must render synthetic warning banner
    ds_sel = next(s for s in at.selectbox if s.key == "lr_dataset_key")
    ds_sel.set_value("synthetic_demo").run()
    assert not at.exception
    assert any("SYNTHETIC_BANNER" in m.value or "SYNTHETIC DATA" in m.value for m in at.markdown)

    after_exp = sorted((p.name, p.stat().st_mtime_ns) for p in exp_dir.glob("*")) if exp_dir.exists() else []
    assert before_exp == after_exp


def test_page_15_metadata_only_and_minimal_workspace_fallback(tmp_path: Path) -> None:
    """Verify MTG-Jamendo metadata-only disclosure on Page 15 and clean minimal fallback without cache_v2/FMA."""
    # Empty project root has only mtg_metadata (optional file check) and synthetic_demo
    minimal_list = linear_regression_service.list_regression_datasets(project_root=tmp_path)
    assert [d["key"] for d in minimal_list] == ["synthetic_demo"]

    meta_dir = tmp_path / "data" / "metadata"
    meta_dir.mkdir(parents=True)
    (meta_dir / "metadata_catalog.parquet").write_bytes(b"placeholder")
    meta_only_list = linear_regression_service.list_regression_datasets(project_root=tmp_path)
    assert [d["key"] for d in meta_only_list] == ["mtg_metadata", "synthetic_demo"]

    at = AppTest.from_file(str(config.PROJECT_ROOT / "pages" / "15_Linear_Regression.py"), default_timeout=45)
    at.run()
    assert not at.exception
    ds_sel = next(s for s in at.selectbox if s.key == "lr_dataset_key")
    ds_sel.set_value("mtg_metadata").run()
    assert not at.exception
    warn_txt = "\n".join(w.value for w in at.warning)
    assert "METADATA_ONLY" in warn_txt
    assert any("y =" in m.value for m in at.markdown)

