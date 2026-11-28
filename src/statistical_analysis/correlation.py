"""Pearson & Spearman correlation analysis with Benjamini-Hochberg FDR adjustment."""

from __future__ import annotations

import math
from itertools import combinations
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests


def _fisher_ci(r: float, n: int, z_crit: float = 1.959964) -> tuple[float, float]:
    """Approximate 95% confidence interval for correlation coefficient using Fisher-z."""
    if n <= 3 or abs(r) >= 0.999999:
        return (r, r)
    z = 0.5 * math.log((1.0 + r) / (1.0 - r))
    se = 1.0 / math.sqrt(n - 3)
    lo = math.tanh(z - z_crit * se)
    hi = math.tanh(z + z_crit * se)
    return (float(lo), float(hi))


def _effect_size_label(r: float) -> str:
    mag = abs(r)
    if mag >= 0.70:
        return "strong"
    if mag >= 0.40:
        return "moderate"
    if mag >= 0.20:
        return "weak"
    return "negligible"


def compute_correlation_matrices(
    df: pd.DataFrame,
    feature_cols: list[str],
) -> dict[str, pd.DataFrame]:
    """Compute Pearson and Spearman correlation matrices for numeric features."""
    clean = df[feature_cols].apply(pd.to_numeric, errors="coerce")
    return {
        "pearson": clean.corr(method="pearson"),
        "spearman": clean.corr(method="spearman"),
    }


def compute_pairwise_correlations_fdr(
    df: pd.DataFrame,
    feature_cols: list[str],
    method: str = "pearson",
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Compute pairwise correlations, raw p-values, 95% CI, effect size, and BH-FDR q-values."""
    clean = df[feature_cols].apply(pd.to_numeric, errors="coerce")
    corr_fn = stats.pearsonr if method == "pearson" else stats.spearmanr

    rows: list[dict[str, Any]] = []
    for col_a, col_b in combinations(feature_cols, 2):
        pair = clean[[col_a, col_b]].replace([np.inf, -np.inf], np.nan).dropna()
        n = int(len(pair))
        if n < 4 or pair[col_a].nunique() < 2 or pair[col_b].nunique() < 2:
            continue
        r_val, p_val = corr_fn(pair[col_a].to_numpy(), pair[col_b].to_numpy())
        r_f = float(r_val)
        ci_lo, ci_hi = _fisher_ci(r_f, n)
        rows.append(
            {
                "feature_a": col_a,
                "feature_b": col_b,
                "method": method,
                "n": n,
                "correlation": r_f,
                "abs_correlation": abs(r_f),
                "effect_size": _effect_size_label(r_f),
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
    out["note"] = "Association only; correlation does not imply causation."
    return out.sort_values("abs_correlation", ascending=False).reset_index(drop=True)
