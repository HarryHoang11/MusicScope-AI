"""Global dataset, audio, and synthetic-mode status banners."""

from __future__ import annotations

import streamlit as st

from src.services.analytics_service import get_status_snapshot


def render_global_status_banner() -> None:
    """Render persistent data provenance and pipeline availability banner on every page."""
    st_info = get_status_snapshot()
    meta_cls = "ms-pill-ok" if st_info.metadata_available else "ms-pill-block"
    meta_txt = "METADATA AVAILABLE" if st_info.metadata_available else "METADATA MISSING"

    aud_cls = "ms-pill-ok" if st_info.audio_status == "VERIFIED" else "ms-pill-block"
    ml_cls = "ms-pill-ok" if st_info.ml_experiments_status == "VERIFIED" else "ms-pill-warn"

    html_banner = f"""
    <div class="ms-banner">
        <span><strong>DATASET STATUS:</strong> <span class="ms-pill {meta_cls}">{meta_txt}</span></span>
        <span><strong>AUDIO STATUS:</strong> <span class="ms-pill {aud_cls}">{st_info.audio_status}</span></span>
        <span><strong>ML EXPERIMENTS:</strong> <span class="ms-pill {ml_cls}">{st_info.ml_experiments_status}</span></span>
        <span><strong>SPOTIFY DATA:</strong> <span class="ms-pill ms-pill-info">PROHIBITED (0 USED)</span></span>
    </div>
    """
    st.markdown(html_banner, unsafe_allow_html=True)


def render_synthetic_warning_banner() -> None:
    """Render un-hideable warning whenever synthetic test/UI fixture data is displayed."""
    st.markdown(
        '<div class="ms-synth-banner">'
        "SYNTHETIC DATA — FOR UI/TESTING ONLY. "
        "These values are generated exclusively for algorithm & interface verification and are NOT real MTG-Jamendo results."
        "</div>",
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Render standardized hero header + global status banner."""
    st.markdown(
        f'<div class="ms-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )
    render_global_status_banner()
