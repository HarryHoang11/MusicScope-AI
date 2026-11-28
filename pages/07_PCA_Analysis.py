"""Page 07: Leak-Free Principal Component Analysis (PCA) & Feature Space Compression."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.dimensionality_reduction.pca_pipeline import compare_kmeans_before_after_pca, fit_pca_analysis
from src.feature_extraction.extractor import FEATURE_NAMES
from src.services.analytics_service import export_table_with_provenance
from src.visualization.plotly_charts import (
    apply_scientific_theme,
    pca_scree_plot,
    pca_scatter_2d_or_3d,
)

init_page(
    "PCA Analysis",
    "07 · Principal Component Analysis (PCA)",
    "Train-only scaler & PCA fitting with cumulative variance diagnostics, component loadings, and 2D/3D acoustic projection.",
)

st.info(
    "**Split Integrity:** StandardScaler and PCA are fit strictly on the `train` partition, then applied via "
    "`.transform()` to `validation` and `test` partitions without refitting.",
    icon="🛡️",
)

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "07_pca",
    "PCA feature compression awaits verified extracted Pilot audio features.",
)

if df_feat is not None:
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        selected_cols = st.multiselect("Input Acoustic Features", list(FEATURE_NAMES), default=list(FEATURE_NAMES)[:24])
    with c2:
        view_dims = st.radio("Scatter Dimensions", [2, 3], horizontal=True)
    with c3:
        color_mode = st.selectbox("Color Projection By", ["split", "primary_genre"], index=0)

    if len(selected_cols) < 3:
        st.warning("Select at least 3 features to compute 2D/3D PCA projections.")
    else:
        has_split = "split" in df_feat.columns
        train_df = df_feat[df_feat["split"] == "train"].copy() if has_split else df_feat.copy()
        eval_df = df_feat[df_feat["split"] != "train"].copy() if has_split else pd.DataFrame()

        pca_res = fit_pca_analysis(
            train_df[selected_cols],
            n_components=None,
            X_eval_df=eval_df[selected_cols] if not eval_df.empty else None,
        )
        var_df = pca_res["variance_df"]
        thresh = pca_res["variance_thresholds"]
        evr = var_df["explained_variance_ratio"].to_numpy()

        k_cols = st.columns(4)
        render_kpi_card(k_cols[0], "Input Features", f"{len(selected_cols)}", f"Train rows: {len(train_df):,}")
        render_kpi_card(k_cols[1], "80% Variance PCs", f"{thresh['n_components_80pct']}", "Compact subspace")
        render_kpi_card(k_cols[2], "90% Variance PCs", f"{thresh['n_components_90pct']}", "Target compression")
        render_kpi_card(k_cols[3], "95% Variance PCs", f"{thresh['n_components_95pct']}", "High-fidelity subspace")

        render_plotly_chart(pca_scree_plot(var_df, caption=f"Origin: {origin} | Fit on train split"), key="pca_scree")

        if color_mode == "primary_genre" and "genre_tags" in train_df.columns:
            color_series = train_df["genre_tags"].fillna("unknown").astype(str).str.split("|").str[0]
        elif has_split:
            color_series = train_df["split"]
        else:
            color_series = pd.Series(["track"] * len(train_df), index=train_df.index)

        hover_cols = [c for c in ["track_id", "genre_tags", "tempo_bpm", "rms_mean"] if c in train_df.columns]
        render_plotly_chart(
            pca_scatter_2d_or_3d(
                pca_res["Z_train"],
                color_series,
                hover_df=train_df[hover_cols] if hover_cols else None,
                n_dims=view_dims,
                variance_ratios=evr,
                title=f"Train Partition {view_dims}D PCA Projection",
                caption=f"Origin: {origin}",
            ),
            key="pca_proj",
        )

        st.markdown("#### Feature Loadings Matrix (First 4 Principal Components)")
        top_pcs = [c for c in ["PC1", "PC2", "PC3", "PC4"] if c in pca_res["loadings_df"].columns]
        load_sub = pca_res["loadings_df"][top_pcs]
        hm = px.imshow(
            load_sub.T,
            color_continuous_scale="RdBu_r",
            zmin=-0.6,
            zmax=0.6,
            aspect="auto",
            labels=dict(x="Audio Feature", y="Component", color="Loading"),
        )
        render_plotly_chart(apply_scientific_theme(hm, "PCA Component Loadings Heatmap", f"Origin: {origin}", height=340), key="pca_load_hm")

        st.markdown("#### K-Means Before vs After PCA Compression (90% Variance Target)")
        bench = compare_kmeans_before_after_pca(train_df[selected_cols], n_clusters=4, pca_variance=0.90)
        st.dataframe(pd.DataFrame([bench]), use_container_width=True, hide_index=True)

        csv_bytes, _, _, _ = export_table_with_provenance(
            var_df,
            "synthetic_pca_variance" if is_synth else "pca_variance",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Export PCA Explained Variance CSV", data=csv_bytes, file_name="pca_variance.csv", mime="text/csv")
