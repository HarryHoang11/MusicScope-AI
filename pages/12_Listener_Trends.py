"""Trang 12: Listener Trends — Phân tích Xu hướng Âm nhạc & Hành vi Người nghe (Privacy by Design)."""

from __future__ import annotations

import uuid

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_provenance_summary, render_status_panel, render_synthetic_warning_banner
from src.i18n.vi import PAGE_TEXT, STATUS_TEXT, get_ui_status_meta
from src.listener_analytics.analytics import (
    INSUFFICIENT_DATA_STATUS,
    INSUFFICIENT_REAL_STATUS,
    SYNTHETIC_LISTENER_ORIGIN,
    analyze_genre_preferences,
    analyze_listening_habits,
    analyze_music_and_mood,
    analyze_music_trends,
    compare_listener_groups,
    generate_synthetic_listener_demo,
    inspect_listener_data_status,
    segment_listeners,
)
from src.listener_analytics.privacy import (
    SURVEY_PRIVACY_NOTICE,
    delete_listener_records_by_id,
)
from src.listener_analytics.schemas import (
    LISTENING_SESSION_SCHEMA,
    VOLUNTARY_SURVEY_SCHEMA,
    validate_survey_dataframe,
)
from src.services.unified_data_service import load_unified_mtg_catalog_view
from src.visualization.listener_charts import (
    cohort_stacked_bar_chart,
    duration_distribution_chart,
    genre_preference_bar_and_donut,
    listener_segmentation_scatter,
    listening_time_heatmap,
    mood_genre_heatmap,
    music_trend_over_time_chart,
    weekly_listening_chart,
)
from src.visualization.plotly_charts import apply_scientific_theme, bar_distribution

