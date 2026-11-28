"""Unit tests for statistics, BH-FDR correlation, K-Means leakage firewall, and PCA."""

from __future__ import annotations

import pytest

from src.clustering.kmeans_pipeline import (
    analyze_posthoc_genre_composition,
    fit_kmeans_clustering,
    run_kmeans_k_sweep,
)
from src.dimensionality_reduction.pca_pipeline import (
    compare_kmeans_before_after_pca,
    fit_pca_analysis,
)
from src.feature_extraction.extractor import FEATURE_NAMES
from src.preprocessing.dataset_builder import load_or_create_synthetic_demo
from src.statistical_analysis.correlation import (
    compute_correlation_matrices,
    compute_pairwise_correlations_fdr,
)
from src.statistical_analysis.stats import (
    compare_groups_nonparametric,
    compute_descriptive_statistics,
    run_normality_checks,
)


@pytest.fixture(scope="module")
def synth_df():
    return load_or_create_synthetic_demo()


def test_descriptive_normality_and_kruskal(synth_df) -> None:
    cols = ["tempo_bpm", "rms_mean", "spectral_centroid_mean", "mfcc_01_mean"]
    desc = compute_descriptive_statistics(synth_df, cols)
    assert len(desc) == 4
    assert {"mean", "median", "iqr", "skewness", "kurtosis", "outlier_count_iqr"} <= set(desc.columns)

    norm = run_normality_checks(synth_df, cols)
    assert len(norm) == 4
    assert (norm["test"] == "Shapiro-Wilk").all()

    kw = compare_groups_nonparametric(synth_df, "spectral_centroid_mean", "split")
    assert kw["test"] == "Kruskal-Wallis"
    assert 0.0 <= kw["p_value"] <= 1.0
    assert len(kw["group_summaries"]) == 3


def test_correlations_and_bh_fdr(synth_df) -> None:
    cols = ["tempo_bpm", "rms_mean", "spectral_centroid_mean", "spectral_rolloff_mean", "mfcc_01_mean"]
    mats = compute_correlation_matrices(synth_df, cols)
    assert set(mats.keys()) == {"pearson", "spearman"}
    assert mats["pearson"].shape == (5, 5)

    fdr = compute_pairwise_correlations_fdr(synth_df, cols, method="spearman")
    assert len(fdr) == 10  # C(5, 2)
    assert (fdr["adjusted_p_value_fdr_bh"] >= fdr["p_value"] - 1e-12).all()
    assert (fdr["ci_95_low"] <= fdr["correlation"] + 1e-9).all()
    assert (fdr["correlation"] <= fdr["ci_95_high"] + 1e-9).all()
    assert "causation" in fdr["note"].iloc[0].lower()


def test_kmeans_clustering_and_leakage_rejection(synth_df) -> None:
    feat_cols = list(FEATURE_NAMES)[:12]
    # Reject leakage columns if caller passes genre_tags or split inside X_df
    with pytest.raises(ValueError, match="Leakage guard triggered"):
        run_kmeans_k_sweep(synth_df[feat_cols + ["genre_tags"]])
    with pytest.raises(ValueError, match="Leakage guard triggered"):
        fit_kmeans_clustering(synth_df[feat_cols + ["split"]], n_clusters=4)

    sweep_df, _ = run_kmeans_k_sweep(synth_df[feat_cols], k_values=[2, 3, 4, 5])
    assert list(sweep_df["k"]) == [2, 3, 4, 5]
    assert sweep_df["inertia"].is_monotonic_decreasing

    km = fit_kmeans_clustering(synth_df[feat_cols], n_clusters=4)
    assert len(km["labels"]) == len(synth_df)
    assert -1.0 <= km["silhouette_score"] <= 1.0
    assert km["size_distribution"]["track_count"].sum() == len(synth_df)

    posthoc = analyze_posthoc_genre_composition(km["labels"], synth_df["genre_tags"], top_n_genres=6)
    assert not posthoc.empty
    assert (posthoc.sum(axis=1) > 99.0).all()


def test_pca_train_only_fit_and_before_after_kmeans(synth_df) -> None:
    feat_cols = list(FEATURE_NAMES)[:20]
    train_df = synth_df[synth_df["split"] == "train"]
    eval_df = synth_df[synth_df["split"] != "train"]

    pca_res = fit_pca_analysis(train_df[feat_cols], X_eval_df=eval_df[feat_cols])
    assert pca_res["Z_train"].shape == (len(train_df), 20)
    assert pca_res["Z_eval"].shape == (len(eval_df), 20)
    thresh = pca_res["variance_thresholds"]
    assert 1 <= thresh["n_components_80pct"] <= thresh["n_components_90pct"] <= thresh["n_components_95pct"] <= 20

    bench = compare_kmeans_before_after_pca(train_df[feat_cols], n_clusters=4, pca_variance=0.90)
    assert bench["n_features_full"] == 20
    assert 1 <= bench["n_components_pca"] <= 20
    assert bench["pca_retained_variance"] >= 0.90 - 1e-6
