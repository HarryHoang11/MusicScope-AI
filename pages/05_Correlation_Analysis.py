"""Trang 05: Phân tích Tương quan Tuyến tính & Đơn điệu kèm Hiệu chỉnh BH-FDR."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from dashboard.components.status import render_empty_state
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import COMMON, PAGE_TEXT, rename_columns_for_display
from src.services.analytics_service import build_csv_export_bytes
from src.services.advanced_statistics import (
    compute_advanced_correlation,
    compute_pairwise_advanced_correlations_fdr,
)
from src.statistical_analysis.correlation import compute_correlation_matrices
from src.visualization.plotly_charts import apply_scientific_theme, correlation_heatmap

txt = PAGE_TEXT["05"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

st.info(COMMON["correlation_caution"], icon="📐")
with st.expander("Hướng dẫn đọc hệ số r (Pearson), ρ (Spearman) và q-value (BH-FDR)", expanded=False):
    st.markdown(
        "- **Pearson $r$** đo liên kết tuyến tính; **Spearman $\\rho$** đo xu hướng đồng biến đơn điệu ít nhạy với ngoại lai.\n"
        "- **Hiệu chỉnh BH-FDR (`q < 0.05`)** giảm rủi ro phát hiện giả khi kiểm định hàng chục cặp đặc trưng đồng thời."
    )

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
        "kendall": "Kendall (Tương quan thứ bậc τ_b)",
    }
    method = st.radio(
        "Phương pháp Tương quan",
        ["pearson", "spearman", "kendall"],
        format_func=lambda m: method_labels[m],
        horizontal=True,
    )

    if len(cols) >= 2:
        mats = compute_correlation_matrices(df_feat, cols)
        heat_mat = mats[method] if method in mats else df_feat[cols].corr(method="kendall")
        render_plotly_chart(
            correlation_heatmap(
                heat_mat,
                f"Ma trận Tương quan {method.title()}",
                caption=f"Nguồn: {origin} | Mối liên kết KHÔNG đồng nghĩa quan hệ nhân quả.",
            ),
            key="corr_hm",
        )
        fdr_df = compute_pairwise_advanced_correlations_fdr(df_feat, cols, method=method)
        st.markdown("#### Xếp hạng Tương quan Từng cặp (Khoảng tin cậy 95%, Effect Size & BH-FDR)")
        fdr_view = fdr_df.copy()
        if not fdr_view.empty:
            fdr_view["note"] = "Chỉ phản ánh mức liên kết; tương quan không suy ra nhân quả."
        st.dataframe(rename_columns_for_display(fdr_view), width="stretch", hide_index=True)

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

            st.markdown("#### Kiểm định Tương quan Nâng cao & Tương quan Riêng phần (Partial Correlation)")
            ctrl_candidates = [c for c in cols if c not in {fa, fb}]
            ctrl_cols = st.multiselect(
                "Chọn biến kiểm soát (Control Variables — loại ảnh hưởng nhiễu bậc nhất)",
                ctrl_candidates,
                default=ctrl_candidates[:1] if ctrl_candidates else [],
                key="corr_ctrl_cols",
            )
            adv_c = compute_advanced_correlation(df_feat, fa, fb, control_cols=ctrl_cols)
            if adv_c.get("valid"):
                c_a, c_b, c_c, c_d = st.columns(4)
                c_a.metric("Pearson r (95% CI)", f"{adv_c['pearson_r']:.3f}", f"[{adv_c['pearson_ci95'][0]:.2f}, {adv_c['pearson_ci95'][1]:.2f}]")
                c_b.metric("Spearman ρ (95% CI)", f"{adv_c['spearman_rho']:.3f}", f"[{adv_c['spearman_ci95'][0]:.2f}, {adv_c['spearman_ci95'][1]:.2f}]")
                c_c.metric("Kendall τ_b", f"{adv_c['kendall_tau']:.3f}", f"p={adv_c['kendall_p']:.4g}")
                if adv_c.get("partial_r") is not None:
                    c_d.metric("Partial r", f"{adv_c['partial_r']:.3f}", f"p={adv_c['partial_p']:.4g}")
                else:
                    c_d.metric("Partial r", "Chưa chọn/Thiếu bậc tự do", "—")
                st.caption(f"Độ lớn liên kết: **{adv_c['effect_size_label']}** · {adv_c['causation_warning']}")

            csv_bytes, _ = build_csv_export_bytes(
                fdr_df,
                "synthetic_correlations_fdr" if is_synth else "correlations_fdr",
                data_status=origin,
                source_dataset=origin,
            )
            st.download_button("Tải xuống Bảng Tương quan BH-FDR CSV", data=csv_bytes, file_name="correlations_fdr.csv", mime="text/csv")
    else:
        render_empty_state(
            "Chưa đủ đặc trưng để tính tương quan",
            "Hãy chọn ít nhất 2 đặc trưng số hợp lệ ở thanh điều khiển phía trên.",
        )