txt = PAGE_TEXT["12"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

st_listener = inspect_listener_data_status()
df_meta, _ = load_unified_mtg_catalog_view()

k1, k2, k3, k4 = st.columns(4)
render_kpi_card(
    k1,
    "Khảo sát Tự nguyện Thật",
    f"{st_listener.real_survey_count}",
    f"Trạng thái: {get_ui_status_meta(st_listener.listener_data_status, 'vi')['label']}",
)
render_kpi_card(
    k2,
    "Phiên Nghe Ẩn danh Thật",
    f"{st_listener.real_sessions_count}",
    "Chưa kết nối nhật ký phiên nghe thực tế",
)
render_kpi_card(
    k3,
    "Siêu dữ liệu MTG-Jamendo",
    f"{len(df_meta):,}",
    "CHỈ dùng tham chiếu tag — KHÔNG phải hành vi người nghe",
)
render_kpi_card(
    k4,
    "Quyền riêng tư & Spotify",
    "0 PII · 0 Spotify",
    "Thu thập tối thiểu · Cho phép xóa theo mã ẩn danh",
)

if not st_listener.real_data_available:
    st.error(
        f"**Chưa có dữ liệu người nghe thực tế ({INSUFFICIENT_REAL_STATUS} / {INSUFFICIENT_DATA_STATUS}):** Hiện dự án có **0 bản ghi khảo sát thật** và **0 phiên nghe thật**. "
        "Hệ thống không tạo kết luận hành vi, không báo cáo tỷ lệ người nghe thích Pop/Rock/Jazz và không dự báo xu hướng khi thiếu dữ liệu lịch sử thật.",
        icon="🚫",
    )

with st.expander("Kiến trúc 3 Nhóm Nguồn Dữ liệu Tách biệt (Metadata vs Khảo sát Tự nguyện vs Phiên Nghe)", expanded=False):
    st.markdown(
        """
        - **Nhóm 1 — MTG-Jamendo Metadata (Có sẵn · Thật):** Dùng riêng để quan sát phân bố nhãn (`95` thể loại, `41` nhạc cụ, `59` cảm xúc) và cấu trúc nghệ sĩ trong kho dữ liệu; **tuyệt đối không coi là lịch sử nghe của người dùng**.
        - **Nhóm 2 — Voluntary Listener Survey (Trống trên thực tế):** Khảo sát tự nguyện ẩn danh (`anonymous_listener_id`, `survey_date`, các trường sở thích/ngữ cảnh không bắt buộc điền đủ, yêu cầu đồng thuận rõ ràng, cấm PII).
        - **Nhóm 3 — Listening Session Records (Trống trên thực tế):** Schema phiên nghe ẩn danh tương lai (`anonymous_listener_id`, `track_id`, `listening_timestamp`, `listening_duration_seconds`, `completion_ratio`, `context_category`), không trích xuất từ Spotify hay tài khoản bên ngoài.
        """
    )
    c_sch1, c_sch2 = st.columns(2)
    with c_sch1:
        st.markdown("**Lược đồ Khảo sát Tự nguyện (`Voluntary Listener Survey`)**")
        s_rows = [{"Trường": k, "Kiểu dữ liệu": v["type"], "Bắt buộc": "Có" if v["required"] else "Không (Tùy chọn)", "Mô tả": v["description"]} for k, v in VOLUNTARY_SURVEY_SCHEMA.items()]
        st.dataframe(pd.DataFrame(s_rows), width="stretch", hide_index=True)
    with c_sch2:
        st.markdown("**Lược đồ Phiên Nghe (`Listening Session Records`)**")
        l_rows = [{"Trường": k, "Kiểu dữ liệu": v["type"], "Bắt buộc": "Có" if v["required"] else "Không (Tùy chọn)", "Mô tả": v["description"]} for k, v in LISTENING_SESSION_SCHEMA.items()]
        st.dataframe(pd.DataFrame(l_rows), width="stretch", hide_index=True)

with st.expander("Nhóm 1 (Dữ liệu Thật): Tham chiếu Phân bố Thể loại trên Kho MTG-Jamendo (KHÔNG phải sở thích người nghe)", expanded=False):
    base_meta_res = analyze_genre_preferences(pd.DataFrame(), metadata_df=df_meta)
    meta_top = base_meta_res["metadata_baseline_df"]
    if not meta_top.empty:
        render_plotly_chart(
            bar_distribution(
                meta_top.sort_values("Số bản nhạc MTG-Jamendo", ascending=True),
                "Thể loại (Metadata)",
                "Số bản nhạc MTG-Jamendo",
                "Top 12 Nhãn Thể loại Trong Kho MTG-Jamendo (Siêu dữ liệu Thật)",
                "Thể loại trong catalog",
                "Số lượng bản nhạc (tracks)",
                caption="Nguồn: MTG-Jamendo Verified Metadata | Lưu ý: phản ánh số lượng bài hát gắn nhãn trong kho, KHÔNG phải sở thích người nghe.",
                horizontal=True,
            ),
            key="lt_meta_baseline",
        )

if "session_survey_records" not in st.session_state:
    st.session_state["session_survey_records"] = pd.DataFrame(columns=list(VOLUNTARY_SURVEY_SCHEMA.keys()))

with st.expander("Thông báo Quyền riêng tư, Biểu mẫu Khảo sát Tự nguyện (Lưu tạm phiên) & Quyền Rút Dữ liệu", expanded=False):
    st.info(SURVEY_PRIVACY_NOTICE, icon="🛡️")
    with st.form("voluntary_survey_form"):
        f1, f2 = st.columns(2)
        with f1:
            gen_id = st.text_input("Mã ẩn danh ngẫu nhiên (`anonymous_listener_id`)", value=f"anon_{uuid.uuid4().hex[:8]}")
            sel_genres = st.multiselect("Thể loại ưa thích (Không bắt buộc)", ["electronic", "pop", "rock", "ambient", "classical", "soundtrack", "chillout", "indie"])
            freq_opt = st.selectbox("Tần suất nghe (Tùy chọn)", ["", "Hàng ngày", "Vài lần/tuần", "Cuối tuần", "Thỉnh thoảng"])
            dur_opt = st.number_input("Thời lượng nghe trung bình phút/ngày (Tùy chọn)", min_value=0.0, max_value=1440.0, value=45.0, step=5.0)
        with f2:
            period_opt = st.selectbox("Khung giờ thường nghe (Tùy chọn)", ["", "Sáng (06-12h)", "Chiều (12-18h)", "Tối (18-22h)", "Đêm (22-06h)"])
            ctx_opt = st.selectbox("Hoàn cảnh nghe (Tùy chọn)", ["", "Học tập / Làm việc", "Thư giãn", "Di chuyển", "Thể thao", "Khác"])
            mood_opt = st.selectbox("Tâm trạng tự báo cáo (Chủ quan, Tùy chọn)", ["", "Tập trung", "Thư thái", "Vui vẻ", "Năng lượng cao", "Suy tư"])
            cohort_opt = st.selectbox("Nhóm tham gia (Tùy chọn)", ["", "Học sinh / Sinh viên", "Người đi làm", "Nhóm tự chọn"])
        consent_chk = st.checkbox("Tôi tự nguyện đồng ý chia sẻ phản hồi ẩn danh phục vụ minh họa học thuật (không thu thập PII).", value=False)
        submit_survey = st.form_submit_button("Kiểm định & Lưu tạm trong Phiên Hiện tại")

        if submit_survey:
            row_df = pd.DataFrame(
                [
                    {
                        "anonymous_listener_id": gen_id.strip(),
                        "survey_date": pd.Timestamp.now().strftime("%Y-%m-%d"),
                        "preferred_genres": "|".join(sel_genres),
                        "listening_frequency": freq_opt or None,
                        "average_listening_duration": dur_opt,
                        "preferred_listening_period": period_opt or None,
                        "listening_context": ctx_opt or None,
                        "self_reported_mood": mood_opt or None,
                        "participant_group": cohort_opt or None,
                        "consent_given": consent_chk,
                    }
                ]
            )
            combined = pd.concat([st.session_state["session_survey_records"], row_df], ignore_index=True)
            val_res = validate_survey_dataframe(combined)
            if not val_res.valid:
                st.error("Từ chối bản ghi: " + "; ".join(val_res.errors), icon="❌")
            else:
                st.session_state["session_survey_records"] = combined
                st.success(f"Đã kiểm định hợp lệ bản ghi ẩn danh `{gen_id.strip()}` (chỉ lưu tạm trong phiên, không ghi vào metadata MTG-Jamendo).", icon="✅")

    if not st.session_state["session_survey_records"].empty:
        st.caption(f"Số bản ghi tự nguyện tạm trong phiên hiện tại: {len(st.session_state['session_survey_records'])}")
        del_id = st.text_input("Nhập `anonymous_listener_id` muốn xóa dữ liệu", value="", key="delete_anon_id")
        if st.button("Xóa Dữ liệu Theo Mã Ẩn danh"):
            cleaned_s, _, receipt = delete_listener_records_by_id(st.session_state["session_survey_records"], pd.DataFrame(), del_id)
            st.session_state["session_survey_records"] = cleaned_s
            render_provenance_summary(
                "Biên nhận Xóa Dữ liệu Ẩn danh",
                receipt,
                download_filename="listener_deletion_receipt.json",
                download_key="lt12_del_receipt_dl",
            )

st.divider()
use_synth = st.toggle(
    "Bật Chế độ Dữ liệu Mô phỏng Người nghe (Chỉ phục vụ kiểm thử giao diện)",
    value=False,
    key="listener_synth_toggle",
)

if not use_synth:
    render_status_panel(
        "SYNTHETIC_ONLY",
        "Chưa có dữ liệu khảo sát hoặc phiên nghe thực tế",
        "Chưa có dữ liệu khảo sát hoặc phiên nghe thật để dựng biểu đồ thực nghiệm. Hãy bật nút Chế độ Dữ liệu Mô phỏng ở trên nếu muốn kiểm thử giao diện trực quan 5 phân hệ.",
        lang="vi",
    )
else:
    render_synthetic_warning_banner(extra_origin=SYNTHETIC_LISTENER_ORIGIN)
    survey_df, sessions_df = generate_synthetic_listener_demo()
    data_lbl = SYNTHETIC_LISTENER_ORIGIN

    tab_a, tab_b, tab_c, tab_d, tab_e = st.tabs(
        [
            "A · Sở thích Thể loại",
            "B · Thói quen Nghe nhạc",
            "C · Âm nhạc & Tâm trạng",
            "D · Phân khúc Người nghe",
            "E · Xu hướng Theo thời gian",
        ]
    )

    with tab_a:
        res_a = analyze_genre_preferences(survey_df, metadata_df=df_meta)
        c1, c2 = st.columns(2)
        bar_fig, donut_fig = genre_preference_bar_and_donut(res_a["genre_counts_df"], data_lbl)
        with c1:
            render_plotly_chart(bar_fig, key="lt_bar")
        with c2:
            render_plotly_chart(donut_fig, key="lt_donut")
        if not res_a["cohort_genre_df"].empty:
            render_plotly_chart(cohort_stacked_bar_chart(res_a["cohort_genre_df"], data_lbl), key="lt_stacked")

        st.markdown("#### So sánh Sở thích & Thời lượng Giữa Hai Nhóm Tham gia (Kèm Thiên kiến Lấy mẫu)")
        p_groups = sorted(survey_df["participant_group"].dropna().astype(str).unique().tolist()) if "participant_group" in survey_df.columns else []
        g_choices = res_a["genre_counts_df"]["Thể loại"].tolist() if not res_a["genre_counts_df"].empty else ["electronic", "rock"]
        if len(p_groups) >= 2 and g_choices:
            gc1, gc2, gc3 = st.columns(3)
            with gc1:
                cmp_ga = st.selectbox("Nhóm A", p_groups, index=0, key="lt_cmp_ga")
            with gc2:
                cmp_gb = st.selectbox("Nhóm B", p_groups, index=1, key="lt_cmp_gb")
            with gc3:
                cmp_genre = st.selectbox("Thể loại So sánh", g_choices, index=0, key="lt_cmp_genre")
            if cmp_ga == cmp_gb:
                st.info("Chọn hai nhóm khác nhau để kiểm định chênh lệch tỷ lệ và thời lượng.")
            else:
                cmp_res = compare_listener_groups(survey_df, cmp_ga, cmp_gb, target_genre=cmp_genre)
                if cmp_res.get("valid"):
                    ga_i, gb_i = cmp_res["group_a"], cmp_res["group_b"]
                    sm_meta = cmp_res["sampling_metadata"]
                    m1, m2, m3 = st.columns(3)
                    m1.metric(
                        f"{ga_i['name']} (n={ga_i['n']})",
                        f"{ga_i['share_pct']}%",
                        f"Wilson 95% CI: [{ga_i['wilson_ci95'][0]}%, {ga_i['wilson_ci95'][1]}%]",
                    )
                    m2.metric(
                        f"{gb_i['name']} (n={gb_i['n']})",
                        f"{gb_i['share_pct']}%",
                        f"Wilson 95% CI: [{gb_i['wilson_ci95'][0]}%, {gb_i['wilson_ci95'][1]}%]",
                    )
                    pt = cmp_res["proportion_hypothesis_test"]
                    m3.metric(
                        "Chi-square Tỷ lệ",
                        f"p={pt['p_value']:.4g}",
                        f"Cramér's V={pt['effect_size_value']:.3f} ({pt['effect_size_magnitude']})",
                    )
                    if cmp_res.get("duration_hypothesis_test"):
                        dt = cmp_res["duration_hypothesis_test"]
                        st.caption(
                            f"Thời lượng nghe TB giữa 2 nhóm ({dt['test_name']}): `{dt['conclusion']}` · "
                            f"Phương pháp mẫu: {sm_meta['sampling_method']} (Thiếu dữ liệu: {sm_meta['missing_data_rate_pct']}%). "
                            f"{sm_meta['potential_sampling_bias']}"
                        )

    with tab_b:
        res_b = analyze_listening_habits(survey_df, sessions_df)
        render_plotly_chart(listening_time_heatmap(res_b["heatmap_df"], data_lbl), key="lt_heatmap")
        b1, b2 = st.columns(2)
        with b1:
            render_plotly_chart(weekly_listening_chart(res_b["weekly_df"], data_lbl), key="lt_weekly")
        with b2:
            render_plotly_chart(duration_distribution_chart(res_b["duration_df"], data_lbl), key="lt_dur")

    with tab_c:
        res_c = analyze_music_and_mood(survey_df, sessions_df)
        st.warning(res_c["caution_note"], icon="🛡️")
        st.caption(f"Trạng thái Acousticness: `{res_c['acousticness_status']}`")
        c_left, c_right = st.columns(2)
        with c_left:
            if not res_c["mood_genre_df"].empty:
                render_plotly_chart(mood_genre_heatmap(res_c["mood_genre_df"], data_lbl), key="lt_mood_hm")
        with c_right:
            if not res_c["mood_acoustic_df"].empty:
                ac_metric = st.radio(
                    "Đặc trưng Âm thanh Đối chiếu",
                    ["tempo_bpm", "rms_mean"],
                    format_func=lambda m: "Nhịp độ Tempo (BPM)" if m == "tempo_bpm" else "Năng lượng RMS (Amplitude)",
                    horizontal=True,
                    key="lt_mood_metric",
                )
                y_lbl = "Nhịp độ mô phỏng (BPM)" if ac_metric == "tempo_bpm" else "Năng lượng hiệu dụng RMS (biên độ)"
                fig_tempo = px.box(
                    res_c["mood_acoustic_df"],
                    x="self_reported_mood",
                    y=ac_metric,
                    color="self_reported_mood",
                    labels={"self_reported_mood": "Tâm trạng tự báo cáo", ac_metric: y_lbl},
                )
                apply_scientific_theme(
                    fig_tempo,
                    f"Phân bố {y_lbl} Theo Tâm trạng Tự báo cáo",
                    f"Nguồn: Phiên nghe mô phỏng UI | Trạng thái: {data_lbl} | Đơn vị: {'BPM' if ac_metric == 'tempo_bpm' else 'biên độ'} | Cách đọc: hộp biểu thị trung vị & IQR, không kết luận nhân quả",
                    height=400,
                )
                render_plotly_chart(fig_tempo, key="lt_mood_tempo")

    with tab_d:
        d1, d2 = st.columns([2, 1])
        with d1:
            seg_method = st.radio(
                "Thuật toán Phân nhóm Hành vi",
                ["kmeans", "hierarchical"],
                format_func=lambda m: "K-Means Clustering" if m == "kmeans" else "Hierarchical Clustering (Agglomerative)",
                horizontal=True,
                key="lt_seg_method",
            )
        with d2:
            k_seg = st.slider("Số nhóm người nghe (K)", min_value=2, max_value=5, value=3, key="lt_seg_k")

        res_d = segment_listeners(survey_df, sessions_df, method=seg_method, n_clusters=k_seg)
        s1, s2, s3 = st.columns(3)
        s1.metric("Silhouette Score (Cao hơn tốt hơn)", f"{res_d['silhouette']:.3f}")
        s2.metric("Davies–Bouldin Index (Thấp hơn tốt hơn)", f"{res_d['davies_bouldin']:.3f}")
        s3.metric("Calinski–Harabasz (Cao hơn tốt hơn)", f"{res_d['calinski_harabasz']:.1f}")
        st.caption(res_d["k_selection_note"])
        render_plotly_chart(
            listener_segmentation_scatter(
                res_d["points_df"],
                res_d["variance_ratio_2d"],
                "K-Means" if seg_method == "kmeans" else "Hierarchical",
                data_lbl,
            ),
            key="lt_seg_pca",
        )
        st.markdown("#### Hồ sơ Hành vi Trung bình Theo Nhóm (Chỉ phục vụ kiểm thử UI)")
        st.dataframe(res_d["profile_df"], width="stretch", hide_index=True)

    with tab_e:
        res_e = analyze_music_trends(sessions_df, survey_df, min_periods_for_forecast=6)
        fc_lbl = get_ui_status_meta(str(res_e["forecast_status"]), "vi")["label"]
        st.warning(
            f"**Trạng thái Dự báo Tương lai — {fc_lbl} (`{res_e['forecast_status']}`):** "
            "Dự án không tạo mô hình dự báo xu hướng thực tế chừng nào chưa có chuỗi thời gian lịch sử đủ dài từ dữ liệu người nghe thật.",
            icon="⏳",
        )
        render_plotly_chart(
            music_trend_over_time_chart(res_e["monthly_trend_df"], data_lbl, res_e["forecast_status"]),
            key="lt_trend_line",
        )
        ma_choice = st.radio(
            "Độ phân giải Moving Average (Theo tuần / Theo ngày)",
            ["weekly", "daily"],
            format_func=lambda v: "Theo tuần (Moving Avg 3 tuần)" if v == "weekly" else "Theo ngày (Moving Avg 7 ngày)",
            horizontal=True,
            key="lt_ma_res",
        )
        if ma_choice == "weekly" and not res_e["weekly_trend_df"].empty:
            fig_ma = px.line(
                res_e["weekly_trend_df"],
                x="Tuần",
                y=["Số phiên", "Moving Avg (3 tuần)"],
                markers=True,
                labels={"value": "Số phiên nghe", "variable": "Chuỗi"},
            )
            render_plotly_chart(
                apply_scientific_theme(fig_ma, "Chuỗi Phiên nghe Theo Tuần & Moving Average 3 Tuần", f"Trạng thái: {data_lbl}", height=360),
                key="lt_ma_weekly",
            )
        elif ma_choice == "daily" and not res_e["daily_trend_df"].empty:
            fig_ma = px.line(
                res_e["daily_trend_df"],
                x="Ngày",
                y=["Số phiên", "Moving Avg (7 ngày)"],
                labels={"value": "Số phiên nghe", "variable": "Chuỗi"},
            )
            render_plotly_chart(
                apply_scientific_theme(fig_ma, "Chuỗi Phiên nghe Theo Ngày & Moving Average 7 Ngày", f"Trạng thái: {data_lbl}", height=360),
                key="lt_ma_daily",
            )

        e1, e2, e3 = st.columns(3)
        with e1:
            st.markdown("#### Biến động Thể loại (Nửa đầu vs Nửa sau)")
            st.dataframe(res_e["trend_delta_df"], width="stretch", hide_index=True)
        with e2:
            st.markdown("#### Khung Giờ Nghe Nhạc Tự Báo cáo")
            if not res_e["seasonal_df"].empty:
                st.dataframe(res_e["seasonal_df"], width="stretch", hide_index=True)
        with e3:
            st.markdown("#### Change Point Detection (|Z| ≥ 1.8 — Heuristic)")
            if not res_e["change_points_df"].empty:
                st.dataframe(res_e["change_points_df"], width="stretch", hide_index=True)
            else:
                st.info("Không ghi nhận tuần biến động đột biến vượt ngưỡng heuristic |Z| ≥ 1.8.")
            st.caption("Ngưỡng |Z| ≥ 1.8 là quy tắc heuristic khám phá trên chuỗi tuần mô phỏng, không phải kiểm định ý nghĩa thống kê p < α.")
