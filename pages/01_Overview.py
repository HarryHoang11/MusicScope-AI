"""Trang 01: Tổng quan Dự án & Tập dữ liệu MTG-Jamendo đã Xác minh."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.backup_datasets import render_backup_datasets_overview
from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_provenance_summary
from src.i18n.vi import PAGE_TEXT, get_ui_status_meta, translate_runtime_status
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
render_kpi_card(r1c1, "Tổng số Bản nhạc Siêu dữ liệu", f"{ov['total_metadata_tracks']:,}", "Danh mục MTG-Jamendo đã xác minh (Schema v2)")
render_kpi_card(r1c2, "Số lượng Nghệ sĩ Duy nhất", f"{ov['total_artists']:,}", "Đã kiểm tra không trùng giữa các tập chia")
render_kpi_card(r1c3, "Số nhãn Thể loại (Genre)", f"{ov['genre_tag_count']}", f"Nhạc cụ: {ov['instrument_tag_count']} | Cảm xúc: {ov['mood_tag_count']}")
render_kpi_card(r1c4, "Bản ghi Giấy phép Hợp lệ", f"{ov['eligible_license_count']:,}", f"Trên tổng {ov['license_entries_total']:,} bản ghi")

r2c1, r2c2, r2c3, r2c4 = st.columns(4)
render_kpi_card(r2c1, "Ứng viên Pilot", f"{ov['pilot_candidates_count']}", "Bucket 10 (train 211 / val 61 / test 77)")
render_kpi_card(r2c2, "Audio Hiện có Cục bộ", f"{ov['locally_available_audio']}", "Kho âm thanh Pilot chưa tải về cục bộ")
render_kpi_card(r2c3, "Audio Giải mã Thành công", f"{ov['successfully_decoded_audio']}", f"Kiểm định Audio: {get_ui_status_meta(st_info.phase_2_1_gate, 'vi')['label']}")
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
    audit_summary = {
        "split_id": genre_sub.get("split_id"),
        "artist_overlap_counts": genre_sub.get("artist_overlap_counts"),
        "track_overlap_counts": genre_sub.get("track_overlap_counts"),
        "cross_split_audio_sha256_groups": genre_sub.get("audio_checksum_audit", {}).get("cross_split_duplicate_hash_count"),
        "phase_2_1_gate": get_ui_status_meta(st_info.phase_2_1_gate, "vi")["label"],
        "phase_2_2_decision": get_ui_status_meta(st_info.phase_2_2_decision, "vi")["label"],
    }
    render_provenance_summary(
        "Kiểm toán Phân tách Tập dữ liệu (split-0)",
        audit_summary,
        label_map={
            "split_id": "Mã tập chia (Split ID)",
            "artist_overlap_counts": "Số nghệ sĩ trùng chéo giữa các tập",
            "track_overlap_counts": "Số bản nhạc trùng chéo giữa các tập",
            "cross_split_audio_sha256_groups": "Nhóm SHA-256 trùng chéo đã kiểm soát",
            "phase_2_1_gate": "Trạng thái kiểm định Audio",
            "phase_2_2_decision": "Trạng thái truy cập dữ liệu",
        },
        download_filename="split_audit_summary.json",
        download_key="ov01_split_audit_dl",
    )

pipeline_df = pd.DataFrame(
    [
        {"Giai đoạn": "Thu thập siêu dữ liệu & Kiểm tra cấu trúc", "Trạng thái": "Sẵn sàng", "Chi tiết": "Đã đối chiếu SHA-256 cho 31 tệp chính thức"},
        {"Giai đoạn": "Kiểm toán tập chia không trùng nghệ sĩ (split-0)", "Trạng thái": "Sẵn sàng", "Chi tiết": "0 trùng nghệ sĩ/track; đã loại 25 nhóm SHA-256 trùng xuyên split"},
        {"Giai đoạn": "Kiểm toán giấy phép từng bản nhạc (55.701)", "Trạng thái": "Sẵn sàng", "Chi tiết": "36.728 hợp lệ (CC không cấm phái sinh); 18.973 cần rà soát / loại"},
        {"Giai đoạn": "Mở khóa Tập Audio Pilot (Bucket 10)", "Trạng thái": get_ui_status_meta("AUDIO_MISSING", "vi")["label"], "Chi tiết": "0/349 tệp audio cục bộ (kho âm thanh Pilot chưa tải về)"},
        {"Giai đoạn": "Huấn luyện Mô hình Học máy Trên Dữ liệu Thật", "Trạng thái": get_ui_status_meta("NOT_TRAINED", "vi")["label"], "Chi tiết": "Chưa thực hiện cho tới khi Audio Pilot vượt qua kiểm định"},
    ]
)
st.dataframe(pipeline_df, width="stretch", hide_index=True)

render_backup_datasets_overview()
