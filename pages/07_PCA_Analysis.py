"""Trang 07: Phân tích Thành phần Chính (PCA) & Giảm chiều Không gian Đặc trưng."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from dashboard.components.status import render_empty_state
from src.dimensionality_reduction.pca_pipeline import compare_kmeans_before_after_pca, fit_pca_analysis
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import PAGE_TEXT, rename_columns_for_display
from src.services.analytics_service import build_csv_export_bytes
from src.visualization.plotly_charts import (
    apply_scientific_theme,
    pca_scree_plot,
    pca_scatter_2d_or_3d,
)

txt = PAGE_TEXT["07"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

st.info(
    "**Toàn vẹn Tập chia:** Bộ chuẩn hóa `StandardScaler` và `PCA` chỉ khớp trên tập `train`, sau đó dùng `.transform()` "
    "áp dụng sang tập `validation` và `test` mà tuyệt đối không khớp lại.",
    icon="🛡️",
)
with st.expander("Hướng dẫn đọc biểu đồ Scree & Trọng số tải (Lưu ý: PCA không phải phân loại)", expanded=False):
    st.markdown(
        "- **PCA là kỹ thuật giảm chiều không giám sát**, hoàn toàn **không phải thuật toán phân loại** và không dự đoán nhãn thể loại.\n"
        "- Trọng số tải (**Loadings**) cho biết đặc trưng nào đóng góp mạnh vào trục `PC1`, `PC2`; điểm chiếu gần nhau phản ánh cấu trúc tương đồng trên tập tổng hợp minh họa."
    )

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "07_pca",
    "Giảm chiều PCA đang chờ bộ đặc trưng âm thanh Pilot thật được giải mã.",
)

if df_feat is not None:
    color_labels = {"split": "Tập chia (split)", "primary_genre": "Thể loại chính (hậu nghiệm)"}
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        selected_cols = st.multiselect("Chọn Đặc trưng Âm học Đầu vào", list(FEATURE_NAMES), default=list(FEATURE_NAMES)[:24])
    with c2:
        view_dims = st.radio("Số chiều Biểu đồ Phân tán", [2, 3], format_func=lambda d: f"{d}D", horizontal=True)
    with c3:
        color_mode = st.selectbox("Tô màu Điểm Chiếu theo", ["split", "primary_genre"], format_func=lambda k: color_labels[k], index=0)

    if len(selected_cols) < 3:
        render_empty_state(
            "Chưa đủ đặc trưng để chiếu PCA",
            "Hãy chọn ít nhất 3 đặc trưng âm học để tính và trực quan hóa không gian 2D/3D.",
        )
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
        render_kpi_card(k_cols[0], "Số Đặc trưng Đầu vào", f"{len(selected_cols)}", f"Số bản nhạc train: {len(train_df):,}")
        render_kpi_card(k_cols[1], "Số PC đạt 80% Phương sai", f"{thresh['n_components_80pct']}", "Không gian nén gọn")
        render_kpi_card(k_cols[2], "Số PC đạt 90% Phương sai", f"{thresh['n_components_90pct']}", "Ngưỡng nén mục tiêu")
        render_kpi_card(k_cols[3], "Số PC đạt 95% Phương sai", f"{thresh['n_components_95pct']}", "Độ trung thực cao")

        render_plotly_chart(pca_scree_plot(var_df, caption=f"Nguồn: {origin} | Khớp trên tập train"), key="pca_scree")

        if color_mode == "primary_genre" and "genre_tags" in train_df.columns:
            color_series = train_df["genre_tags"].fillna("chưa rõ").astype(str).str.split("|").str[0]
        elif has_split:
            color_series = train_df["split"]
        else:
            color_series = pd.Series(["bản nhạc"] * len(train_df), index=train_df.index)

        hover_cols = [c for c in ["track_id", "genre_tags", "tempo_bpm", "rms_mean"] if c in train_df.columns]
        render_plotly_chart(
            pca_scatter_2d_or_3d(
                pca_res["Z_train"],
                color_series,
                hover_df=train_df[hover_cols] if hover_cols else None,
                n_dims=view_dims,
                variance_ratios=evr,
                title=f"Phép chiếu PCA {view_dims}D trên Tập Huấn luyện (Train)",
                caption=f"Nguồn: {origin}",
            ),
            key="pca_proj",
        )

        st.markdown("#### Ma trận Trọng số Tải Đặc trưng (4 Thành phần Chính Đầu tiên)")
        top_pcs = [c for c in ["PC1", "PC2", "PC3", "PC4"] if c in pca_res["loadings_df"].columns]
        load_sub = pca_res["loadings_df"][top_pcs]
        hm = px.imshow(
            load_sub.T,
            color_continuous_scale="RdBu_r",
            zmin=-0.6,
            zmax=0.6,
            aspect="auto",
            labels=dict(x="Đặc trưng âm thanh", y="Thành phần chính", color="Trọng số tải (Loading)"),
        )
        render_plotly_chart(apply_scientific_theme(hm, "Bản đồ nhiệt Trọng số Tải Thành phần Chính PCA", f"Nguồn: {origin}", height=340), key="pca_load_hm")

        st.markdown("#### So sánh Phân cụm K-Means Trước và Sau khi Giảm chiều PCA (Giữ 90% Phương sai)")
        bench = compare_kmeans_before_after_pca(train_df[selected_cols], n_clusters=4, pca_variance=0.90)
        st.dataframe(rename_columns_for_display(pd.DataFrame([bench])), width="stretch", hide_index=True)

        csv_bytes, _ = build_csv_export_bytes(
            var_df,
            "synthetic_pca_variance" if is_synth else "pca_variance",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Tải xuống Bảng Phương sai Giải thích PCA CSV", data=csv_bytes, file_name="pca_variance.csv", mime="text/csv")
