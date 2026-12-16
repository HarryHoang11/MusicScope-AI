"""Trang 13: Music Similarity — Phân tích & Tìm kiếm Độ tương đồng Âm nhạc."""

from __future__ import annotations

import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_empty_state, render_status_panel, render_synthetic_warning_banner, render_user_error
from src.i18n.vi import PAGE_TEXT, STATUS_TEXT, get_ui_status_meta
from src.services.unified_data_service import load_unified_mtg_catalog_view
from src.services.analytics_service import get_feature_dataset_for_page
from src.services.music_similarity import (
    SIMILARITY_METRIC_DOCS,
    SIMILARITY_SCALER_DOCS,
    get_available_similarity_features,
    prepare_scaled_similarity_pool,
    search_similar_tracks,
)
from src.visualization.similarity_charts import (
    similarity_matrix_heatmap,
    similarity_pca_scatter,
    similarity_radar_chart,
    top_similar_tracks_bar,
)

txt = PAGE_TEXT["13"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

render_status_panel(
    "AUDIO_MISSING",
    "Nguồn đặc trưng cho Phân tích Tương đồng",
    "Chưa có đặc trưng âm thanh trích xuất từ MP3 MTG-Jamendo thật. Bạn có thể chạy phân tích tương đồng trên siêu dữ liệu thật (55.609 tracks) hoặc bật chế độ kiểm thử trên dữ liệu mô phỏng (65 đặc trưng Librosa).",
    lang="vi",
)

mode = st.radio(
    "Chọn Nguồn Đặc trưng Đầu vào",
    ["metadata_real", "synthetic_audio"],
    format_func=lambda m: (
        "Siêu dữ liệu Thật MTG-Jamendo (Metadata-based Similarity — 55.609 tracks)"
        if m == "metadata_real"
        else "Dữ liệu Mô phỏng 65 Đặc trưng Librosa (SYNTHETIC DATA — Chỉ kiểm thử UI)"
    ),
    horizontal=True,
    key="sim_dataset_mode",
)

is_metadata_only = mode == "metadata_real"
if is_metadata_only:
    df_src, _ = load_unified_mtg_catalog_view()
    origin_lbl = "CHỈ SỬ DỤNG SIÊU DỮ LIỆU ĐÃ XÁC MINH (KHÔNG PHẢI ĐẶC TRƯNG ÂM THANH)"
    st.info(
        "**METADATA-BASED SIMILARITY:** Chỉ sử dụng các trường số thực sự có trong bảng siêu dữ liệu hợp nhất MTG-Jamendo "
        "(`duration_seconds`, `n_genre_tags`, `n_instrument_tags`, `n_mood_theme_tags`, `n_total_tags`). "
        "Không sử dụng dữ liệu Spotify.",
        icon="ℹ️",
    )
else:
    df_src, _, _ = get_feature_dataset_for_page(use_synthetic_preview=True)
    render_synthetic_warning_banner()
    origin_lbl = STATUS_TEXT["SYNTHETIC_ORIGIN"]

avail_feats = get_available_similarity_features(df_src, is_metadata_only=is_metadata_only)
default_feats = avail_feats if is_metadata_only else avail_feats[:12]

with st.expander("Giải thích các Phép đo Độ tương đồng & Chuẩn hóa Dữ liệu (Ưu / Nhược điểm)", expanded=False):
    for m_key, m_info in SIMILARITY_METRIC_DOCS.items():
        st.markdown(f"- **{m_info['label']} (`{m_key}`):** *Ưu điểm:* {m_info['pros']} · *Nhược điểm:* {m_info['cons']}")
    st.markdown("**Các bộ chuẩn hóa hỗ trợ (fit chỉ trên tập tham chiếu để chống rò rỉ):**")
    for s_key, s_info in SIMILARITY_SCALER_DOCS.items():
        st.markdown(f"- **{s_info['label']} (`{s_key}`):** {s_info['description']}")

c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
with c1:
    sel_feats = st.multiselect("Chọn Đặc trưng So sánh", avail_feats, default=default_feats, key="sim_feats")
with c2:
    metric_choice = st.selectbox(
        "Phương pháp Similarity",
        list(SIMILARITY_METRIC_DOCS.keys()),
        format_func=lambda k: SIMILARITY_METRIC_DOCS[k]["label"],
        key="sim_metric",
    )
with c3:
    scaler_choice = st.selectbox(
        "Chuẩn hóa Đặc trưng",
        list(SIMILARITY_SCALER_DOCS.keys()),
        format_func=lambda k: SIMILARITY_SCALER_DOCS[k]["label"],
        key="sim_scaler",
    )
with c4:
    top_k = st.selectbox("Số kết quả (Top-K)", [5, 10, 20], index=1, key="sim_topk")

# Với metadata 55,609 tracks, lọc danh sách lựa chọn truy vấn mượt theo bucket/đầu danh sách + nhập mã tùy chọn
track_sample = df_src["track_id"].astype(str).head(500).tolist()
q_col1, q_col2 = st.columns([2, 2])
with q_col1:
    picked_track = st.selectbox("Chọn Track Truy vấn (Top 500 đầu danh mục)", track_sample, key="sim_pick_track")
with q_col2:
    manual_track = st.text_input("Hoặc nhập chính xác `track_id` bất kỳ (tùy chọn)", value="", key="sim_manual_track").strip()

query_id = manual_track or picked_track

if not sel_feats:
    render_empty_state("Chưa chọn đặc trưng tương đồng", "Vui lòng chọn ít nhất 1 đặc trưng hợp lệ để tính độ tương đồng.")
else:
    with st.spinner("Đang chuẩn hóa đặc trưng & tìm bản nhạc tương đồng..."):
        pool = prepare_scaled_similarity_pool(
            df_src,
            sel_feats,
            scaler_name=scaler_choice,
            reference_split="train",
            is_metadata_only=is_metadata_only,
        )
        res = search_similar_tracks(pool, query_id, metric=metric_choice, top_k=top_k)

    if not res.get("valid", False):
        render_user_error(
            "Không thể thực hiện truy vấn độ tương đồng",
            str(res.get("reason") or "Thông số truy vấn hoặc mã track chưa phù hợp với tập dữ liệu đang chọn."),
            recovery_steps=["Kiểm tra lại mã track hoặc chọn phép đo Euclidean / Cosine", "Đảm bảo có ít nhất 2 đặc trưng biến thiên nếu dùng Pearson/Mahalanobis"],
            context_tag="similarity_13",
            use_alert_box=True,
        )
    else:
        for w in res.get("warnings", []):
            st.warning(w, icon="⚠️")

        k1, k2, k3, k4 = st.columns(4)
        render_kpi_card(k1, "Track Truy vấn", res["query_track_id"], "Khớp từ tập dữ liệu hợp lệ")
        sim_mode_sub = (
            f"{get_ui_status_meta('METADATA_ONLY', 'vi')['label']} (Chưa có audio)"
            if is_metadata_only
            else get_ui_status_meta("SYNTHETIC_ONLY", "vi")["label"]
        )
        render_kpi_card(k2, "Chế độ Phân tích", "Metadata-based" if is_metadata_only else "Mô phỏng 65F", sim_mode_sub)
        render_kpi_card(k3, "Số đặc trưng dùng", f"{len(pool['feature_cols'])}", f"Loại hằng số: {len(res['dropped_constant_features'])}")
        render_kpi_card(k4, "Số Kết quả Trả về", f"Top {res['top_k']}", f"Phép đo: {SIMILARITY_METRIC_DOCS[metric_choice]['label']}")

        st.info(res["fit_scope_note"], icon="🛡️")
        st.markdown("## Bảng Xếp hạng Bản nhạc Tương đồng & Giải thích Đặc trưng")
        st.dataframe(res["results_df"], width="stretch", hide_index=True)

        tab_bar, tab_hm, tab_pca, tab_rad = st.tabs(
            [
                "Top Tracks Tương đồng",
                "Ma trận & Heatmap Tương đồng",
                "Trực quan PCA 2D",
                "Biểu đồ Radar So sánh",
            ]
        )
        with tab_bar:
            render_plotly_chart(top_similar_tracks_bar(res["results_df"], query_id, metric_choice, origin_lbl), key="sim_bar_fig")
        with tab_hm:
            render_plotly_chart(similarity_matrix_heatmap(res["heatmap_df"], metric_choice, origin_lbl), key="sim_hm_fig")
        with tab_pca:
            if not res["pca_df"].empty:
                render_plotly_chart(similarity_pca_scatter(res["pca_df"], res["pca_evr"], origin_lbl), key="sim_pca_fig")
            else:
                st.info("Cần tối thiểu 2 đặc trưng biến thiên để chiếu PCA 2D.")
        with tab_rad:
            if res["radar_series"] and len(res["radar_series"][0]["features"]) >= 3:
                render_plotly_chart(similarity_radar_chart(res["radar_series"], origin_lbl), key="sim_radar_fig")
            else:
                st.info("Biểu đồ Radar yêu cầu ít nhất 3 đặc trưng đang chọn.")
