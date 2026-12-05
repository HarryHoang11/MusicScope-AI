"""Trang 08: So sánh Huấn luyện Phân loại Đa nhãn Thể loại Nhạc (Baseline vs Ứng viên OVR)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.backup_datasets import render_backup_ml_section
from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.classification.multilabel import train_and_evaluate_multilabel_suite
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import METRIC_LABELS, PAGE_TEXT, rename_columns_for_display
from src.services.analytics_service import export_table_with_provenance
from src.visualization.plotly_charts import apply_scientific_theme

txt = PAGE_TEXT["08"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "08_cls",
    "Huấn luyện mô hình phân loại đa nhãn MTG-Jamendo thật hiện đang bị chặn cho tới khi raw_30s_audio-10.tar được xác minh.",
)

if df_feat is not None:
    if is_synth:
        st.warning(
            "**DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA | CHỈ LÀ KIỂM THỬ TRÊN DỮ LIỆU TỔNG HỢP (SYNTHETIC):** "
            "Các kết quả bên dưới tính trên dữ liệu giả lập kiểm thử và **TUYỆT ĐỐI KHÔNG** đại diện cho độ chính xác trên âm thanh MTG-Jamendo thật. "
            "Hệ thống từ chối lưu mô hình tổng hợp vào `models/trained/`.",
            icon="⚠️",
        )
    with st.expander("Hướng dẫn đọc các chỉ số Phân loại Đa nhãn (Micro/Macro F1, Subset Accuracy, Hamming Loss)", expanded=False):
        st.markdown(
            "- **Micro-F1:** Gộp tổng TP/FP/FN toàn tập (phản ánh hiệu năng chung có lợi cho thể loại phổ biến).\n"
            "- **Macro-F1:** Trung bình cộng F1 từng nhãn (đánh giá công bằng cả thể loại ít mẫu).\n"
            "- **Subset Accuracy:** Yêu cầu khớp 100% vector đa nhãn (rất khắt khe); **Hamming Loss:** Càng gần `0` càng tốt."
        )

    pca_labels = {
        "None (Full Scaled)": "Không nén PCA (Dùng toàn bộ không gian chuẩn hóa)",
        "90% Variance": "Nén PCA giữ 90% phương sai",
        "95% Variance": "Nén PCA giữ 95% phương sai",
    }
    c1, c2, c3 = st.columns(3)
    with c1:
        top_k = st.slider("Số thể loại mục tiêu Top-K (Chỉ lấy từ tập Train)", min_value=3, max_value=8, value=6)
    with c2:
        min_support = st.slider("Ngưỡng số mẫu tối thiểu trên tập Train", min_value=3, max_value=20, value=5)
    with c3:
        pca_opt = st.selectbox("Tùy chọn Nén PCA trong Pipeline", list(pca_labels.keys()), format_func=lambda k: pca_labels[k])

    pca_val = None if pca_opt.startswith("None") else (0.90 if "90%" in pca_opt else 0.95)
    run_btn = st.button("Chạy So sánh Phân loại Đa nhãn", type="primary")

    cache_key = f"cls_suite_{is_synth}_{top_k}_{min_support}_{pca_opt}"
    if run_btn or st.session_state.get("cls_cache_key") != cache_key:
        if run_btn or is_synth:
            with st.spinner("Đang huấn luyện các pipeline đa nhãn chống rò rỉ và tinh chỉnh ngưỡng trên tập validation..."):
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
        render_kpi_card(k_cols[0], "Bản nhạc Huấn luyện (Train)", f"{counts['train']:,}", "Chỉ khớp Scaler & từ vựng nhãn tại đây")
        render_kpi_card(k_cols[1], "Bản nhạc Kiểm định (Validation)", f"{counts['validation']:,}", "Dùng tinh chỉnh ngưỡng quyết định")
        render_kpi_card(k_cols[2], "Bản nhạc Kiểm thử (Test)", f"{counts['test']:,}", "Đánh giá độc lập 1 lần duy nhất")
        render_kpi_card(k_cols[3], "Số Thể loại Mục tiêu", f"{len(suite['vocabulary'])}", ", ".join(suite["vocabulary"]))

        comp_df = suite["comparison_df"].copy()
        st.markdown("#### Bảng So sánh Hiệu năng Mô hình trên Tập Kiểm thử (Test)")
        st.dataframe(rename_columns_for_display(comp_df), use_container_width=True, hide_index=True)

        melted = comp_df.melt(
            id_vars=["model"],
            value_vars=["micro_f1", "macro_f1", "weighted_f1", "subset_accuracy"],
            var_name="chỉ số",
            value_name="điểm số",
        )
        melted["chỉ số"] = melted["chỉ số"].map(lambda m: METRIC_LABELS.get(m, m))
        fig = px.bar(
            melted,
            x="model",
            y="điểm số",
            color="chỉ số",
            barmode="group",
            text_auto=".3f",
            labels={"model": "Mô hình ứng viên", "điểm số": "Giá trị chỉ số", "chỉ số": "Chỉ số đánh giá"},
        )
        fig.update_yaxes(title_text="Giá trị chỉ số", range=[0, 1.05])
        fig.update_xaxes(title_text="Mô hình ứng viên")
        render_plotly_chart(
            apply_scientific_theme(fig, "So sánh Các chỉ số Đánh giá Đa nhãn (Tập Test)", f"Nguồn: {origin}"),
            key="cls_comp_bar",
        )

        st.markdown("#### Ngưỡng Quyết định Tối ưu trên Tập Validation cho Từng Thể loại")
        thresh_rows = [
            {"Mô hình": name, **{lbl: round(float(t), 3) for lbl, t in zip(suite["vocabulary"], info["thresholds"])}}
            for name, info in suite["models"].items()
        ]
        st.dataframe(pd.DataFrame(thresh_rows), use_container_width=True, hide_index=True)

        csv_bytes, _, _, _ = export_table_with_provenance(
            comp_df,
            "synthetic_classification_comparison" if is_synth else "classification_comparison",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Tải xuống Bảng So sánh Mô hình CSV", data=csv_bytes, file_name="classification_comparison.csv", mime="text/csv")

render_backup_ml_section(mode="classification")
