"""Banner trạng thái dữ liệu toàn cục và cảnh báo chế độ dữ liệu tổng hợp bằng tiếng Việt."""

from __future__ import annotations

import streamlit as st

from src.i18n.vi import COMMON, STATUS_TEXT, translate_runtime_status
from src.services.analytics_service import get_status_snapshot


def render_global_status_banner() -> None:
    """Hiển thị banner nguồn gốc dữ liệu và trạng thái pipeline trên mọi trang."""
    st_info = get_status_snapshot()
    meta_cls = "ms-pill-ok" if st_info.metadata_available else "ms-pill-block"
    meta_txt = STATUS_TEXT["METADATA_VERIFIED"] if st_info.metadata_available else STATUS_TEXT["METADATA_MISSING"]

    aud_cls = "ms-pill-ok" if st_info.audio_status == "VERIFIED" else "ms-pill-block"
    aud_txt = translate_runtime_status(st_info.audio_status)
    ml_cls = "ms-pill-ok" if st_info.ml_experiments_status == "VERIFIED" else "ms-pill-warn"
    ml_txt = translate_runtime_status(st_info.ml_experiments_status)

    html_banner = f"""
    <div class="ms-banner">
        <span><strong>{COMMON['banner_dataset']}:</strong> <span class="ms-pill {meta_cls}">{meta_txt}</span></span>
        <span><strong>{COMMON['banner_audio']}:</strong> <span class="ms-pill {aud_cls}">{aud_txt}</span></span>
        <span><strong>{COMMON['banner_ml']}:</strong> <span class="ms-pill {ml_cls}">{ml_txt}</span></span>
        <span><strong>{COMMON['banner_spotify']}:</strong> <span class="ms-pill ms-pill-info">{STATUS_TEXT['SPOTIFY_PROHIBITED']}</span></span>
    </div>
    """
    st.markdown(html_banner, unsafe_allow_html=True)


def render_synthetic_warning_banner() -> None:
    """Hiển thị cảnh báo nổi bật mỗi khi người dùng xem dữ liệu tổng hợp (không thể ẩn)."""
    st.markdown(
        f'<div class="ms-synth-banner">{STATUS_TEXT["SYNTHETIC_BANNER"]}</div>',
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Hiển thị khối tiêu đề chuẩn Dark-Navy kèm banner trạng thái toàn cục."""
    st.markdown(
        f'<div class="ms-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )
    render_global_status_banner()
