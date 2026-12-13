"""Leak-free K-Means clustering with Elbow sweep, Silhouette, Davies-Bouldin, and post-hoc genre analysis."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.impute import SimpleImputer
from sklearn.metrics import davies_bouldin_score, silhouette_samples, silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.preprocessing.dataset_builder import select_model_features


def run_kmeans_k_sweep(
    X_df: pd.DataFrame,
    k_values: list[int] | None = None,
    random_state: int = 42,
    n_init: int = 20,
) -> tuple[pd.DataFrame, np.ndarray]:
    """Scale numeric features (no labels) and evaluate K-Means across candidate K values."""
    X_clean = select_model_features(X_df, list(X_df.columns))
    k_grid = k_values or [2, 3, 4, 5, 6, 7, 8]
    prep = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    X_scaled = prep.fit_transform(X_clean)

    rows: list[dict[str, Any]] = []
    n_samples = X_scaled.shape[0]
    for k in k_grid:
        if k < 2 or k >= n_samples:
            continue
        km = KMeans(n_clusters=k, n_init=n_init, random_state=random_state)
        labels = km.fit_predict(X_scaled)
        n_unique = len(set(labels))
        sil = float(silhouette_score(X_scaled, labels)) if 1 < n_unique < n_samples else float("nan")
        dbi = float(davies_bouldin_score(X_scaled, labels)) if n_unique > 1 else float("nan")
        rows.append(
            {
                "k": int(k),
                "inertia": float(km.inertia_),
                "silhouette_score": sil,
                "davies_bouldin_index": dbi,
            }
        )
    return pd.DataFrame(rows), X_scaled


def fit_kmeans_clustering(
    X_df: pd.DataFrame,
    n_clusters: int = 4,
    random_state: int = 42,
    n_init: int = 20,
) -> dict[str, Any]:
    """Fit K-Means on standardized numeric features without using any genre labels."""
    X_clean = select_model_features(X_df, list(X_df.columns))
    prep = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    X_scaled = prep.fit_transform(X_clean)

    km = KMeans(n_clusters=n_clusters, n_init=n_init, random_state=random_state)
    labels = km.fit_predict(X_scaled)
    sil_samples = silhouette_samples(X_scaled, labels) if len(set(labels)) > 1 else np.zeros(len(labels))
    sil_mean = float(silhouette_score(X_scaled, labels)) if len(set(labels)) > 1 else float("nan")
    dbi = float(davies_bouldin_score(X_scaled, labels)) if len(set(labels)) > 1 else float("nan")

    scaled_df = pd.DataFrame(X_scaled, columns=list(X_clean.columns), index=X_clean.index)
    scaled_df["cluster"] = labels
    centroids_df = scaled_df.groupby("cluster").mean()

    size_df = (
        pd.Series(labels, name="cluster")
        .value_counts()
        .sort_index()
        .rename_axis("cluster")
        .reset_index(name="track_count")
    )
    size_df["share_pct"] = (100.0 * size_df["track_count"] / len(labels)).round(2)

    return {
        "n_clusters": n_clusters,
        "random_state": random_state,
        "labels": labels,
        "silhouette_score": sil_mean,
        "silhouette_samples": sil_samples,
        "davies_bouldin_index": dbi,
        "inertia": float(km.inertia_),
        "size_distribution": size_df,
        "centroids_scaled": centroids_df,
        "X_scaled": X_scaled,
        "preprocessor": prep,
        "model": km,
    }


def analyze_posthoc_genre_composition(
    cluster_labels: np.ndarray,
    genre_tags_series: pd.Series,
    top_n_genres: int = 10,
) -> pd.DataFrame:
    """Overlay genre tags strictly AFTER fitting K-Means to inspect descriptive cluster composition."""
    df = pd.DataFrame({"cluster": cluster_labels, "genre_tags": genre_tags_series.fillna("")})
    exploded = (
        df.assign(genre=df["genre_tags"].str.split(r"[|;]"))
        .explode("genre", ignore_index=True)
    )
    exploded["genre"] = exploded["genre"].astype(str).str.strip()
    exploded = exploded[exploded["genre"] != ""]
    if exploded.empty:
        return pd.DataFrame()

    top_genres = list(exploded["genre"].value_counts().head(top_n_genres).index)
    filtered = exploded[exploded["genre"].isin(top_genres)]
    crosstab = pd.crosstab(filtered["cluster"], filtered["genre"], normalize="index") * 100.0
    return crosstab.round(2)
