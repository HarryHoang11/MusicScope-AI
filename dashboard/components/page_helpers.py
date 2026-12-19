"""Hàm dùng chung cho thiết lập trang và cổng kiểm soát dữ liệu thật / xem trước tổng hợp."""

from __future__ import annotations

import html
import pandas as pd
import streamlit as st

from dashboard.components.sidebar import render_sidebar
from dashboard.components.status import render_page_header, render_status_panel, render_synthetic_warning_banner
from dashboard.theme import inject_theme
from src.i18n.vi import COMMON, get_ui_status_meta, translate_runtime_status
from src.services.analytics_service import get_feature_dataset_for_page


def init_page(page_title: str, hero_title: str, subtitle: str) -> None:
    """Thiết lập cấu hình trang, theme Dark-Navy, sidebar tiếng Việt và banner trạng thái."""
    st.set_page_config(page_title=f"{page_title} | MusicScope AI", page_icon="🎵", layout="wide")
    inject_theme()
    render_sidebar()
    render_page_header(hero_title, subtitle)


def render_compact_status(status_code: str, block_reason: str, fabricated_note: str, lang: str = "vi") -> None:
    """Render a compact neutral status component instead of large red BLOCKED banners.
    
    Uses Dark-Navy styling with info pill instead of error red styling.
    """
    meta = get_ui_status_meta(status_code, lang=lang)
    st.markdown(
        f'<div style="background:rgba(56, 189, 248, 0.08); border:1px solid #38BDF8; '
        f'border-left:4px solid #38BDF8; border-radius:10px; padding:0.75rem 1rem; margin:0.5rem 0;">'
        f'<div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; '
        f'gap:0.5rem; margin-bottom:0.3rem;">'
        f'<strong style="color:#F8FAFC; font-size:0.96rem;">{block_reason}</strong>'
        f'<span class="ms-pill ms-pill-info" style="background:rgba(56,189,248,0.10);">'
        f'{meta["label"]}</span>'
        f'</div>'
        f'<div style="color:#E2E8F0; font-size:0.88rem; line-height:1.5;">{html.escape(fabricated_note)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

def render_compact_synthetic_warning() -> None:
    """Render a compact synthetic-data warning instead of prominent banner.
    
    Keeps the synthetic-data toggle visible and never allows synthetic results
    to appear as real results.
    """
    st.info(
        "Dữ liệu mô phỏng — Chỉ dùng cho kiểm thử UI và thuật toán. "
        "Kết quả này không phải là dữ liệu âm thanh MTG-Jamendo thực.",
        icon="ℹ️",
    )

def require_feature_dataset_or_preview(page_key: str, block_reason: str) -> tuple[pd.DataFrame | None, bool, str]:
    """Tải bảng đặc trưng đã xác minh hoặc cung cấp chế độ xem trước dữ liệu tổng hợp có nhãn rõ."""
    df_real, _, status_msg = get_feature_dataset_for_page(use_synthetic_preview=False)
    if df_real is not None:
        return df_real, False, translate_runtime_status(status_msg)

    status_vi = translate_runtime_status(status_msg)
    render_compact_status(
        "AUDIO_MISSING",
        COMMON["blocked_prefix"],
        COMMON["no_fabricated_note"],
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
    render_compact_synthetic_warning()
    return df_synth, is_synth, translate_runtime_status(origin)
