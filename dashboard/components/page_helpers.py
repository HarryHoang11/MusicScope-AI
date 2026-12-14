"""Hàm dùng chung cho thiết lập trang và cổng kiểm soát dữ liệu thật / xem trước tổng hợp."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.sidebar import render_sidebar
from dashboard.components.status import render_page_header, render_status_panel, render_synthetic_warning_banner
from dashboard.theme import inject_theme
from src.i18n.vi import COMMON, translate_runtime_status
from src.services.analytics_service import get_feature_dataset_for_page


def init_page(page_title: str, hero_title: str, subtitle: str) -> None:
    """Thiết lập cấu hình trang, theme Dark-Navy, sidebar tiếng Việt và banner trạng thái."""
    st.set_page_config(page_title=f"{page_title} | MusicScope AI", page_icon="🎵", layout="wide")
    inject_theme()
    render_sidebar()
    render_page_header(hero_title, subtitle)


def require_feature_dataset_or_preview(page_key: str, block_reason: str) -> tuple[pd.DataFrame | None, bool, str]:
    """Tải bảng đặc trưng đã xác minh hoặc cung cấp chế độ xem trước dữ liệu tổng hợp có nhãn rõ."""
    df_real, _, status_msg = get_feature_dataset_for_page(use_synthetic_preview=False)
    if df_real is not None:
        return df_real, False, translate_runtime_status(status_msg)

    status_vi = translate_runtime_status(status_msg)
    render_status_panel(
        "AUDIO_MISSING",
        COMMON["blocked_prefix"],
        f"{block_reason} {COMMON['no_fabricated_note']}",
        lang="vi",
    )
    use_synth = st.toggle(
        COMMON["synth_toggle"],
        value=False,
        key=f"synth_toggle_{page_key}",
    )
    if not use_synth:
        st.info(COMMON["synth_prompt_info"])
        return None, False, status_vi

    df_synth, is_synth, origin = get_feature_dataset_for_page(use_synthetic_preview=True)
    render_synthetic_warning_banner()
    return df_synth, is_synth, translate_runtime_status(origin)
