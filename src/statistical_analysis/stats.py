"""Descriptive, outlier, normality, and non-parametric group comparison statistics."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


def compute_descriptive_statistics(df: pd.DataFrame, numeric_cols: list[str] | None = None) -> pd.DataFrame:
    """Compute descriptive summary statistics, skewness, kurtosis, and IQR outliers."""
    cols = numeric_cols or list(df.select_dtypes(include=[np.number]).columns)
    rows: list[dict[str, Any]] = []

    for col in cols:
        series = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
        n = int(series.shape[0])
        if n == 0:
            continue
        arr = series.to_numpy(dtype=float)
        q25, median, q75 = np.percentile(arr, [25, 50, 75])
        iqr = float(q75 - q25)
        lower_fence = q25 - 1.5 * iqr
        upper_fence = q75 + 1.5 * iqr
        outliers = int(np.sum((arr < lower_fence) | (arr > upper_fence)))
        # Rounded mode for continuous audio descriptors (3 decimals) when sample has repeats
        rounded_mode = pd.Series(np.round(arr, 3)).mode()
        mode_val = float(rounded_mode.iloc[0]) if not rounded_mode.empty else float(median)

        rows.append(
            {
                "feature": col,
                "count": n,
                "missing_count": int(df[col].isna().sum()),
                "mean": float(np.mean(arr)),
                "median": float(median),
                "mode_approx": mode_val,
                "std": float(np.std(arr, ddof=1)) if n > 1 else 0.0,
                "variance": float(np.var(arr, ddof=1)) if n > 1 else 0.0,
                "min": float(np.min(arr)),
                "q25": float(q25),
                "q75": float(q75),
                "max": float(np.max(arr)),
                "iqr": iqr,
                "skewness": float(stats.skew(arr, bias=False)) if n > 2 and np.std(arr) > 0 else 0.0,
                "kurtosis": float(stats.kurtosis(arr, bias=False)) if n > 3 and np.std(arr) > 0 else 0.0,
                "outlier_count_iqr": outliers,
                "outlier_pct_iqr": round(100.0 * outliers / n, 2),
            }
        )
    return pd.DataFrame(rows)


def run_normality_checks(df: pd.DataFrame, numeric_cols: list[str], alpha: float = 0.05) -> pd.DataFrame:
    """Run exploratory normality checks (D'Agostino-Pearson or Shapiro-Wilk for small n)."""
    rows: list[dict[str, Any]] = []
    for col in numeric_cols:
        arr = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan).dropna().to_numpy(dtype=float)
        n = len(arr)
        if n < 8 or np.std(arr) == 0:
            continue
        if n <= 5000:
            stat_val, p_val = stats.shapiro(arr)
            test_name = "Shapiro-Wilk"
        else:
            stat_val, p_val = stats.normaltest(arr)
            test_name = "D'Agostino-Pearson"
        rows.append(
            {
                "feature": col,
                "test": test_name,
                "n": n,
                "statistic": float(stat_val),
                "p_value": float(p_val),
                "reject_normality_at_alpha": bool(p_val < alpha),
                "note": "Inferential check sensitive to large sample sizes; inspect histograms/QQ plots.",
            }
        )
    return pd.DataFrame(rows)


def compare_groups_nonparametric(
    df: pd.DataFrame,
    feature_col: str,
    group_col: str,
) -> dict[str, Any]:
    """Compare feature distributions across groups using Kruskal-Wallis H-test."""
    sub = df[[group_col, feature_col]].dropna()
    grouped = [grp[feature_col].to_numpy(dtype=float) for _, grp in sub.groupby(group_col) if len(grp) >= 3]
    group_names = [str(name) for name, grp in sub.groupby(group_col) if len(grp) >= 3]
    if len(grouped) < 2:
        return {"feature": feature_col, "group_col": group_col, "status": "INSUFFICIENT_GROUPS"}

    stat_val, p_val = stats.kruskal(*grouped)
    summary_rows = []
    for name, vals in zip(group_names, grouped):
        summary_rows.append(
            {
                "group": name,
                "n": len(vals),
                "median": float(np.median(vals)),
                "iqr": float(np.percentile(vals, 75) - np.percentile(vals, 25)),
                "mean": float(np.mean(vals)),
            }
        )
    return {
        "feature": feature_col,
        "group_col": group_col,
        "test": "Kruskal-Wallis",
        "h_statistic": float(stat_val),
        "p_value": float(p_val),
        "group_summaries": summary_rows,
        "analysis_type": "inferential_exploratory",
    }
