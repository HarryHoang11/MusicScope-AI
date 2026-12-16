"""Trang 04: Phân tích Thống kê Mô tả, Kiểm định Chuẩn và Phi tham số."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from dashboard.components.status import render_empty_state, render_scientific_metrics, render_user_error
from src.feature_extraction.extractor import FEATURE_NAMES, get_feature_catalog_df
from src.i18n.vi import COMMON, PAGE_TEXT, rename_columns_for_display
from src.services.advanced_statistics import (
    DESCRIPTIVE_METRIC_DOCS,
    compute_comprehensive_descriptive_stats,
    compute_confidence_intervals,
    run_hypothesis_test,
)
from src.services.analytics_service import build_csv_export_bytes
from src.statistical_analysis.stats import (
    compare_groups_nonparametric,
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
        desc_df = compute_comprehensive_descriptive_stats(df_feat, selected_cols)
        st.markdown("#### Thống kê Mô tả Toàn diện (13 Nhóm Chỉ số: Range, IQR, Độ lệch, Độ nhọn & CV%)")
        with st.expander("Từ điển 13 Chỉ số Thống kê Mô tả (Định nghĩa, Công thức, Ý nghĩa & Cách đọc)", expanded=False):
            for doc in DESCRIPTIVE_METRIC_DOCS:
                st.markdown(
                    f"- **{doc['label']}** (`{doc['metric']}`): {doc['definition']} "
                    f"*Ý nghĩa:* {doc['practical_meaning']} · *Cách đọc:* {doc['reading_guide']}"
                )
        st.dataframe(rename_columns_for_display(desc_df.round(4)), width="stretch", hide_index=True)

        norm_df = run_normality_checks(df_feat, selected_cols)
        if not norm_df.empty:
            st.markdown("#### Kiểm định Phân bố Chuẩn (Suy diễn Thăm dò)")
            norm_view = norm_df.copy()
            norm_view["note"] = "Kiểm định suy diễn nhạy cảm với cỡ mẫu lớn; nên kết hợp quan sát biểu đồ phân bố."
            st.dataframe(rename_columns_for_display(norm_view), width="stretch", hide_index=True)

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

        # Khoảng tin cậy 90 / 95 / 99% & phân biệt SD / SE / CI
        ci_res = compute_confidence_intervals(df_feat[plot_feat])
        st.markdown(f"#### Khoảng tin cậy Ước lượng Trung bình cho `{plot_feat}` (90% / 95% / 99%)")
        if ci_res.get("valid"):
            m1, m2, m3 = st.columns(3)
            m1.metric("Trung bình mẫu (Mean)", f"{ci_res['mean']:.4f}")
            m2.metric("Độ lệch chuẩn (SD)", f"{ci_res['std_dev']:.4f}", "Độ phân tán từng bản nhạc")
            m3.metric("Sai số chuẩn (SE = SD/√n)", f"{ci_res['std_error']:.4f}", f"n={ci_res['n']} | {ci_res['method_used'].split(' ')[0]}")
            st.dataframe(pd.DataFrame(ci_res["intervals"]).round(4), width="stretch", hide_index=True)
            st.caption(ci_res["distinction_note"])
        else:
            render_empty_state(
                "Chưa đủ dữ liệu tính khoảng tin cậy",
                ci_res.get("reason", "Tập dữ liệu đang chọn chưa đủ cỡ mẫu hợp lệ."),
            )

        if "split" in df_feat.columns:
            kw = compare_groups_nonparametric(df_feat, plot_feat, "split")
            st.markdown("#### Kiểm định So sánh Nhóm Phi tham số (Kruskal–Wallis)")
            if "h_statistic" in kw:
                kw1, kw2, kw3 = st.columns(3)
                kw1.metric("Đặc trưng khảo sát", str(kw["feature"]))
                kw2.metric(f"Thống kê {kw['test']} H", f"{float(kw['h_statistic']):.4f}")
                kw3.metric("Giá trị p (p-value)", f"{float(kw['p_value']):.4g}")
                summaries = kw.get("group_summaries") or []
                if isinstance(summaries, dict):
                    sum_rows = [{"Nhóm": k, **(v if isinstance(v, dict) else {"Giá trị": v})} for k, v in summaries.items()]
                elif isinstance(summaries, list):
                    sum_rows = [dict(item) if isinstance(item, dict) else {"Nhóm": str(item)} for item in summaries]
                else:
                    sum_rows = []
                if sum_rows:
                    render_scientific_metrics("Tóm tắt các nhóm theo split", sum_rows)
            else:
                render_empty_state(
                    "Không thể thực hiện kiểm định Kruskal–Wallis",
                    str(kw.get("reason") or "Cần ít nhất 2 nhóm phân biệt với giá trị biến thiên."),
                )

        # Kiểm định Giả thuyết Nâng cao (9 phép kiểm định + kiểm tra giả định + Effect Size)
        st.markdown("#### Trạm Kiểm định Giả thuyết & Kích thước Ảnh hưởng (Hypothesis Testing Lab)")
        test_labels = {
            "independent_t": "Independent Samples t-test (Tự chọn Student/Welch)",
            "paired_t": "Paired Samples t-test (Ghép cặp 2 đặc trưng)",
            "one_way_anova": "One-way ANOVA (Nhiều nhóm theo split)",
            "welch_anova": "Welch's ANOVA (Bền vững khi khác phương sai)",
            "chi_square": "Chi-square Test of Independence (Tỷ lệ vượt trung vị × split)",
            "mann_whitney_u": "Mann–Whitney U Test (Phi tham số 2 nhóm)",
            "kruskal_wallis": "Kruskal–Wallis H Test (Phi tham số nhiều nhóm)",
            "shapiro_wilk": "Shapiro–Wilk Normality Test (Kiểm định chuẩn)",
            "levene": "Levene's Test (Đồng nhất phương sai giữa các split)",
        }
        ht_choice = st.selectbox(
            "Chọn Phép Kiểm định Giả thuyết",
            list(test_labels.keys()),
            format_func=lambda k: test_labels[k],
            key="stat_ht_choice",
        )
        ht_alpha = st.select_slider("Mức ý nghĩa α", options=[0.01, 0.05, 0.10], value=0.05, key="stat_ht_alpha")
        splits_avail = sorted(df_feat["split"].dropna().astype(str).unique().tolist()) if "split" in df_feat.columns else []
        try:
            ht_res = None
            if ht_choice == "shapiro_wilk":
                vals = df_feat[plot_feat].dropna().to_numpy()
                ht_res = run_hypothesis_test("shapiro_wilk", groups=[vals[:4500]], alpha=ht_alpha)
            elif ht_choice == "paired_t":
                pair_other_choices = [c for c in FEATURE_NAMES if c != plot_feat]
                pair_other = st.selectbox("Chọn Đặc trưng Thứ 2 để Ghép cặp", pair_other_choices, index=0, key="stat_ht_pair2")
                sub_p = df_feat[[plot_feat, pair_other]].dropna()
                ht_res = run_hypothesis_test("paired_t", groups=[sub_p[plot_feat].to_numpy(), sub_p[pair_other].to_numpy()], alpha=ht_alpha)
            elif ht_choice == "chi_square" and len(splits_avail) >= 2:
                med_v = float(df_feat[plot_feat].median())
                above = (df_feat[plot_feat] >= med_v).map({True: "Cao (>= median)", False: "Thấp (< median)"})
                ct = pd.crosstab(df_feat["split"], above)
                ht_res = run_hypothesis_test("chi_square", contingency_table=ct, alpha=ht_alpha)
            elif len(splits_avail) >= 2:
                if ht_choice in {"independent_t", "mann_whitney_u"}:
                    ga_c, gb_c = st.columns(2)
                    with ga_c:
                        g_a = st.selectbox("Nhóm 1", splits_avail, index=0, key="stat_ht_ga")
                    with gb_c:
                        g_b = st.selectbox("Nhóm 2", splits_avail, index=min(1, len(splits_avail) - 1), key="stat_ht_gb")
                    if g_a == g_b:
                        st.info("Chọn 2 nhóm phân biệt để kiểm định 2 mẫu độc lập.")
                    else:
                        arr1 = df_feat.loc[df_feat["split"] == g_a, plot_feat].dropna().to_numpy()
                        arr2 = df_feat.loc[df_feat["split"] == g_b, plot_feat].dropna().to_numpy()
                        ht_res = run_hypothesis_test(ht_choice, groups=[arr1, arr2], alpha=ht_alpha)
                else:
                    grp_arrays = [df_feat.loc[df_feat["split"] == s, plot_feat].dropna().to_numpy() for s in splits_avail]
                    ht_res = run_hypothesis_test(ht_choice, groups=grp_arrays, alpha=ht_alpha)
            else:
                st.info("Dữ liệu hiện tại không có biến phân nhóm `split` đủ >= 2 nhóm cho phép kiểm định đã chọn.")

            if ht_res:
                h1, h2, h3, h4 = st.columns(4)
                h1.metric(f"Thống kê ({ht_res['statistic_name']})", f"{ht_res['statistic']:.4f}")
                h2.metric("p-value", f"{ht_res['p_value']:.4g}", f"Bác bỏ H0 (α={ht_alpha}): {'Có' if ht_res['reject_H0'] else 'Không'}")
                h3.metric(ht_res["effect_size_name"].split(" / ")[0], f"{ht_res['effect_size_value']:.4f}", ht_res["effect_size_magnitude"])
                h4.metric("Bậc tự do (df)", str(ht_res["df"]) if ht_res["df"] is not None else "Phi tham số")
                st.markdown(f"- **H₀:** {ht_res['H0']}\n- **H₁:** {ht_res['H1']}\n- **Kết luận:** {ht_res['conclusion']}")
                if ht_res.get("confidence_interval") is not None:
                    ci_lo, ci_hi = ht_res["confidence_interval"]
                    st.caption(f"Khoảng tin cậy {int((1 - ht_alpha) * 100)}% cho chênh lệch: `[{ci_lo:.4f}, {ci_hi:.4f}]`")
                for w in ht_res["assumptions"].get("warnings", []):
                    st.warning(w, icon="⚠️")
                for rec in ht_res["assumptions"].get("recommendations", []):
                    st.info(f"Đề xuất thống kê: {rec}", icon="💡")
                st.caption(ht_res["significance_explanation"])
        except ValueError as err:
            render_user_error(
                f"Không thể chạy kiểm định {test_labels.get(ht_choice, ht_choice)}",
                "Tổ hợp dữ liệu hiện tại chưa đủ điều kiện hoặc phương sai không hợp lệ cho phép kiểm định này.",
                exc=err,
                recovery_steps=[
                    "Chọn biến đặc trưng khác có độ biến thiên khác 0",
                    "Hoặc chọn phép kiểm định phi tham số như Mann–Whitney U / Kruskal–Wallis",
                ],
                context_tag="stat_hypothesis_04",
                use_alert_box=False,
            )

        csv_bytes, _ = build_csv_export_bytes(
            desc_df,
            "synthetic_descriptive_stats" if is_synth else "descriptive_stats",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Tải xuống Bảng Thống kê Mô tả CSV", data=csv_bytes, file_name="descriptive_stats.csv", mime="text/csv")
    else:
        render_empty_state(
            "Chưa chọn đặc trưng thống kê",
            "Vui lòng chọn ít nhất 1 đặc trưng âm học để hiển thị bảng thống kê mô tả.",
        )
