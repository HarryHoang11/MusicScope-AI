"""Page 08: Multi-Label Genre Classification Benchmark (Baseline vs Candidate Classifiers)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.classification.multilabel import train_and_evaluate_multilabel_suite
from src.feature_extraction.extractor import FEATURE_NAMES
from src.services.analytics_service import export_table_with_provenance
from src.visualization.plotly_charts import apply_scientific_theme

init_page(
    "Genre Classification",
    "08 · Multi-Label Genre Classification",
    "Artist-disjoint One-vs-Rest classification suite with validation threshold tuning and held-out test benchmarking.",
)

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "08_cls",
    "Real MTG-Jamendo multi-label genre training is BLOCKED until raw_30s_audio-10.tar is verified.",
)

if df_feat is not None:
    if is_synth:
        st.warning(
            "**SYNTHETIC BENCHMARK ONLY:** Results below are computed on synthetic UI/testing fixtures and **MUST NOT** "
            "be interpreted as MTG-Jamendo acoustic accuracy. Synthetic models are never saved to `models/trained/`.",
            icon="⚠️",
        )

    c1, c2, c3 = st.columns(3)
    with c1:
        top_k = st.slider("Top-K Genre Vocabulary (Train Only)", min_value=3, max_value=8, value=6)
    with c2:
        min_support = st.slider("Min Train Support per Genre", min_value=3, max_value=20, value=5)
    with c3:
        pca_opt = st.selectbox("Optional PCA Subspace Inside Pipeline", ["None (Full Scaled)", "90% Variance", "95% Variance"])

    pca_val = None if pca_opt.startswith("None") else (0.90 if "90%" in pca_opt else 0.95)
    run_btn = st.button("Run Multi-Label Classification Suite", type="primary")

    cache_key = f"cls_suite_{is_synth}_{top_k}_{min_support}_{pca_opt}"
    if run_btn or st.session_state.get("cls_cache_key") != cache_key:
        if run_btn or is_synth:
            with st.spinner("Training leak-free multi-label pipelines and tuning thresholds on validation..."):
                suite = train_and_evaluate_multilabel_suite(
                    df_feat,
                    feature_cols=list(FEATURE_NAMES),
                    top_k_labels=top_k,
                    min_train_support=min_support,
                    pca_components=pca_val,
                    allow_synthetic=is_synth,
                )
            st.session_state["cls_suite_result"] = suite
            st.session_state["cls_cache_key"] = cache_key

    suite = st.session_state.get("cls_suite_result")
    if suite is not None:
        counts = suite["partition_counts"]
        k_cols = st.columns(4)
        render_kpi_card(k_cols[0], "Train Tracks", f"{counts['train']:,}", "Scaler & vocabulary fit here")
        render_kpi_card(k_cols[1], "Validation Tracks", f"{counts['validation']:,}", "Per-label threshold tuning")
        render_kpi_card(k_cols[2], "Held-Out Test Tracks", f"{counts['test']:,}", "Single unbiased evaluation")
        render_kpi_card(k_cols[3], "Target Genres", f"{len(suite['vocabulary'])}", ", ".join(suite["vocabulary"]))

        comp_df = suite["comparison_df"].copy()
        st.markdown("#### Held-Out Test Model Comparison")
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        melted = comp_df.melt(
            id_vars=["model"],
            value_vars=["micro_f1", "macro_f1", "weighted_f1", "subset_accuracy"],
            var_name="metric",
            value_name="score",
        )
        fig = px.bar(melted, x="model", y="score", color="metric", barmode="group", text_auto=".3f")
        fig.update_yaxes(title_text="Score", range=[0, 1.05])
        fig.update_xaxes(title_text="Candidate Model")
        render_plotly_chart(
            apply_scientific_theme(fig, "Multi-Label Test Metric Comparison", f"Origin: {suite['data_origin']}"),
            key="cls_comp_bar",
        )

        st.markdown("#### Validation-Tuned Decision Thresholds")
        thresh_rows = [
            {"model": name, **{lbl: round(float(t), 3) for lbl, t in zip(suite["vocabulary"], info["thresholds"])}}
            for name, info in suite["models"].items()
        ]
        st.dataframe(pd.DataFrame(thresh_rows), use_container_width=True, hide_index=True)

        csv_bytes, _, _, _ = export_table_with_provenance(
            comp_df,
            "synthetic_classification_comparison" if is_synth else "classification_comparison",
            data_status=suite["data_origin"],
            source_dataset=suite["data_origin"],
        )
        st.download_button("Export Model Comparison CSV", data=csv_bytes, file_name="classification_comparison.csv", mime="text/csv")
