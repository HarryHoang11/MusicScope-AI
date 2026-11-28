"""High-resolution static Matplotlib/Seaborn scientific charts for verified outputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def _style_ax(ax: plt.Axes, title: str, xlabel: str, ylabel: str, source: str, caption: str) -> None:
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.28)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.figure.text(
        0.01,
        0.01,
        f"Source: {source} | {caption}",
        fontsize=8,
        color="#475569",
    )


def save_verified_metadata_charts(
    catalog_df: pd.DataFrame,
    license_counts: dict[str, int],
    output_dir: Path,
) -> list[Path]:
    """Generate ONLY charts backed 100% by verified MTG-Jamendo metadata & license manifests."""
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    saved: list[Path] = []

    # 1. Dataset Overview Funnel (Real verified counts)
    funnel_labels = [
        "Official Autotagging\nMetadata",
        "Genre Subset\n(split-0)",
        "License Eligible\n(Non-ND CC)",
        "Pilot Candidates\n(Bucket 10)",
        "Local Audio\nDecoded",
    ]
    funnel_values = [
        len(catalog_df),
        int((catalog_df["split"].isin(["train", "validation", "test"]) & (catalog_df["n_genre_tags"] > 0)).sum()),
        int((catalog_df["eligibility_decision"] == "ELIGIBLE").sum()),
        int(catalog_df["is_pilot_candidate"].sum()),
        int(catalog_df["audio_available_locally"].sum()),
    ]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    bars = ax.bar(funnel_labels, funnel_values, color=["#0EA5E9", "#6366F1", "#14B8A6", "#F59E0B", "#EF4444"])
    for bar, val in zip(bars, funnel_values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + max(funnel_values) * 0.015, f"{val:,}", ha="center", fontsize=9)
    _style_ax(
        ax,
        "MTG-Jamendo Data & Audio Availability Funnel (Verified State)",
        "Pipeline Stage",
        "Track Count (tracks)",
        "MTG-Jamendo commit cafd8e20c2",
        "Real audio decoding remains BLOCKED (0 tracks) pending archive acquisition.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p1 = output_dir / "01_dataset_overview.png"
    fig.savefig(p1, dpi=200)
    plt.close(fig)
    saved.append(p1)

    # 2. Top 20 Genre Distribution
    genres_exploded = catalog_df["genre_tags"].loc[catalog_df["genre_tags"] != ""].str.split("|").explode()
    top_genres = genres_exploded.value_counts().head(20).sort_values()
    fig, ax = plt.subplots(figsize=(9, 6.2))
    top_genres.plot(kind="barh", ax=ax, color="#0EA5E9")
    _style_ax(
        ax,
        "Top 20 Genre Tags in MTG-Jamendo (n=55,609 tracks)",
        "Assigned Track Count (tracks)",
        "Genre Tag",
        "raw_30s_cleantags_50artists.tsv",
        "Uploader-provided multi-label genre annotations.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p2 = output_dir / "02_genre_distribution.png"
    fig.savefig(p2, dpi=200)
    plt.close(fig)
    saved.append(p2)

    # 3. Artist Track-Count Distribution
    artist_counts = catalog_df["artist_id"].value_counts()
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    sns.histplot(artist_counts.clip(upper=60), bins=30, ax=ax, color="#8B5CF6")
    _style_ax(
        ax,
        f"Track Count per Artist Distribution (n={len(artist_counts):,} unique artists)",
        "Tracks per Artist (clipped at 60 for visibility)",
        "Number of Artists",
        "raw_30s_cleantags_50artists.tsv",
        "Long-tail artist productivity motivates strict artist-disjoint splitting.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p3 = output_dir / "03_artist_distribution.png"
    fig.savefig(p3, dpi=200)
    plt.close(fig)
    saved.append(p3)

    # 4. License Audit Distribution (55,701 entries)
    lic_s = pd.Series(license_counts).sort_values(ascending=True)
    colors = ["#EF4444" if ("ND" in idx or idx in ("Other", "Missing")) else "#14B8A6" for idx in lic_s.index]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    lic_s.plot(kind="barh", ax=ax, color=colors)
    _style_ax(
        ax,
        "Complete Per-Track Creative Commons License Breakdown (n=55,701)",
        "Track Count (tracks)",
        "License Category",
        "audio_licenses.txt",
        "Teal: ELIGIBLE for non-commercial research; Red: REQUIRES_REVIEW / EXCLUDED.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p4 = output_dir / "04_license_distribution.png"
    fig.savefig(p4, dpi=200)
    plt.close(fig)
    saved.append(p4)

    # 5. Instrument & Mood/Theme Tag Frequency
    inst_top = catalog_df["instrument_tags"].loc[catalog_df["instrument_tags"] != ""].str.split("|").explode().value_counts().head(12).sort_values()
    mood_top = catalog_df["mood_theme_tags"].loc[catalog_df["mood_theme_tags"] != ""].str.split("|").explode().value_counts().head(12).sort_values()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    inst_top.plot(kind="barh", ax=ax1, color="#0EA5E9")
    ax1.set_title("Top 12 Instrument Tags", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Track Count")
    mood_top.plot(kind="barh", ax=ax2, color="#8B5CF6")
    ax2.set_title("Top 12 Mood/Theme Tags", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Track Count")
    fig.suptitle("Non-Genre Tag Distributions (MTG-Jamendo Metadata)", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.01, "Source: raw_30s_cleantags_50artists.tsv (41 instrument, 59 mood/theme tags)", fontsize=8, color="#475569")
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    p5 = output_dir / "05_tag_frequency.png"
    fig.savefig(p5, dpi=200)
    plt.close(fig)
    saved.append(p5)

    # 6. Multi-label Genre Cardinality Distribution
    ml_counts = catalog_df.loc[catalog_df["n_genre_tags"] > 0, "n_genre_tags"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.bar(ml_counts.index.astype(str), ml_counts.values, color="#14B8A6")
    for b, v in zip(bars, ml_counts.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 300, f"{v:,}", ha="center", fontsize=8.5)
    _style_ax(
        ax,
        "Genre Tags per Track Cardinality (n=55,215 genre-tagged tracks)",
        "Number of Genre Tags Assigned to a Track",
        "Track Count (tracks)",
        "raw_30s_cleantags_50artists.tsv",
        "78.8% of genre-tagged tracks carry >=2 genre tags, validating multi-label formulation.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p6 = output_dir / "06_multilabel_distribution.png"
    fig.savefig(p6, dpi=200)
    plt.close(fig)
    saved.append(p6)

    return saved


def save_feature_analysis_pngs(
    df: pd.DataFrame,
    feature_cols: list[str],
    corr_df: pd.DataFrame,
    sweep_df: pd.DataFrame,
    pca_res: dict[str, Any],
    output_dir: Path,
    source_label: str,
) -> list[Path]:
    """Generate static feature/clustering/PCA PNGs (for verified real data or isolated test output)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    # Correlation heatmap
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(corr_df.iloc[:15, :15], cmap="RdBu_r", vmin=-1, vmax=1, ax=ax)
    _style_ax(ax, "Feature Correlation Heatmap (Top 15 Features)", "Feature", "Feature", source_label, "Pearson correlation matrix")
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p_corr = output_dir / "correlation_heatmap.png"
    fig.savefig(p_corr, dpi=200)
    plt.close(fig)
    saved.append(p_corr)

    # K-Means Elbow & Silhouette
    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.plot(sweep_df["k"], sweep_df["inertia"], marker="o", color="#0EA5E9", label="Inertia")
    ax1.set_ylabel("Inertia (WCSS)", color="#0EA5E9")
    ax2 = ax1.twinx()
    ax2.plot(sweep_df["k"], sweep_df["silhouette_score"], marker="s", linestyle="--", color="#8B5CF6", label="Silhouette")
    ax2.set_ylabel("Silhouette Score", color="#8B5CF6")
    _style_ax(ax1, "K-Means Elbow & Silhouette Survey", "Number of Clusters (K)", "Inertia (WCSS)", source_label, "Unsupervised K survey")
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p_km = output_dir / "kmeans_elbow_silhouette.png"
    fig.savefig(p_km, dpi=200)
    plt.close(fig)
    saved.append(p_km)

    # PCA Scree
    vdf = pca_res["variance_df"].head(15)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(vdf["component"], vdf["explained_variance_ratio"] * 100.0, color="#14B8A6", label="Individual %")
    ax.plot(vdf["component"], vdf["cumulative_variance_ratio"] * 100.0, marker="o", color="#F59E0B", label="Cumulative %")
    ax.legend()
    _style_ax(ax, "PCA Explained Variance Scree Plot", "Component", "Variance (%)", source_label, "StandardScaler + PCA")
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p_pca = output_dir / "pca_scree.png"
    fig.savefig(p_pca, dpi=200)
    plt.close(fig)
    saved.append(p_pca)

    return saved
