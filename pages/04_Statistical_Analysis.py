"""Page 04: Statistical Analysis (Descriptive, Inferential, Exploratory)."""

from __future__ import annotations

import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.feature_extraction.extractor import FEATURE_NAMES, get_feature_catalog_df
from src.services.analytics_service import export_table_with_provenance
from src.statistical_analysis.stats import (
    compare_groups_nonparametric,
    compute_descriptive_statistics,
    run_normality_checks,
)
from src.visualization.plotly_charts import feature_distribution_plot

init_page(
    "Statistical Analysis",
    "04 · Statistical Analysis (Descriptive & Inferential)",
    "Summary statistics (Mean, Median, Mode, Std, Variance, Quartiles, IQR, Skewness, Kurtosis, Outliers) and group comparisons.",
)

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "04_stats",
    "Statistical analysis of MTG-Jamendo audio descriptors requires verified Pilot audio extraction.",
)

if df_feat is not None:
    selected_cols = st.multiselect(
        "Select Features for Statistical Summary",
        list(FEATURE_NAMES),
        default=["tempo_bpm", "rms_mean", "zcr_mean", "spectral_centroid_mean", "spectral_bandwidth_mean", "spectral_rolloff_mean", "mfcc_01_mean"],
    )
    if selected_cols:
        desc_df = compute_descriptive_statistics(df_feat, selected_cols)
        st.markdown("#### Descriptive Statistics (Exploratory & Distributional)")
        st.dataframe(desc_df, use_container_width=True, hide_index=True)

        norm_df = run_normality_checks(df_feat, selected_cols)
        if not norm_df.empty:
            st.markdown("#### Normality Checks (Inferential)")
            st.dataframe(norm_df, use_container_width=True, hide_index=True)

        col1, col2 = st.columns(2)
        with col1:
            plot_feat = st.selectbox("Feature to Visualize", selected_cols)
            plot_kind = st.selectbox("Chart Type", ["histogram", "boxplot", "violin"])
        with col2:
            split_group = st.checkbox("Compare across Partition (`split`)", value=True)
        unit_map = dict(zip(get_feature_catalog_df()["name"], get_feature_catalog_df()["unit"]))
        render_plotly_chart(
            feature_distribution_plot(
                df_feat,
                plot_feat,
                unit=unit_map.get(plot_feat, "units"),
                kind=plot_kind,
                group_col="split" if split_group and "split" in df_feat.columns else None,
                caption=f"Origin: {origin}",
            ),
            key="stat_plot",
        )
        if "split" in df_feat.columns:
            kw = compare_groups_nonparametric(df_feat, plot_feat, "split")
            st.markdown("#### Non-Parametric Group Comparison (Kruskal-Wallis)")
            st.json(kw)

        csv_bytes, _, _, _ = export_table_with_provenance(
            desc_df,
            "synthetic_descriptive_stats" if is_synth else "descriptive_stats",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Export Descriptive Stats CSV", data=csv_bytes, file_name="descriptive_stats.csv", mime="text/csv")
