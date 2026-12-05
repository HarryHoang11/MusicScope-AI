"""MusicScope AI — Trang chủ Điều hành Nền tảng Phân tích Âm nhạc Khoa học."""

from __future__ import annotations

import streamlit as st

from dashboard.components.metrics import render_kpi_card
from dashboard.components.sidebar import render_sidebar
from dashboard.components.status import render_page_header
from dashboard.theme import inject_theme
from src.i18n.vi import COMMON, PAGE_TEXT, translate_runtime_status
from src.services.analytics_service import get_verified_overview_metrics
from src.observability.health import build_health_report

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

c1, c2, c3, c4 = st.columns(4)
render_kpi_card(c1, "Bản nhạc Siêu dữ liệu (Đã xác minh)", f"{overview['total_metadata_tracks']:,}", "Tệp gốc raw_30s_cleantags_50artists.tsv")
render_kpi_card(c2, "Nghệ sĩ Duy nhất (Đã xác minh)", f"{overview['total_artists']:,}", "Đã kiểm toán tập chia tách biệt nghệ sĩ")
render_kpi_card(c3, "Bản nhạc Giấy phép Hợp lệ", f"{overview['eligible_license_count']:,}", "Đã loại 18.973 bản nhạc ND / cần rà soát")
render_kpi_card(
    c4,
    "Audio Giải mã Cục bộ",
    f"{overview['successfully_decoded_audio']}",
    f"Ứng viên Pilot: {overview['pilot_candidates_count']} | {translate_runtime_status(st_info.audio_status)}",
)

st.markdown("### Điều hướng & Mức độ Sẵn sàng Các Mô-đun")
col_a, col_b = st.columns(2)
with col_a:
    st.markdown(
        """
        **Công cụ Siêu dữ liệu Đã Xác minh & Tín hiệu Tức thời (Khả dụng ngay)**
        - **01 · Tổng quan**: Phễu dữ liệu đã xác minh, chất lượng dữ liệu và toàn vẹn tập chia `split-0`.
        - **02 · Khám phá dữ liệu**: Khám phá tương tác 55.609 bản nhạc MTG-Jamendo, lọc theo nhãn/giấy phép/tập chia và xuất CSV hợp lệ.
        - **03 · Đặc trưng âm thanh**: Đặc tả 65 đặc trưng Librosa độc lập và chế độ xem trước dữ liệu tổng hợp có gắn nhãn.
        - **10 · Phân tích tệp âm thanh**: Tải lên tệp WAV/MP3/FLAC/OGG cục bộ để phân tích dạng sóng, phổ Mel và MFCC tức thời.
        """
    )
with col_b:
    st.markdown(
        """
        **Mô-đun Nghiên cứu Phụ thuộc Audio Thật (Đang chờ Archive chính thức)**
        - **04 · Phân tích thống kê & 05 · Phân tích tương quan**: Thống kê mô tả, kiểm định chuẩn, Pearson/Spearman + hiệu chỉnh Benjamini–Hochberg FDR.
        - **06 · Phân cụm K-Means & 07 · Phân tích thành phần chính (PCA)**: Phân cụm không giám sát, Elbow/Silhouette, PCA 2D/3D, so sánh trước/sau.
        - **08 · Phân loại thể loại nhạc & 09 · Đánh giá mô hình**: Phân loại đa nhãn OVR không trùng nghệ sĩ và báo cáo đánh giá toàn diện.
        """
    )

st.warning(
    "Kho lưu trữ âm thanh MTG-Jamendo thật (`data/interim/raw_30s_audio-10.tar`) hiện **CHƯA CÓ TỆP (`BLOCKED`)** "
    "(các kênh tải chính thức trả HTTP 403 / 404). Hệ thống tuyệt đối không ngụy tạo đặc trưng hay điểm số học máy giả cho MTG-Jamendo. "
    "Bạn có thể khám phá siêu dữ liệu thật ở Trang 01–02, kiểm thử thuật toán ở chế độ "
    "`DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN` ở Trang 03–09, hoặc tải tệp âm thanh cá nhân lên Trang 10.",
    icon="⚠️",
)
with st.expander("Kiểm tra sức khỏe hệ thống (Application Health)", expanded=False):
    health = build_health_report()
    health_labels = {
        "HEALTHY": "KHỎE MẠNH",
        "DEGRADED": "HOẠT ĐỘNG CÓ GIỚI HẠN",
        "UNAVAILABLE": "KHÔNG KHẢ DỤNG",
    }
    health_label = health_labels.get(health["overall"], "KHÔNG XÁC ĐỊNH")
    if health["overall"] == "HEALTHY":
        st.success(f"Trạng thái: {health_label} — {health['summary']}")
    elif health["overall"] == "DEGRADED":
        st.warning(f"Trạng thái: {health_label} — {health['summary']}")
    else:
        st.error(f"Trạng thái: {health_label} — {health['summary']}")
    for check in health["checks"]:
        st.caption(f"{check['component']} · {check['status']} — {check['detail']}")

st.divider()
st.caption(COMMON["footer_text"])
