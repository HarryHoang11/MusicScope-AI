"""Trang 09: Đánh giá Mô hình Đa nhãn, Ma trận Nhầm lẫn & Đường cong PR."""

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
from src.evaluation.experiment_tracking import build_experiment_record
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import METRIC_LABELS, PAGE_TEXT, STATUS_TEXT, rename_columns_for_display
from src.services.analytics_service import export_table_with_provenance, get_feature_dataset_for_page
from src.visualization.plotly_charts import PALETTE, apply_scientific_theme

txt = PAGE_TEXT["09"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

status = inspect_platform_status()

if not status.trained_model_available:
    st.error(
        f"**{STATUS_TEXT['MODEL_BLOCKED_FULL']}**\n\n"
        "Hiện chưa có bất kỳ mô hình MTG-Jamendo thật nào đã xác minh trong `models/trained/` vì tệp "
        "`data/interim/raw_30s_audio-10.tar` chưa tồn tại (`Cổng Phase 2.1: ĐANG BỊ CHẶN`).",
        icon="🚫",
    )

suite = st.session_state.get("cls_suite_result")

if not status.trained_model_available and (suite is None or not suite.get("is_synthetic", False)):
    preview_eval = st.toggle(
        "Bật Chế độ Đánh giá Xem trước trên Dữ liệu Tổng hợp (Chỉ kiểm thử giao diện & chỉ số)",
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
    st.info("Hãy bật **Chế độ Đánh giá Xem trước trên Dữ liệu Tổng hợp** ở trên (hoặc chạy Trang 08) để xem biểu đồ chẩn đoán chi tiết.")
else:
    is_synth_run = bool(suite.get("is_synthetic", False))
    origin_label = STATUS_TEXT["SYNTHETIC_ORIGIN"] if is_synth_run else "DỮ LIỆU PILOT MTG-JAMENDO ĐÃ XÁC MINH"
    if is_synth_run:
        render_synthetic_warning_banner()

    model_names = list(suite["models"].keys())
    default_idx = 1 if len(model_names) > 1 else 0
    selected_model = st.selectbox("Chọn Mô hình cần Kiểm tra Chi tiết", model_names, index=default_idx)
    eval_split = st.radio(
        "Chọn Tập Dữ liệu Đánh giá",
        ["test_eval", "validation_eval"],
        format_func=lambda s: "Tập Kiểm thử Độc lập (Test)" if s == "test_eval" else "Tập Kiểm định (Validation)",
        horizontal=True,
    )

    res = suite["models"][selected_model][eval_split]
    agg = res["aggregate"]

    # Keep preview metrics useful for engineering while preventing synthetic or
    # unverified runs from being presented as production evaluation evidence.
    experiment_metrics = {
        key: agg[key]
        for key in (
            "micro_precision", "micro_recall", "micro_f1",
            "macro_precision", "macro_recall", "macro_f1",
            "weighted_f1", "hamming_loss", "subset_accuracy",
        )
        if key in agg
    }
    experiment_record = build_experiment_record(
        model_name=selected_model,
        metrics=experiment_metrics,
        split_name="test" if eval_split == "test_eval" else "validation",
        is_synthetic=is_synth_run,
        audio_verified=status.audio_status == "VERIFIED",
        dataset_fingerprint=None,
        model_artifact_verified=False,
    )
    with st.expander("Nguồn gốc & điều kiện hợp lệ của kết quả đánh giá", expanded=False):
        if experiment_record["production_evaluation_eligible"]:
            st.success("Kết quả đủ điều kiện đánh giá production.")
        else:
            st.warning(
                "Kết quả hiện chỉ phục vụ thử nghiệm/kỹ thuật; chưa đủ bằng chứng "
                "để công nhận là đánh giá mô hình production."
            )
        st.json(experiment_record)

    k_cols = st.columns(5)
    render_kpi_card(k_cols[0], "Điểm F1 Micro", f"{agg['micro_f1']:.3f}", f"Độ chính xác Micro: {agg['micro_precision']:.3f}")
    render_kpi_card(k_cols[1], "Điểm F1 Macro", f"{agg['macro_f1']:.3f}", f"Độ bao phủ Macro: {agg['macro_recall']:.3f}")
    render_kpi_card(k_cols[2], "Điểm F1 Có trọng số", f"{agg['weighted_f1']:.3f}", "Tính theo tỷ trọng số mẫu")
    render_kpi_card(k_cols[3], "Tổn thất Hamming", f"{agg['hamming_loss']:.3f}", "Càng thấp càng tốt")
    render_kpi_card(k_cols[4], "Khớp Toàn tập Nhãn", f"{agg['subset_accuracy']:.3f}", "Dự đoán đúng 100% nhãn")

    per_df = res["per_label_df"]
    st.markdown("#### Báo cáo Đánh giá Từng Thể loại Nhạc")
    st.dataframe(rename_columns_for_display(per_df), use_container_width=True, hide_index=True)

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
        pr_fig.update_xaxes(title_text="Độ bao phủ (Recall)", range=[0, 1])
        pr_fig.update_yaxes(title_text="Độ chính xác dự đoán (Precision)", range=[0, 1.05])
        render_plotly_chart(
            apply_scientific_theme(pr_fig, f"Đường cong Precision–Recall — {selected_model}", f"Nguồn: {origin_label}"),
            key="eval_pr",
        )

    with c2:
        sel_label = st.selectbox("Xem Ma trận Nhầm lẫn 2x2 theo Thể loại", suite["vocabulary"])
        cm = res["confusion_matrices"][sel_label]
        cm_fig = px.imshow(
            cm,
            x=["Dự đoán: Không (0)", "Dự đoán: Có (1)"],
            y=["Thực tế: Không (0)", "Thực tế: Có (1)"],
            text_auto=True,
            color_continuous_scale="Blues",
            labels=dict(color="Số bản nhạc"),
        )
        render_plotly_chart(
            apply_scientific_theme(cm_fig, f"Ma trận Nhầm lẫn Thể loại '{sel_label}'", f"Mô hình: {selected_model}"),
            key="eval_cm",
        )

    st.markdown("#### Độ nhạy Ngưỡng Quyết định Toàn cục (Khảo sát Chẩn đoán)")
    df_src, _, _ = get_feature_dataset_for_page(use_synthetic_preview=is_synth_run)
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
            sens_melt = sens_df.melt(
                id_vars=["threshold"],
                value_vars=["micro_f1", "macro_f1", "hamming_loss", "subset_accuracy"],
                var_name="chỉ số",
                value_name="giá trị",
            )
            sens_melt["chỉ số"] = sens_melt["chỉ số"].map(lambda m: METRIC_LABELS.get(m, m))
            sens_fig = px.line(
                sens_melt,
                x="threshold",
                y="giá trị",
                color="chỉ số",
                markers=True,
                labels={"threshold": "Ngưỡng xác suất", "giá trị": "Điểm số", "chỉ số": "Chỉ số"},
            )
            render_plotly_chart(
                apply_scientific_theme(sens_fig, f"Độ nhạy Ngưỡng ({split_name})", f"Nguồn: {origin_label}"),
                key="eval_sens",
            )

    csv_bytes, _, _, _ = export_table_with_provenance(
        per_df,
        "synthetic_per_label_evaluation" if is_synth_run else "per_label_evaluation",
        data_status=origin_label,
        source_dataset=origin_label,
    )
    st.download_button("Tải xuống Báo cáo Từng Thể loại CSV", data=csv_bytes, file_name="per_label_evaluation.csv", mime="text/csv")
