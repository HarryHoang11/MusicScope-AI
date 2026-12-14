"""Trang 03: Đặc tả & Khám phá 65 Đặc trưng Âm thanh Độc lập (Librosa)."""

from __future__ import annotations

import streamlit as st

from dashboard.components.backup_datasets import render_backup_feature_cache_section
from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from dashboard.components.status import render_provenance_summary
from src.feature_extraction.extractor import FEATURE_NAMES, get_feature_catalog_df
from src.i18n.vi import COMMON, PAGE_TEXT, format_feature_catalog_vi
from src.services.analytics_service import export_table_with_provenance
from src.visualization.plotly_charts import feature_distribution_plot

txt = PAGE_TEXT["03"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

catalog_df = get_feature_catalog_df()
catalog_vi = format_feature_catalog_vi(catalog_df)
group_options = ["Tất cả nhóm", *sorted(catalog_vi["Nhóm đặc trưng"].unique().tolist())]
group_sel = st.selectbox("Lọc Danh mục Đặc trưng theo Nhóm", group_options)
view_cat = catalog_vi if group_sel == "Tất cả nhóm" else catalog_vi[catalog_vi["Nhóm đặc trưng"] == group_sel]
st.dataframe(view_cat, width="stretch", hide_index=True)

st.divider()
df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "03_audio_features",
    "Quá trình trích xuất đặc trưng Librosa trên tập dữ liệu thật yêu cầu các tệp audio MTG-Jamendo đã xác minh cục bộ.",
)

if df_feat is not None:
    feat_choice = st.selectbox("Chọn Đặc trưng Âm thanh để Khảo sát Phân bố", list(FEATURE_NAMES), index=0)
    unit = catalog_df.loc[catalog_df["name"] == feat_choice, "unit"].iloc[0]
    kind_labels = {"histogram": "Biểu đồ tần suất (Histogram)", "boxplot": "Biểu đồ hộp (Boxplot)", "violin": "Biểu đồ Violin"}
    kind = st.radio("Loại biểu đồ", ["histogram", "boxplot", "violin"], format_func=lambda k: kind_labels[k], horizontal=True)
    render_plotly_chart(
        feature_distribution_plot(df_feat, feat_choice, unit=unit, kind=kind, caption=f"Nguồn dữ liệu: {origin}"),
        key="af_dist",
    )
    if st.button("Xuất Bảng Đặc trưng kèm Truy xuất Nguồn gốc"):
        csv_bytes, prov, _, _ = export_table_with_provenance(
            df_feat,
            "synthetic_audio_features" if is_synth else "verified_audio_features",
            data_status=origin,
            source_dataset=origin,
        )
        st.success(COMMON["export_success"], icon="✅")
        st.download_button("Tải xuống Bảng Đặc trưng CSV", data=csv_bytes, file_name="audio_features.csv", mime="text/csv")
        render_provenance_summary(
            "Thông tin Nguồn gốc Dữ liệu Đặc trưng",
            prov,
            download_filename="audio_features_provenance.json",
            download_key="af03_prov_dl",
        )

render_backup_feature_cache_section()
