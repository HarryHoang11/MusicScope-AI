"""Page 06: Unsupervised K-Means Clustering (feature-only fitting, post-hoc genre inspection)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.clustering.kmeans_pipeline import (
    analyze_posthoc_genre_composition,
    fit_kmeans_clustering,
    run_kmeans_k_sweep,
)
from src.dimensionality_reduction.pca_pipeline import fit_pca_analysis
from src.feature_extraction.extractor import FEATURE_NAMES
from src.services.analytics_service import export_table_with_provenance
from src.visualization.plotly_charts import (
    apply_scientific_theme,
    bar_distribution,
    kmeans_elbow_and_silhouette,
    pca_scatter_2d_or_3d,
)

init_page(
    "K-Means Clustering",
    "06 · Unsupervised K-Means Acoustic Clustering",
    "Feature-only clustering with Elbow & Silhouette validation, centroid profiling, and strictly post-hoc genre inspection.",
)

st.info(
    "**Leakage Firewall:** Genre labels (`genre_tags`) and split columns are stripped before K-Means fitting "
    "and only overlaid **after** cluster assignment for descriptive interpretation.",
    icon="🛡️",
)

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "06_kmeans",
    "K-Means clustering requires verified extracted Pilot audio features.",
)

if df_feat is not None:
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        default_cols = [c for c in FEATURE_NAMES if not c.endswith("_std")][:18]
        selected_cols = st.multiselect("Clustering Feature Space", list(FEATURE_NAMES), default=default_cols)
    with c2:
        k_choice = st.slider("Selected Clusters (K)", min_value=2, max_value=8, value=4)
    with c3:
        train_only = st.checkbox("Fit on train split only", value=True)

    if len(selected_cols) < 2:
        st.warning("Select at least 2 numeric features for K-Means clustering.")
    else:
        work_df = (
            df_feat[df_feat["split"] == "train"].copy()
            if train_only and "split" in df_feat.columns
            else df_feat.copy()
        )
        X_df = work_df[selected_cols]

        sweep_df, _ = run_kmeans_k_sweep(X_df, k_values=list(range(2, min(9, len(work_df)))))
        fit_res = fit_kmeans_clustering(X_df, n_clusters=k_choice)

        k_cols = st.columns(4)
        render_kpi_card(k_cols[0], "Tracks Clustered", f"{len(work_df):,}", "Train partition" if train_only else "All loaded")
        render_kpi_card(k_cols[1], "Selected K", f"{k_choice}", "Zero genre labels used")
        render_kpi_card(k_cols[2], "Silhouette Score", f"{fit_res['silhouette_score']:.3f}", "Higher is tighter [-1, 1]")
        render_kpi_card(k_cols[3], "Davies-Bouldin Index", f"{fit_res['davies_bouldin_index']:.3f}", "Lower is better")

        left, right = st.columns([3, 2])
        with left:
            render_plotly_chart(
                kmeans_elbow_and_silhouette(sweep_df, caption=f"Origin: {origin}"),
                key="km_sweep",
            )
        with right:
            size_df = fit_res["size_distribution"].copy()
            size_df["cluster_label"] = "Cluster " + size_df["cluster"].astype(str)
            render_plotly_chart(
                bar_distribution(
                    size_df,
                    "cluster_label",
                    "track_count",
                    "Cluster Size Distribution",
                    "Cluster",
                    "Tracks",
                    caption=f"Origin: {origin}",
                    color_col="cluster_label",
                ),
                key="km_sizes",
            )

        pca_vis = fit_pca_analysis(X_df, n_components=2)
        evr = pca_vis["variance_df"]["explained_variance_ratio"].to_numpy()
        hover_cols = [c for c in ["track_id", "genre_tags", "tempo_bpm", "rms_mean"] if c in work_df.columns]
        render_plotly_chart(
            pca_scatter_2d_or_3d(
                pca_vis["Z_train"],
                pd.Series([f"Cluster {c}" for c in fit_res["labels"]], index=work_df.index),
                hover_df=work_df[hover_cols] if hover_cols else None,
                n_dims=2,
                variance_ratios=evr,
                title=f"Cluster Projection onto PCA 2D Space (K={k_choice})",
                caption=f"Origin: {origin} | Unsupervised fit followed by PCA visualization",
            ),
            key="km_pca_scatter",
        )

        st.markdown("#### Standardized Cluster Centroid Profiles (Z-Scores)")
        centroids = fit_res["centroids_scaled"].copy()
        centroids.index = [f"Cluster {i}" for i in centroids.index]
        hm = px.imshow(
            centroids,
            color_continuous_scale="RdBu_r",
            zmin=-2.0,
            zmax=2.0,
            aspect="auto",
            labels=dict(x="Audio Feature", y="Cluster", color="Mean Z-Score"),
        )
        render_plotly_chart(apply_scientific_theme(hm, "Cluster Centroid Feature Signatures", f"Origin: {origin}", height=360), key="km_centroids")

        if "genre_tags" in work_df.columns:
            st.markdown("#### Post-Hoc Genre Composition by Cluster (% Row Share)")
            posthoc = analyze_posthoc_genre_composition(fit_res["labels"], work_df["genre_tags"], top_n_genres=8)
            if not posthoc.empty:
                posthoc.index = [f"Cluster {i}" for i in posthoc.index]
                st.dataframe(posthoc, use_container_width=True)

        clustered_export = work_df[[c for c in ["track_id", "artist_id", "split", "genre_tags"] if c in work_df.columns]].copy()
        clustered_export["cluster_id"] = fit_res["labels"]
        clustered_export["silhouette_sample"] = fit_res["silhouette_samples"]
        csv_bytes, _, _, _ = export_table_with_provenance(
            clustered_export,
            "synthetic_kmeans_assignments" if is_synth else "kmeans_assignments",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Export Cluster Assignments CSV", data=csv_bytes, file_name="kmeans_assignments.csv", mime="text/csv")
