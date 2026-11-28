"""Trang 04: Phân tích Thống kê Mô tả, Kiểm định Chuẩn và Phi tham số."""

from __future__ import annotations

import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.feature_extraction.extractor import FEATURE_NAMES, get_feature_catalog_df
from src.i18n.vi import COMMON, PAGE_TEXT, rename_columns_for_display
from src.services.analytics_service import export_table_with_provenance
from src.statistical_analysis.stats import (
    compare_groups_nonparametric,
    compute_descriptive_statistics,
    run_normality_checks,
)
from src.visualization.plotly_charts import feature_distribution_plot

txt = PAGE_TEXT["04"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "04_stats",
    "Phân tích thống kê trên đặc trưng âm thanh MTG-Jamendo yêu cầu dữ liệu Pilot đã trích xuất hợp lệ.",
)

if df_feat is not None:
    selected_cols = st.multiselect(
        "Chọn các Đặc trưng để Tổng hợp Thống kê",
        list(FEATURE_NAMES),
        default=["tempo_bpm", "rms_mean", "zcr_mean", "spectral_centroid_mean", "spectral_bandwidth_mean", "spectral_rolloff_mean", "mfcc_01_mean"],
    )
    if selected_cols:
        desc_df = compute_descriptive_statistics(df_feat, selected_cols)
        st.markdown("#### Thống kê Mô tả (Xu hướng Trung tâm, Phân tán & Ngoại lai)")
        st.dataframe(rename_columns_for_display(desc_df), use_container_width=True, hide_index=True)

        norm_df = run_normality_checks(df_feat, selected_cols)
        if not norm_df.empty:
            st.markdown("#### Kiểm định Phân bố Chuẩn (Suy diễn Thăm dò)")
            norm_view = norm_df.copy()
            norm_view["note"] = "Kiểm định suy diễn nhạy cảm với cỡ mẫu lớn; nên kết hợp quan sát biểu đồ phân bố."
            st.dataframe(rename_columns_for_display(norm_view), use_container_width=True, hide_index=True)

        col1, col2 = st.columns(2)
        kind_labels = {"histogram": "Biểu đồ tần suất (Histogram)", "boxplot": "Biểu đồ hộp (Boxplot)", "violin": "Biểu đồ Violin"}
        with col1:
            plot_feat = st.selectbox("Chọn Đặc trưng Trực quan hóa", selected_cols)
            plot_kind = st.selectbox("Loại biểu đồ", ["histogram", "boxplot", "violin"], format_func=lambda k: kind_labels[k])
        with col2:
            split_group = st.checkbox("So sánh theo Tập chia (`split`)", value=True)
        unit_map = dict(zip(get_feature_catalog_df()["name"], get_feature_catalog_df()["unit"]))
        render_plotly_chart(
            feature_distribution_plot(
                df_feat,
                plot_feat,
                unit=unit_map.get(plot_feat, "đơn vị"),
                kind=plot_kind,
                group_col="split" if split_group and "split" in df_feat.columns else None,
                caption=f"Nguồn dữ liệu: {origin}",
            ),
            key="stat_plot",
        )
        if "split" in df_feat.columns:
            kw = compare_groups_nonparametric(df_feat, plot_feat, "split")
            st.markdown("#### Kiểm định So sánh Nhóm Phi tham số (Kruskal–Wallis)")
            if "h_statistic" in kw:
                st.json(
                    {
                        "đặc_trưng": kw["feature"],
                        "biến_phân_nhóm": kw["group_col"],
                        "kiểm_định": kw["test"],
                        "thống_kê_H": kw["h_statistic"],
                        "giá_trị_p": kw["p_value"],
                        "tóm_tắt_nhóm": kw["group_summaries"],
                    }
                )
            else:
                st.json(kw)

        csv_bytes, _, _, _ = export_table_with_provenance(
            desc_df,
            "synthetic_descriptive_stats" if is_synth else "descriptive_stats",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Tải xuống Bảng Thống kê Mô tả CSV", data=csv_bytes, file_name="descriptive_stats.csv", mime="text/csv")
    else:
        st.warning("Vui lòng chọn ít nhất 1 đặc trưng để hiển thị bảng thống kê.")
