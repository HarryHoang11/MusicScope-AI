"""Page 05: Correlation Analysis with Benjamini-Hochberg FDR Correction."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.feature_extraction.extractor import FEATURE_NAMES
from src.services.analytics_service import export_table_with_provenance
from src.statistical_analysis.correlation import (
    compute_correlation_matrices,
    compute_pairwise_correlations_fdr,
)
from src.visualization.plotly_charts import apply_scientific_theme, correlation_heatmap

init_page(
    "Correlation Analysis",
    "05 · Correlation Analysis (Pearson, Spearman & BH-FDR)",
    "Linear and monotonic feature associations with 95% confidence intervals, effect sizes, and Benjamini-Hochberg FDR correction.",
)

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "05_corr",
    "Audio feature correlation analysis awaits verified Pilot feature extraction.",
)

if df_feat is not None:
    default_feats = [
        "tempo_bpm", "onset_strength_mean", "rms_mean", "zcr_mean",
        "spectral_centroid_mean", "spectral_bandwidth_mean", "spectral_rolloff_mean",
        "spectral_contrast_mean", "mfcc_01_mean", "mfcc_02_mean", "chroma_01_mean",
    ]
    cols = st.multiselect("Select Features", list(FEATURE_NAMES), default=default_feats)
    method = st.radio("Correlation Method", ["pearson", "spearman"], horizontal=True)

    if len(cols) >= 2:
        mats = compute_correlation_matrices(df_feat, cols)
        render_plotly_chart(
            correlation_heatmap(
                mats[method],
                f"{method.title()} Correlation Matrix",
                caption=f"Origin: {origin} | Association does NOT imply causation.",
            ),
            key="corr_hm",
        )
        fdr_df = compute_pairwise_correlations_fdr(df_feat, cols, method=method)
        st.markdown("#### Pairwise Correlation Ranking (Benjamini-Hochberg FDR Adjusted)")
        st.dataframe(fdr_df, use_container_width=True, hide_index=True)

        if not fdr_df.empty:
            pair_options = [f"{r.feature_a} vs {r.feature_b}" for r in fdr_df.head(25).itertuples()]
            sel_pair = st.selectbox("Inspect Pairwise Scatterplot", pair_options)
            fa, fb = sel_pair.split(" vs ")
            sc = px.scatter(df_feat, x=fa, y=fb, color="split" if "split" in df_feat.columns else None, opacity=0.8)
            render_plotly_chart(apply_scientific_theme(sc, f"Pairwise Scatter: {fa} vs {fb}", f"Origin: {origin}"), key="corr_sc")

            csv_bytes, _, _, _ = export_table_with_provenance(
                fdr_df,
                "synthetic_correlations_fdr" if is_synth else "correlations_fdr",
                data_status=origin,
                source_dataset=origin,
            )
            st.download_button("Export Correlation Table CSV", data=csv_bytes, file_name="correlations_fdr.csv", mime="text/csv")
