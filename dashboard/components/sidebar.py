"""Thanh điều hướng phân nhóm và thông tin quản trị dữ liệu MusicScope AI."""

from __future__ import annotations

import html

import streamlit as st
from streamlit.errors import StreamlitAPIException

from src.i18n.vi import COMMON, NAV_PAGES, translate_runtime_status
from src.services.analytics_service import get_status_snapshot


NAV_GROUPS: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("Tổng quan & dữ liệu", (0, 1, 2)),
    ("Âm thanh & tín hiệu", (3, 10)),
    ("Thống kê & học máy", (4, 5, 6, 7, 8, 9)),
    ("Xu hướng & nghiên cứu", (11, 12, 13, 14)),
)


def _render_navigation() -> None:
    """Render navigation in task-oriented groups without changing page routes."""
    try:
        for group_title, indices in NAV_GROUPS:
            st.markdown(
                f'<div class="ms-nav-group">{html.escape(group_title)}</div>',
                unsafe_allow_html=True,
            )
            for index in indices:
                script_path, icon, label = NAV_PAGES[index]
                st.page_link(script_path, label=label, icon=icon, use_container_width=True)
    except (StreamlitAPIException, IndexError):
        # Keep the sidebar usable in isolated AppTest runs and partial page contexts.
        for _, indices in NAV_GROUPS:
            for index in indices:
                if index < len(NAV_PAGES):
                    _, icon, label = NAV_PAGES[index]
                    st.markdown(f"- {icon} {label}")


def render_sidebar() -> None:
    """Hiển thị điều hướng theo nhóm và trạng thái nguồn dữ liệu."""
    st_info = get_status_snapshot()
    aud_vi = translate_runtime_status(st_info.audio_status)

    with st.sidebar:
        brand = html.escape(COMMON["brand_title"])
        subtitle = html.escape(COMMON["brand_subtitle"])
        st.markdown(
            f'<div class="ms-sidebar-brand">'
            f'<div class="ms-sidebar-mark" aria-hidden="true">♪</div>'
            f'<div><div class="ms-sidebar-brand-name">{brand}</div>'
            f'<div class="ms-sidebar-brand-sub">{subtitle}</div></div></div>',
            unsafe_allow_html=True,
        )
        st.divider()
        _render_navigation()
        st.divider()

        with st.expander("Quản trị & nguồn gốc dữ liệu", expanded=False):
            st.caption("Nguồn: MTG-Jamendo · mã kiểm toán cafd8e20c2")
            st.metric("Bản nhạc siêu dữ liệu", f"{st_info.metadata_tracks_count:,}")
            st.metric("Giấy phép hợp lệ", f"{st_info.license_eligible_count:,}")
            st.metric("Ứng viên Pilot", f"{st_info.pilot_candidates_count:,}")
            st.metric("Tệp audio cục bộ", str(st_info.local_audio_files_count))
            st.caption(f"Trạng thái audio: {aud_vi}")
            st.info(COMMON["sidebar_compliance"], icon="🛡️")

        st.caption(COMMON["footer_text"])
