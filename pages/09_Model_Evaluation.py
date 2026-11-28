"""Page 09: Model Evaluation, Per-Label Diagnostics, PR Curves & Confusion Matrices."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_synthetic_warning_banner
from src.classification.multilabel import train_and_evaluate_multilabel_suite
from src.config import inspect_platform_status
from src.evaluation.metrics import compute_threshold_sensitivity
from src.feature_extraction.extractor import FEATURE_NAMES
from src.services.analytics_service import export_table_with_provenance, get_feature_dataset_for_page
from src.visualization.plotly_charts import PALETTE, apply_scientific_theme

init_page(
    "Model Evaluation",
    "09 · Multi-Label Model Evaluation & Error Analysis",
    "Micro/Macro/Weighted F1, Hamming Loss, per-genre confusion matrices, PR curves, and threshold sensitivity.",
)

status = inspect_platform_status()

if not status.trained_model_available:
    st.error(
        "**MODEL STATUS: NOT TRAINED | EVALUATION STATUS: NOT AVAILABLE | REASON: REAL AUDIO PILOT BLOCKED**\n\n"
        "No verified MTG-Jamendo audio models exist in `models/trained/` because `data/interim/raw_30s_audio-10.tar` "
        "is missing (`Phase 2.1 = BLOCKED`).",
        icon="🚫",
    )

suite = st.session_state.get("cls_suite_result")

if not status.trained_model_available and (suite is None or not suite.get("is_synthetic", False)):
    preview_eval = st.toggle(
        "Enable Synthetic Preview Evaluation (UI & Metric Verification Only)",
        value=False,
        key="eval_synth_toggle",
    )
    if preview_eval:
        df_synth, _, _ = get_feature_dataset_for_page(use_synthetic_preview=True)
        suite = train_and_evaluate_multilabel_suite(
            df_synth,
            feature_cols=list(FEATURE_NAMES),
            top_k_labels=6,
            min_train_support=5,
            allow_synthetic=True,
        )
        st.session_state["cls_suite_result"] = suite

if suite is None:
    st.info("Enable **Synthetic Preview Evaluation** above (or run Page 08 in Synthetic Preview Mode) to inspect interactive evaluation charts.")
else:
    if suite.get("is_synthetic", False):
        render_synthetic_warning_banner()

    model_names = list(suite["models"].keys())
    default_idx = 1 if len(model_names) > 1 else 0
    selected_model = st.selectbox("Select Model to Inspect", model_names, index=default_idx)
    eval_split = st.radio("Partition to Inspect", ["test_eval", "validation_eval"], format_func=lambda s: "Held-Out Test" if s == "test_eval" else "Validation", horizontal=True)

    res = suite["models"][selected_model][eval_split]
    agg = res["aggregate"]

    k_cols = st.columns(5)
    render_kpi_card(k_cols[0], "Micro F1", f"{agg['micro_f1']:.3f}", f"Precision {agg['micro_precision']:.3f}")
    render_kpi_card(k_cols[1], "Macro F1", f"{agg['macro_f1']:.3f}", f"Recall {agg['macro_recall']:.3f}")
    render_kpi_card(k_cols[2], "Weighted F1", f"{agg['weighted_f1']:.3f}", "Support-weighted")
    render_kpi_card(k_cols[3], "Hamming Loss", f"{agg['hamming_loss']:.3f}", "Lower is better")
    render_kpi_card(k_cols[4], "Subset Accuracy", f"{agg['subset_accuracy']:.3f}", "Exact label-set match")

    per_df = res["per_label_df"]
    st.markdown("#### Per-Genre Evaluation Report")
    st.dataframe(per_df, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        pr_curves = res["pr_curves"]
        pr_fig = go.Figure()
        for idx, (lbl, curve) in enumerate(pr_curves.items()):
            pr_fig.add_trace(
                go.Scatter(
                    x=curve["recall"],
                    y=curve["precision"],
                    mode="lines",
                    name=lbl,
                    line=dict(color=PALETTE[idx % len(PALETTE)], width=2.5),
                )
            )
        pr_fig.update_xaxes(title_text="Recall", range=[0, 1])
        pr_fig.update_yaxes(title_text="Precision", range=[0, 1.05])
        render_plotly_chart(
            apply_scientific_theme(pr_fig, f"Precision-Recall Curves — {selected_model}", f"Origin: {suite['data_origin']}"),
            key="eval_pr",
        )

    with c2:
        sel_label = st.selectbox("Per-Label 2x2 Confusion Matrix", suite["vocabulary"])
        cm = res["confusion_matrices"][sel_label]
        cm_fig = px.imshow(
            cm,
            x=["Pred 0", "Pred 1"],
            y=["True 0", "True 1"],
            text_auto=True,
            color_continuous_scale="Blues",
        )
        render_plotly_chart(
            apply_scientific_theme(cm_fig, f"Confusion Matrix: '{sel_label}'", f"Model: {selected_model}"),
            key="eval_cm",
        )

    st.markdown("#### Global Threshold Sensitivity Curve (Diagnostic Sweep)")
    df_src, is_synth, _ = get_feature_dataset_for_page(use_synthetic_preview=bool(suite.get("is_synthetic")))
    if df_src is not None:
        from src.classification.multilabel import encode_multilabel_targets, parse_genre_lists

        split_name = "test" if eval_split == "test_eval" else "validation"
        part = df_src[df_src["split"] == split_name].copy()
        Y_part, _, mask_p = encode_multilabel_targets(parse_genre_lists(part["genre_tags"]), suite["vocabulary"])
        if mask_p.any():
            X_part = part.loc[mask_p, suite["feature_columns"]]
            Y_part = Y_part[mask_p]
            pipe = suite["models"][selected_model]["pipeline"]
            scores = pipe.predict_proba(X_part) if hasattr(pipe, "predict_proba") else pipe.predict(X_part)
            sens_df = compute_threshold_sensitivity(Y_part, scores)
            sens_melt = sens_df.melt(id_vars=["threshold"], value_vars=["micro_f1", "macro_f1", "hamming_loss", "subset_accuracy"], var_name="metric", value_name="value")
            sens_fig = px.line(sens_melt, x="threshold", y="value", color="metric", markers=True)
            render_plotly_chart(
                apply_scientific_theme(sens_fig, f"Threshold Sensitivity ({split_name})", f"Origin: {suite['data_origin']}"),
                key="eval_sens",
            )

    csv_bytes, _, _, _ = export_table_with_provenance(
        per_df,
        "synthetic_per_label_evaluation" if suite.get("is_synthetic") else "per_label_evaluation",
        data_status=suite["data_origin"],
        source_dataset=suite["data_origin"],
    )
    st.download_button("Export Per-Label Metrics CSV", data=csv_bytes, file_name="per_label_evaluation.csv", mime="text/csv")
