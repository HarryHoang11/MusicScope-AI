"""Trang 01: Tổng quan Dự án & Tập dữ liệu MTG-Jamendo đã Xác minh."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.backup_datasets import render_backup_datasets_overview
from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from src.i18n.vi import PAGE_TEXT, translate_runtime_status
from src.services.analytics_service import (
    get_license_summary_dict,
    get_split_audit_dict,
    get_verified_overview_metrics,
)
from src.visualization.plotly_charts import bar_distribution

txt = PAGE_TEXT["01"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

ov = get_verified_overview_metrics()
st_info = ov["status"]
split_audit = get_split_audit_dict()
lic_summary = get_license_summary_dict()

r1c1, r1c2, r1c3, r1c4 = st.columns(4)
render_kpi_card(r1c1, "Tổng số Bản nhạc Siêu dữ liệu", f"{ov['total_metadata_tracks']:,}", "Nguồn raw_30s_cleantags_50artists.tsv")
render_kpi_card(r1c2, "Số lượng Nghệ sĩ Duy nhất", f"{ov['total_artists']:,}", "Đã kiểm tra không trùng giữa các tập chia")
render_kpi_card(r1c3, "Số nhãn Thể loại (Genre)", f"{ov['genre_tag_count']}", f"Nhạc cụ: {ov['instrument_tag_count']} | Cảm xúc: {ov['mood_tag_count']}")
render_kpi_card(r1c4, "Bản ghi Giấy phép Hợp lệ", f"{ov['eligible_license_count']:,}", f"Trên tổng {ov['license_entries_total']:,} bản ghi")

r2c1, r2c2, r2c3, r2c4 = st.columns(4)
render_kpi_card(r2c1, "Ứng viên Pilot", f"{ov['pilot_candidates_count']}", "Bucket 10 (train 211 / val 61 / test 77)")
render_kpi_card(r2c2, "Audio Hiện có Cục bộ", f"{ov['locally_available_audio']}", "Thiếu archive raw_30s_audio-10.tar")
render_kpi_card(r2c3, "Audio Giải mã Thành công", f"{ov['successfully_decoded_audio']}", f"Cổng Phase 2.1: {translate_runtime_status(st_info.phase_2_1_gate)}")
render_kpi_card(
    r2c4,
    "Trạng thái Thực nghiệm ML",
    translate_runtime_status(st_info.ml_experiments_status),
    f"Truy cập: {translate_runtime_status(st_info.phase_2_2_decision)}",
)

funnel_df = pd.DataFrame(
    [
        {"Giai đoạn": "1. Siêu dữ liệu chính thức", "Số bản nhạc": ov["total_metadata_tracks"]},
        {"Giai đoạn": "2. Có gắn nhãn thể loại", "Số bản nhạc": ov["genre_tagged_tracks"]},
        {"Giai đoạn": "3. Đa nhãn thể loại (>=2)", "Số bản nhạc": ov["multi_label_genre_tracks"]},
        {"Giai đoạn": "4. Giấy phép hợp lệ (Non-ND)", "Số bản nhạc": ov["eligible_license_count"]},
        {"Giai đoạn": "5. Ứng viên Pilot (Bucket 10)", "Số bản nhạc": ov["pilot_candidates_count"]},
        {"Giai đoạn": "6. Audio thật giải mã cục bộ", "Số bản nhạc": ov["successfully_decoded_audio"]},
    ]
)
col_l, col_r = st.columns(2)
with col_l:
    render_plotly_chart(
        bar_distribution(
            funnel_df,
            "Giai đoạn",
            "Số bản nhạc",
            "Phễu Khả dụng Dữ liệu Đã Xác minh",
            "Giai đoạn Pipeline",
            "Số lượng bản nhạc",
            caption="Nguồn: MTG-Jamendo (commit cafd8e20c2) và manifest cục bộ đã kiểm toán",
            horizontal=True,
        ),
        key="ov_funnel",
    )
with col_r:
    lic_df = pd.DataFrame([{"Giấy phép": k, "Số bản nhạc": v} for k, v in lic_summary.items()])
    render_plotly_chart(
        bar_distribution(
            lic_df,
            "Giấy phép",
            "Số bản nhạc",
            "Phân bố Giấy phép Creative Commons (audio_licenses.txt)",
            "Loại giấy phép Creative Commons",
            "Số lượng bản nhạc",
            caption="Các bản nhạc ND & Khác được đánh dấu REQUIRES_REVIEW và loại khỏi Pilot",
            horizontal=True,
        ),
        key="ov_lic",
    )

st.markdown("## Toàn vẹn Tập chia `split-0` & Mức độ Sẵn sàng Pipeline")
if split_audit:
    genre_sub = split_audit.get("genre_subset", {})
    st.json(
        {
            "split_id": genre_sub.get("split_id"),
            "artist_overlap_counts": genre_sub.get("artist_overlap_counts"),
            "track_overlap_counts": genre_sub.get("track_overlap_counts"),
            "cross_split_audio_sha256_groups": genre_sub.get("audio_checksum_audit", {}).get("cross_split_duplicate_hash_count"),
            "phase_2_1_gate_vi": translate_runtime_status(st_info.phase_2_1_gate),
            "phase_2_2_decision_vi": translate_runtime_status(st_info.phase_2_2_decision),
        }
    )

pipeline_df = pd.DataFrame(
    [
        {"Giai đoạn": "Thu thập siêu dữ liệu & Kiểm tra cấu trúc", "Trạng thái": "ĐÃ XÁC MINH", "Chi tiết": "Đã đối chiếu SHA-256 cho 31 tệp chính thức"},
        {"Giai đoạn": "Kiểm toán tập chia không trùng nghệ sĩ (split-0)", "Trạng thái": "ĐÃ XÁC MINH", "Chi tiết": "0 trùng nghệ sĩ/track; đã loại 25 nhóm SHA-256 trùng xuyên split"},
        {"Giai đoạn": "Kiểm toán giấy phép từng bản nhạc (55.701)", "Trạng thái": "ĐÃ XÁC MINH", "Chi tiết": "36.728 HỢP LỆ (ELIGIBLE); 18.973 CẦN RÀ SOÁT / LOẠI"},
        {"Giai đoạn": "Mở khóa Tập Audio Pilot (Bucket 10)", "Trạng thái": translate_runtime_status(st_info.audio_status), "Chi tiết": "0/349 bản nhạc cục bộ (chưa có raw_30s_audio-10.tar)"},
        {"Giai đoạn": "Huấn luyện Mô hình Học máy Trên Dữ liệu Thật", "Trạng thái": translate_runtime_status(st_info.ml_experiments_status), "Chi tiết": "Bị chặn cho tới khi Audio Pilot vượt qua kiểm định"},
    ]
)
st.dataframe(pipeline_df, use_container_width=True, hide_index=True)

render_backup_datasets_overview()
