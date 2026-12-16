"""Statistical simple linear regression (y = ax + b) using scikit-learn with strict validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

MIN_EXPLORATORY_OBSERVATIONS = 3
MIN_TRAIN_TEST_OBSERVATIONS = 10
MIN_TRAIN_OBSERVATIONS = 3
MIN_TEST_OBSERVATIONS = 2


@dataclass(frozen=True)
class PreparedRegressionData:
    """Validated numeric regression observations plus cleaning audit counts."""

    clean_df: pd.DataFrame
    x_col: str
    y_col: str
    raw_rows: int
    missing_dropped: int
    inf_dropped: int
    duplicate_pair_rows: int
    duplicates_removed: int
    clean_rows: int


def format_number_adaptive(value: float, decimals: int = 4) -> str:
    """Format finite floating-point scalars cleanly without obscuring tiny slopes."""
    val = float(value)
    if val == 0.0:
        return f"{0.0:.{decimals}f}"
    abs_val = abs(val)
    if abs_val < 1e-3 or abs_val >= 1e6:
        return f"{val:.4e}"
    return f"{val:.{decimals}f}"


def format_linear_equation(
    slope: float,
    intercept: float,
    x_symbol: str = "x",
    y_symbol: str = "y",
) -> str:
    """Format y = ax + b dynamically while keeping exact full-precision model coefficients intact."""
    sign = "+" if intercept >= 0 else "-"
    a_str = format_number_adaptive(slope)
    b_str = format_number_adaptive(abs(intercept))
    return f"{y_symbol} = {a_str}·{x_symbol} {sign} {b_str}"


def _assert_valid_numeric_series(series: pd.Series, col_name: str) -> None:
    """Reject boolean and non-numeric columns before conversion."""
    if pd.api.types.is_bool_dtype(series):
        raise ValueError(f"Column '{col_name}' is Boolean and cannot be used as continuous numeric variable.")
    if not pd.api.types.is_numeric_dtype(series):
        raise ValueError(f"Column '{col_name}' is not numeric (dtype={series.dtype}).")


def prepare_regression_pair(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    *,
    deduplicate_exact_pairs: bool = False,
    min_observations: int = MIN_EXPLORATORY_OBSERVATIONS,
    context_cols: list[str] | None = None,
) -> PreparedRegressionData:
    """Clean paired (X, Y) observations without automatically removing statistical outliers."""
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("Selected dataset contains no rows for linear regression.")
    if x_col not in df.columns or y_col not in df.columns:
        raise ValueError(f"Selected columns not found in dataset: x={x_col!r}, y={y_col!r}.")
    if x_col == y_col:
        raise ValueError("Independent variable (X) and dependent variable (Y) must be distinct columns.")

    _assert_valid_numeric_series(df[x_col], x_col)
    _assert_valid_numeric_series(df[y_col], y_col)

    extra_cols = [c for c in (context_cols or []) if c in df.columns and c not in {x_col, y_col}]
    keep_cols = [x_col, y_col] + extra_cols
    work = df[keep_cols].copy()
    raw_rows = int(len(work))

    x_num = pd.to_numeric(work[x_col], errors="coerce").astype(np.float64)
    y_num = pd.to_numeric(work[y_col], errors="coerce").astype(np.float64)

    na_mask = x_num.isna() | y_num.isna()
    missing_dropped = int(na_mask.sum())
    non_na = work.loc[~na_mask].copy()
    non_na[x_col] = x_num.loc[~na_mask].to_numpy(dtype=np.float64)
    non_na[y_col] = y_num.loc[~na_mask].to_numpy(dtype=np.float64)

    finite_mask = np.isfinite(non_na[x_col].to_numpy()) & np.isfinite(non_na[y_col].to_numpy())
    inf_dropped = int((~finite_mask).sum())
    clean = non_na.loc[finite_mask].reset_index(drop=True)

    duplicate_pair_rows = int(clean.duplicated(subset=[x_col, y_col], keep="first").sum())
    duplicates_removed = 0
    if deduplicate_exact_pairs and duplicate_pair_rows > 0:
        before_n = len(clean)
        clean = clean.drop_duplicates(subset=[x_col, y_col], keep="first").reset_index(drop=True)
        duplicates_removed = int(before_n - len(clean))

    clean_rows = int(len(clean))
    if clean_rows < min_observations:
        raise ValueError(
            f"Insufficient valid paired observations ({clean_rows} < required {min_observations})."
        )

    x_vals = clean[x_col].to_numpy(dtype=np.float64)
    if float(np.ptp(x_vals)) == 0.0 or float(np.std(x_vals)) <= 1e-12:
        raise ValueError(
            f"Independent variable '{x_col}' has zero variance (constant value); regression slope is undefined."
        )

    return PreparedRegressionData(
        clean_df=clean,
        x_col=x_col,
        y_col=y_col,
        raw_rows=raw_rows,
        missing_dropped=missing_dropped,
        inf_dropped=inf_dropped,
        duplicate_pair_rows=duplicate_pair_rows,
        duplicates_removed=duplicates_removed,
        clean_rows=clean_rows,
    )


def _compute_metrics_dict(y_true: np.ndarray, y_pred: np.ndarray, x_eval: np.ndarray | None = None) -> dict[str, Any]:
    """Compute R^2, MAE, MSE, RMSE, Pearson r and residual moments at full precision.

    When x_eval is provided (train_test mode), pearson_r is computed against x_eval
    to preserve the true X–Y relationship sign (sign(pearson_r) == sign(slope)),
    rather than computing pearsonr(y_true, y_pred) which can flip sign when slope < 0.
    """
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    mae = float(mean_absolute_error(y_true, y_pred))
    r2 = float(r2_score(y_true, y_pred))
    residuals = y_true - y_pred

    constant_y = bool(float(np.std(y_true)) <= 1e-12)
    constant_pred = bool(float(np.std(y_pred)) <= 1e-12)
    if len(y_true) >= 2 and not constant_y and not constant_pred:
        if x_eval is not None and x_eval.shape[0] >= 2:
            r_val, p_val = pearsonr(x_eval, y_true)
            pearson_r = float(r_val)
            pearson_p = float(p_val)
        else:
            r_val, p_val = pearsonr(y_true, y_pred)
            pearson_r = float(r_val)
            pearson_p = float(p_val)
    else:
        pearson_r = None
        pearson_p = None

    return {
        "n": int(len(y_true)),
        "r2": r2,
        "mae": mae,
        "mse": mse,
        "rmse": rmse,
        "residual_mean": float(np.mean(residuals)),
        "residual_std": float(np.std(residuals, ddof=1)) if len(residuals) > 1 else 0.0,
        "pearson_r": pearson_r,
        "pearson_p": pearson_p,
        "constant_y": constant_y,
    }


def run_simple_linear_regression(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    *,
    evaluation_mode: str = "exploratory",
    test_size: float = 0.2,
    random_state: int = 42,
    deduplicate_exact_pairs: bool = False,
    context_cols: list[str] | None = None,
) -> dict[str, Any]:
    """Fit simple OLS linear regression (y = ax + b) using Exploratory or Train/Test evaluation."""
    mode = str(evaluation_mode).strip().lower()
    if mode not in {"exploratory", "train_test"}:
        raise ValueError(f"Unsupported evaluation_mode={evaluation_mode!r}; expected 'exploratory' or 'train_test'.")

    min_obs = MIN_TRAIN_TEST_OBSERVATIONS if mode == "train_test" else MIN_EXPLORATORY_OBSERVATIONS
    prepared = prepare_regression_pair(
        df,
        x_col=x_col,
        y_col=y_col,
        deduplicate_exact_pairs=deduplicate_exact_pairs,
        min_observations=min_obs,
        context_cols=context_cols,
    )
    clean = prepared.clean_df
    x_all = clean[x_col].to_numpy(dtype=np.float64).reshape(-1, 1)
    y_all = clean[y_col].to_numpy(dtype=np.float64)

    if mode == "train_test":
        if not (0.05 <= float(test_size) <= 0.5):
            raise ValueError("test_size must be between 0.05 and 0.50.")
        indices = np.arange(len(clean))
        idx_train, idx_test = train_test_split(
            indices,
            test_size=float(test_size),
            random_state=int(random_state),
            shuffle=True,
        )
        if len(idx_train) < MIN_TRAIN_OBSERVATIONS or len(idx_test) < MIN_TEST_OBSERVATIONS:
            raise ValueError("Train/test split yielded too few samples in train or test partition.")

        x_train = x_all[idx_train]
        y_train = y_all[idx_train]
        if float(np.std(x_train)) <= 1e-12:
            raise ValueError(
                f"Training partition for '{x_col}' has zero variance; cannot fit LinearRegression without leakage."
            )
        x_test = x_all[idx_test]
        y_test = y_all[idx_test]

        model = LinearRegression()
        model.fit(x_train, y_train)

        y_hat_train = model.predict(x_train)
        y_hat_test = model.predict(x_test)
        y_hat_all = model.predict(x_all)

        train_metrics = _compute_metrics_dict(y_train, y_hat_train, x_train[:, 0])
        test_metrics = _compute_metrics_dict(y_test, y_hat_test, x_test[:, 0])
        primary_metrics = test_metrics
        fit_bounds_x = x_train[:, 0]

        split_roles = np.full(len(clean), "train", dtype=object)
        split_roles[idx_test] = "test"
    else:
        model = LinearRegression()
        model.fit(x_all, y_all)
        y_hat_all = model.predict(x_all)
        train_metrics = _compute_metrics_dict(y_all, y_hat_all)
        test_metrics = None
        primary_metrics = train_metrics
        fit_bounds_x = x_all[:, 0]
        split_roles = np.full(len(clean), "fit", dtype=object)

    slope = float(model.coef_[0])
    intercept = float(model.intercept_)

    # Full-data Pearson r reported as exploratory descriptive association; test/eval pearson in metrics dict
    if not bool(np.std(y_all) <= 1e-12) and len(y_all) >= 2:
        all_r, all_p = pearsonr(x_all[:, 0], y_all)
        assoc_r, assoc_p = float(all_r), float(all_p)
    else:
        assoc_r, assoc_p = None, None

    obs_df = clean.copy()
    obs_df["x_value"] = x_all[:, 0]
    obs_df["y_actual"] = y_all
    obs_df["y_predicted"] = y_hat_all
    obs_df["residual"] = y_all - y_hat_all
    obs_df["abs_residual"] = np.abs(obs_df["residual"])
    obs_df["split_role"] = split_roles

    eval_subset = obs_df[obs_df["split_role"] == "test"] if mode == "train_test" else obs_df
    x_min_fit = float(np.min(fit_bounds_x))
    x_max_fit = float(np.max(fit_bounds_x))

    return {
        "x_col": x_col,
        "y_col": y_col,
        "evaluation_mode": mode,
        "random_state": int(random_state) if mode == "train_test" else None,
        "test_size": float(test_size) if mode == "train_test" else None,
        "model": model,
        "slope": slope,
        "intercept": intercept,
        "equation": format_linear_equation(slope, intercept),
        "r2": float(primary_metrics["r2"]),
        "mae": float(primary_metrics["mae"]),
        "mse": float(primary_metrics["mse"]),
        "rmse": float(primary_metrics["rmse"]),
        "residual_mean": float(primary_metrics["residual_mean"]),
        "residual_std": float(primary_metrics["residual_std"]),
        "eval_n": int(primary_metrics["n"]),
        "fit_n": int(train_metrics["n"]),
        "n_observations": prepared.clean_rows,
        "train_metrics": train_metrics,
        "test_metrics": test_metrics,
        "pearson_r": assoc_r if mode == "exploratory" else primary_metrics["pearson_r"],
        "pearson_p": assoc_p if mode == "exploratory" else primary_metrics["pearson_p"],
        "exploratory_pearson_r": assoc_r,
        "exploratory_pearson_p": assoc_p,
        "x_min_fit": x_min_fit,
        "x_max_fit": x_max_fit,
        "x_min_all": float(np.min(x_all[:, 0])),
        "x_max_all": float(np.max(x_all[:, 0])),
        "y_min_all": float(np.min(y_all)),
        "y_max_all": float(np.max(y_all)),
        "eval_max_abs_residual": float(eval_subset["abs_residual"].max()),
        "data_quality": {
            "raw_rows": prepared.raw_rows,
            "missing_dropped": prepared.missing_dropped,
            "inf_dropped": prepared.inf_dropped,
            "duplicate_pair_rows": prepared.duplicate_pair_rows,
            "duplicates_removed": prepared.duplicates_removed,
            "clean_rows": prepared.clean_rows,
            "outliers_removed": 0,
            "constant_y": bool(primary_metrics["constant_y"]),
        },
        "observations_df": obs_df,
    }


def predict_linear_value(
    slope: float,
    intercept: float,
    x_input: float,
    *,
    x_min: float,
    x_max: float,
) -> dict[str, Any]:
    """Predict Y = a * X + b with explicit extrapolation bounds detection (point estimate only)."""
    x_val = float(x_input)
    if not np.isfinite(x_val):
        raise ValueError("Input X must be a finite numeric scalar (NaN/Inf rejected).")
    y_pred = float(slope) * x_val + float(intercept)

    lo = float(min(x_min, x_max))
    hi = float(max(x_min, x_max))
    if x_val < lo:
        extrap_dir = "below_min"
        is_extrapolated = True
    elif x_val > hi:
        extrap_dir = "above_max"
        is_extrapolated = True
    else:
        extrap_dir = "in_range"
        is_extrapolated = False

    return {
        "x_input": x_val,
        "y_predicted": y_pred,
        "slope": float(slope),
        "intercept": float(intercept),
        "equation": format_linear_equation(slope, intercept),
        "observed_x_min": lo,
        "observed_x_max": hi,
        "is_extrapolated": is_extrapolated,
        "extrapolation_direction": extrap_dir,
        "interval_method": "NONE (point estimate only — no confidence or prediction interval claimed)",
    }
