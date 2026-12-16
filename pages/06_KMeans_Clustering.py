"""Trang 06: Phân cụm Không giám sát K-Means (khớp thuần đặc trưng, đối chiếu thể loại hậu nghiệm)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from dashboard.components.status import render_empty_state
from src.clustering.kmeans_pipeline import (
    analyze_posthoc_genre_composition,
    fit_kmeans_clustering,
    run_kmeans_k_sweep,
)
from src.dimensionality_reduction.pca_pipeline import fit_pca_analysis
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import PAGE_TEXT, rename_columns_for_display
from src.services.analytics_service import build_csv_export_bytes
from src.visualization.plotly_charts import (
    apply_scientific_theme,
    bar_distribution,
    kmeans_elbow_and_silhouette,
    pca_scatter_2d_or_3d,
)

txt = PAGE_TEXT["06"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

st.info(
    "**Tường lửa Chống Rò rỉ Dữ liệu:** Nhãn thể loại (`genre_tags`) và cột tập chia (`split`) được tách bỏ hoàn toàn "
    "trước khi huấn luyện K-Means và chỉ dùng **hậu nghiệm** sau khi gán cụm để mô tả diễn giải.",
    icon="🛡️",
)
with st.expander("Hướng dẫn đọc biểu đồ Elbow, Silhouette & Phân biệt với Phân loại", expanded=False):
    st.markdown(
        "- **K-Means** là học **không giám sát** (tìm nhóm theo khoảng cách hình học), khác với **Phân loại (Classification)** dùng nhãn thể loại.\n"
        "- Tìm điểm gập khuỷu tay trên đường **WCSS** đồng thời ưu tiên **Silhouette** gần `1` và **Davies–Bouldin** thấp."
    )

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "06_kmeans",
    "Phân cụm K-Means yêu cầu bảng đặc trưng âm thanh Pilot đã trích xuất hợp lệ.",
)

if df_feat is not None:
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        default_cols = [c for c in FEATURE_NAMES if not c.endswith("_std")][:18]
        selected_cols = st.multiselect("Không gian Đặc trưng Phân cụm", list(FEATURE_NAMES), default=default_cols)
    with c2:
        k_choice = st.slider("Số lượng Cụm (K)", min_value=2, max_value=8, value=4)
    with c3:
        train_only = st.checkbox("Chỉ khớp trên tập train", value=True)

    if len(selected_cols) < 2:
        render_empty_state(
            "Chưa đủ đặc trưng để phân cụm",
            "Hãy chọn ít nhất 2 đặc trưng số học để chạy thuật toán K-Means.",
        )
    else:
        work_df = (
            df_feat[df_feat["split"] == "train"].copy()
            if train_only and "split" in df_feat.columns
            else df_feat.copy()
        )
        X_df = work_df[selected_cols]

        with st.spinner("Đang khảo sát các giá trị K và khớp phân cụm K-Means..."):
            sweep_df, _ = run_kmeans_k_sweep(X_df, k_values=list(range(2, min(9, len(work_df)))))
            fit_res = fit_kmeans_clustering(X_df, n_clusters=k_choice)

        k_cols = st.columns(4)
        render_kpi_card(k_cols[0], "Số Bản nhạc Phân cụm", f"{len(work_df):,}", "Tập huấn luyện (train)" if train_only else "Toàn bộ tập nạp")
        render_kpi_card(k_cols[1], "Số Cụm Chọn (K)", f"{k_choice}", "Không sử dụng nhãn thể loại")
        render_kpi_card(k_cols[2], "Chỉ số Silhouette", f"{fit_res['silhouette_score']:.3f}", "Càng gần 1 càng tách cụm tốt [-1, 1]")
        render_kpi_card(k_cols[3], "Chỉ số Davies–Bouldin", f"{fit_res['davies_bouldin_index']:.3f}", "Giá trị càng thấp càng tốt")

        left, right = st.columns([3, 2])
        with left:
            render_plotly_chart(
                kmeans_elbow_and_silhouette(sweep_df, caption=f"Nguồn: {origin}"),
                key="km_sweep",
            )
        with right:
            size_df = fit_res["size_distribution"].copy()
            size_df["Nhãn cụm"] = "Cụm " + size_df["cluster"].astype(str)
            render_plotly_chart(
                bar_distribution(
                    size_df,
                    "Nhãn cụm",
                    "track_count",
                    "Phân bố Kích thước Các cụm",
                    "Cụm",
                    "Số lượng bản nhạc",
                    caption=f"Nguồn: {origin}",
                    color_col="Nhãn cụm",
                ),
                key="km_sizes",
            )

        pca_vis = fit_pca_analysis(X_df, n_components=2)
        evr = pca_vis["variance_df"]["explained_variance_ratio"].to_numpy()
        hover_cols = [c for c in ["track_id", "genre_tags", "tempo_bpm", "rms_mean"] if c in work_df.columns]
        render_plotly_chart(
            pca_scatter_2d_or_3d(
                pca_vis["Z_train"],
                pd.Series([f"Cụm {c}" for c in fit_res["labels"]], index=work_df.index),
                hover_df=work_df[hover_cols] if hover_cols else None,
                n_dims=2,
                variance_ratios=evr,
                title=f"Phân bố Các cụm trên Không gian Chiếu PCA 2D (K={k_choice})",
                caption=f"Nguồn: {origin} | Phân cụm không giám sát, dùng PCA chỉ để trực quan hóa",
            ),
            key="km_pca_scatter",
        )

        st.markdown("#### Hồ sơ Tâm cụm Chuẩn hóa (Điểm Z-Score)")
        centroids = fit_res["centroids_scaled"].copy()
        centroids.index = [f"Cụm {i}" for i in centroids.index]
        hm = px.imshow(
            centroids,
            color_continuous_scale="RdBu_r",
            zmin=-2.0,
            zmax=2.0,
            aspect="auto",
            labels=dict(x="Đặc trưng âm thanh", y="Cụm", color="Z-Score Trung bình"),
        )
        render_plotly_chart(apply_scientific_theme(hm, "Đặc trưng Đại diện Từng Tâm cụm", f"Nguồn: {origin}", height=360), key="km_centroids")

        if "genre_tags" in work_df.columns:
            st.markdown("#### Đối chiếu Hậu nghiệm Tỷ lệ Thể loại theo Cụm (% Theo hàng)")
            posthoc = analyze_posthoc_genre_composition(fit_res["labels"], work_df["genre_tags"], top_n_genres=8)
            if not posthoc.empty:
                posthoc.index = [f"Cụm {i}" for i in posthoc.index]
                st.dataframe(posthoc, width="stretch")

        st.markdown("#### Bảng Kích thước Chi tiết")
        st.dataframe(rename_columns_for_display(fit_res["size_distribution"]), width="stretch", hide_index=True)

        clustered_export = work_df[[c for c in ["track_id", "artist_id", "split", "genre_tags"] if c in work_df.columns]].copy()
        clustered_export["cluster_id"] = fit_res["labels"]
        clustered_export["silhouette_sample"] = fit_res["silhouette_samples"]
        csv_bytes, _ = build_csv_export_bytes(
            clustered_export,
            "synthetic_kmeans_assignments" if is_synth else "kmeans_assignments",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Tải xuống Bảng Phân cụm CSV", data=csv_bytes, file_name="kmeans_assignments.csv", mime="text/csv")
