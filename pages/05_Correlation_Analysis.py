"""Trang 05: Phân tích Tương quan Tuyến tính & Đơn điệu kèm Hiệu chỉnh BH-FDR."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import COMMON, PAGE_TEXT, rename_columns_for_display
from src.services.analytics_service import export_table_with_provenance
from src.statistical_analysis.correlation import (
    compute_correlation_matrices,
    compute_pairwise_correlations_fdr,
)
from src.visualization.plotly_charts import apply_scientific_theme, correlation_heatmap

txt = PAGE_TEXT["05"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

st.info(COMMON["correlation_caution"], icon="📐")

df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "05_corr",
    "Phân tích tương quan đặc trưng âm thanh đang chờ trích xuất tập dữ liệu Pilot hợp lệ.",
)

if df_feat is not None:
    default_feats = [
        "tempo_bpm", "onset_strength_mean", "rms_mean", "zcr_mean",
        "spectral_centroid_mean", "spectral_bandwidth_mean", "spectral_rolloff_mean",
        "spectral_contrast_mean", "mfcc_01_mean", "mfcc_02_mean", "chroma_01_mean",
    ]
    cols = st.multiselect("Chọn Danh sách Đặc trưng", list(FEATURE_NAMES), default=default_feats)
    method_labels = {
        "pearson": "Pearson (Tương quan tuyến tính r)",
        "spearman": "Spearman (Tương quan thứ bậc đơn điệu ρ)",
    }
    method = st.radio("Phương pháp Tương quan", ["pearson", "spearman"], format_func=lambda m: method_labels[m], horizontal=True)

    if len(cols) >= 2:
        mats = compute_correlation_matrices(df_feat, cols)
        render_plotly_chart(
            correlation_heatmap(
                mats[method],
                f"Ma trận Tương quan {method.title()}",
                caption=f"Nguồn: {origin} | Mối liên kết KHÔNG đồng nghĩa quan hệ nhân quả.",
            ),
            key="corr_hm",
        )
        fdr_df = compute_pairwise_correlations_fdr(df_feat, cols, method=method)
        st.markdown("#### Xếp hạng Tương quan Từng cặp (Đã Hiệu chỉnh Benjamini–Hochberg FDR)")
        fdr_view = fdr_df.copy()
        fdr_view["note"] = "Chỉ phản ánh mức liên kết; tương quan không suy ra nhân quả."
        st.dataframe(rename_columns_for_display(fdr_view), use_container_width=True, hide_index=True)

        if not fdr_df.empty:
            pair_options = [f"{r.feature_a} và {r.feature_b}" for r in fdr_df.head(25).itertuples()]
            sel_pair = st.selectbox("Kiểm tra Biểu đồ Phân tán Theo Cặp", pair_options)
            fa, fb = sel_pair.split(" và ")
            sc = px.scatter(
                df_feat,
                x=fa,
                y=fb,
                color="split" if "split" in df_feat.columns else None,
                opacity=0.8,
                labels={fa: fa, fb: fb, "split": "Tập chia"},
            )
            render_plotly_chart(apply_scientific_theme(sc, f"Biểu đồ Phân tán: {fa} và {fb}", f"Nguồn: {origin}"), key="corr_sc")

            csv_bytes, _, _, _ = export_table_with_provenance(
                fdr_df,
                "synthetic_correlations_fdr" if is_synth else "correlations_fdr",
                data_status=origin,
                source_dataset=origin,
            )
            st.download_button("Tải xuống Bảng Tương quan BH-FDR CSV", data=csv_bytes, file_name="correlations_fdr.csv", mime="text/csv")
    else:
        st.warning("Hãy chọn ít nhất 2 đặc trưng để tính ma trận tương quan.")
