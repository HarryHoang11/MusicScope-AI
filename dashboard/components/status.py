"""Banner trạng thái dữ liệu toàn cục và cảnh báo dữ liệu tổng hợp."""

from __future__ import annotations

import html

import streamlit as st

from src.i18n.vi import COMMON, STATUS_TEXT, translate_runtime_status
from src.services.analytics_service import get_status_snapshot


def render_global_status_banner() -> None:
    """Hiển thị nguồn gốc dữ liệu và trạng thái pipeline trên mọi trang."""
    st_info = get_status_snapshot()
    meta_cls = "ms-pill-ok" if st_info.metadata_available else "ms-pill-block"
    meta_prefix = "SUCCESS" if st_info.metadata_available else "BLOCKED"
    meta_txt = f"{meta_prefix} · {STATUS_TEXT['METADATA_VERIFIED'] if st_info.metadata_available else STATUS_TEXT['METADATA_MISSING']}"

    aud_cls = "ms-pill-ok" if st_info.audio_status == "VERIFIED" else "ms-pill-block"
    if st_info.audio_status == "VERIFIED":
        aud_txt = f"SUCCESS · {translate_runtime_status(st_info.audio_status)}"
    else:
        aud_txt = f"BLOCKED · {STATUS_TEXT['AUDIO_BLOCKED_BANNER']} ({translate_runtime_status(st_info.audio_status)})"

    ml_cls = "ms-pill-ok" if st_info.ml_experiments_status == "VERIFIED" else "ms-pill-warn"
    ml_prefix = "SUCCESS" if st_info.ml_experiments_status == "VERIFIED" else "WARNING"
    ml_txt = f"{ml_prefix} · {translate_runtime_status(st_info.ml_experiments_status)}"

    items = (
        (COMMON["banner_dataset"], meta_cls, meta_txt),
        (COMMON["banner_audio"], aud_cls, aud_txt),
        (COMMON["banner_ml"], ml_cls, ml_txt),
        (COMMON["banner_spotify"], "ms-pill-info", f"BLOCKED · {STATUS_TEXT['SPOTIFY_PROHIBITED']}"),
    )
    spans = "".join(
        f'<span><strong>{html.escape(label)}:</strong> '
        f'<span class="ms-pill {css_class}">{html.escape(value)}</span></span>'
        for label, css_class, value in items
    )
    st.markdown(
        f'<div class="ms-banner" role="status" aria-label="Trạng thái dữ liệu và mô hình">{spans}</div>',
        unsafe_allow_html=True,
    )


def render_synthetic_warning_banner() -> None:
    """Hiển thị cảnh báo nổi bật khi người dùng xem dữ liệu tổng hợp."""
    warning = html.escape(STATUS_TEXT["SYNTHETIC_BANNER"])
    st.markdown(
        f'<div class="ms-synth-banner" role="alert">⚠️ WARNING · {warning}</div>',
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Hiển thị tiêu đề trang đã escape và banner trạng thái toàn cục."""
    safe_title = html.escape(str(title))
    safe_subtitle = html.escape(str(subtitle))
    st.markdown(
        '<div class="ms-hero">'
        '<div class="ms-hero-eyebrow">MUSICSCOPE AI · RESEARCH WORKSPACE</div>'
        f'<h1>{safe_title}</h1><p>{safe_subtitle}</p></div>',
        unsafe_allow_html=True,
    )
    render_global_status_banner()
