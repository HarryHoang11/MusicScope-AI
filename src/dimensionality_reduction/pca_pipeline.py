"""Leak-free PCA analysis, variance breakdown, loadings, and before/after comparison."""

from __future__ import annotations

import time
from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.preprocessing.dataset_builder import select_model_features


def fit_pca_analysis(
    X_train_df: pd.DataFrame,
    n_components: int | float | None = None,
    X_eval_df: pd.DataFrame | None = None,
    random_state: int = 42,
) -> dict[str, Any]:
    """Fit StandardScaler + PCA ONLY on X_train_df; transform X_eval_df without refitting."""
    X_train_clean = select_model_features(X_train_df, list(X_train_df.columns))
    pipe = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("pca", PCA(n_components=n_components, random_state=random_state)),
        ]
    )
    Z_train = pipe.fit_transform(X_train_clean)
    Z_eval = None
    if X_eval_df is not None:
        X_eval_clean = select_model_features(X_eval_df, list(X_eval_df.columns))
        Z_eval = pipe.transform(X_eval_clean)

    pca_step: PCA = pipe.named_steps["pca"]
    evr = pca_step.explained_variance_ratio_
    cum = np.cumsum(evr)
    pc_names = [f"PC{i + 1}" for i in range(len(evr))]

    variance_df = pd.DataFrame(
        {
            "component": pc_names,
            "component_index": np.arange(1, len(evr) + 1),
            "explained_variance_ratio": evr,
            "cumulative_variance_ratio": cum,
        }
    )
    loadings_df = pd.DataFrame(
        pca_step.components_.T,
        index=list(X_train_clean.columns),
        columns=pc_names,
    )

    thresholds = {}
    for target in (0.80, 0.90, 0.95):
        idx = int(np.searchsorted(cum, target) + 1)
        thresholds[f"n_components_{int(target * 100)}pct"] = min(idx, len(evr))

    return {
        "pipeline": pipe,
        "Z_train": Z_train,
        "Z_eval": Z_eval,
        "variance_df": variance_df,
        "loadings_df": loadings_df,
        "variance_thresholds": thresholds,
    }


def compare_kmeans_before_after_pca(
    X_df: pd.DataFrame,
    n_clusters: int = 4,
    pca_variance: float = 0.90,
    random_state: int = 42,
) -> dict[str, Any]:
    """Compare K-Means on full scaled space vs PCA-reduced space keeping target variance."""
    X_clean = select_model_features(X_df, list(X_df.columns))
    scaler_pipe = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    X_scaled = scaler_pipe.fit_transform(X_clean)

    t0 = time.perf_counter()
    km_full = KMeans(n_clusters=n_clusters, n_init=20, random_state=random_state).fit(X_scaled)
    t_full = time.perf_counter() - t0

    pca = PCA(n_components=pca_variance, random_state=random_state)
    X_pca = pca.fit_transform(X_scaled)

    t1 = time.perf_counter()
    km_pca = KMeans(n_clusters=n_clusters, n_init=20, random_state=random_state).fit(X_pca)
    t_pca = time.perf_counter() - t1

    return {
        "n_features_full": int(X_scaled.shape[1]),
        "n_components_pca": int(X_pca.shape[1]),
        "pca_retained_variance": float(np.sum(pca.explained_variance_ratio_)),
        "full_silhouette": float(silhouette_score(X_scaled, km_full.labels_)),
        "pca_silhouette": float(silhouette_score(X_pca, km_pca.labels_)),
        "full_davies_bouldin": float(davies_bouldin_score(X_scaled, km_full.labels_)),
        "pca_davies_bouldin": float(davies_bouldin_score(X_pca, km_pca.labels_)),
        "partition_agreement_ari": float(adjusted_rand_score(km_full.labels_, km_pca.labels_)),
        "fit_seconds_full": round(t_full, 4),
        "fit_seconds_pca": round(t_pca, 4),
    }
