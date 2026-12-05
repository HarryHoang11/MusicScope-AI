"""MusicScope AI — Trung tâm điều hành nền tảng phân tích âm nhạc."""

from __future__ import annotations

import streamlit as st

from dashboard.components.metrics import render_kpi_card
from dashboard.components.sidebar import render_sidebar
from dashboard.components.status import render_page_header
from dashboard.theme import inject_theme
from src.i18n.vi import COMMON, PAGE_TEXT, translate_runtime_status
from src.services.analytics_service import get_verified_overview_metrics

txt = PAGE_TEXT["home"]
st.set_page_config(
    page_title=f"{txt['page_title']} | MusicScope AI",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()
render_sidebar()
render_page_header(txt["hero_title"], txt["hero_sub"])

overview = get_verified_overview_metrics()
st_info = overview["status"]

c1, c2, c3, c4 = st.columns(4, gap="medium")
render_kpi_card(c1, "Bản nhạc siêu dữ liệu đã xác minh", f"{overview['total_metadata_tracks']:,}", "Nguồn MTG-Jamendo · tập dữ liệu đã kiểm toán")
render_kpi_card(c2, "Nghệ sĩ duy nhất", f"{overview['total_artists']:,}", "Tập chia tách biệt nghệ sĩ")
render_kpi_card(c3, "Giấy phép hợp lệ", f"{overview['eligible_license_count']:,}", "Đã áp dụng bộ lọc giấy phép")
render_kpi_card(
    c4,
    "Audio giải mã cục bộ",
    f"{overview['successfully_decoded_audio']}",
    f"Ứng viên Pilot: {overview['pilot_candidates_count']} · {translate_runtime_status(st_info.audio_status)}",
)

st.markdown('<div class="ms-section-kicker">WORKSPACE NAVIGATION</div>', unsafe_allow_html=True)
st.markdown("## Khám phá các không gian làm việc")
st.caption("Chọn một nhóm công cụ để bắt đầu. Trạng thái dữ liệu và giới hạn nghiên cứu luôn được hiển thị rõ ràng.")

left, right = st.columns(2, gap="large")
with left:
    with st.container(border=True):
        st.markdown("### 🔎 Khám phá dữ liệu")
        st.caption("Tổng quan tập dữ liệu, kiểm tra giấy phép và tìm hiểu các đặc trưng âm thanh.")
        st.page_link("pages/01_Overview.py", label="01 · Tổng quan", icon="📊", use_container_width=True)
        st.page_link("pages/02_Dataset_Explorer.py", label="02 · Khám phá dữ liệu", icon="🔍", use_container_width=True)
        st.page_link("pages/03_Audio_Features.py", label="03 · Đặc trưng âm thanh", icon="🎛️", use_container_width=True)
        st.page_link("pages/10_Audio_Analyzer.py", label="10 · Phân tích tệp âm thanh", icon="🎧", use_container_width=True)

    with st.container(border=True):
        st.markdown("### 📐 Thống kê & nghiên cứu")
        st.caption("Khảo sát phân phối, kiểm định giả thuyết và đọc tài liệu phương pháp.")
        st.page_link("pages/04_Statistical_Analysis.py", label="04 · Phân tích thống kê", icon="📐", use_container_width=True)
        st.page_link("pages/05_Correlation_Analysis.py", label="05 · Phân tích tương quan", icon="🔗", use_container_width=True)
        st.page_link("pages/11_Research_FAQ.py", label="Research & FAQ", icon="📚", use_container_width=True)

with right:
    with st.container(border=True):
        st.markdown("### 🧠 Phòng thí nghiệm học máy")
        st.caption("Các mô-đun phân cụm, giảm chiều, phân loại và đánh giá mô hình.")
        st.page_link("pages/06_KMeans_Clustering.py", label="06 · Phân cụm K-Means", icon="🧩", use_container_width=True)
        st.page_link("pages/07_PCA_Analysis.py", label="07 · Phân tích PCA", icon="📉", use_container_width=True)
        st.page_link("pages/08_Genre_Classification.py", label="08 · Phân loại thể loại nhạc", icon="🏷️", use_container_width=True)
        st.page_link("pages/09_Model_Evaluation.py", label="09 · Đánh giá mô hình", icon="🎯", use_container_width=True)

    with st.container(border=True):
        st.markdown("### 🎼 Music Intelligence & báo cáo")
        st.caption("Khám phá xu hướng, tìm kiếm tương đồng và xuất báo cáo nghiên cứu.")
        st.page_link("pages/12_Listener_Trends.py", label="Listener Trends", icon="📈", use_container_width=True)
        st.page_link("pages/13_Music_Similarity.py", label="Music Similarity", icon="🧬", use_container_width=True)
        st.page_link("pages/14_Research_Reports.py", label="Research Reports", icon="📝", use_container_width=True)

st.warning(
    "Kho lưu trữ âm thanh MTG-Jamendo thật (data/interim/raw_30s_audio-10.tar) hiện "
    "**CHƯA CÓ TỆP (BLOCKED)** (các kênh tải chính thức trả HTTP 403 / 404). "
    "Hệ thống tuyệt đối không ngụy tạo đặc trưng hay điểm số học máy giả cho MTG-Jamendo. "
    "Bạn có thể khám phá siêu dữ liệu thật ở Trang 01–02, kiểm thử thuật toán ở chế độ "
    "DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN ở Trang 03–09, "
    "hoặc tải tệp âm thanh cá nhân lên Trang 10.",
    icon="⚠️",
)
st.divider()
st.caption(COMMON["footer_text"])
