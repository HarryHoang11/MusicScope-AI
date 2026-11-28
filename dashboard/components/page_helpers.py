"""Shared page setup and data-gate helper to avoid boilerplate duplication across pages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.sidebar import render_sidebar
from dashboard.components.status import render_page_header, render_synthetic_warning_banner
from dashboard.theme import inject_theme
from src.services.analytics_service import get_feature_dataset_for_page


def init_page(page_title: str, hero_title: str, subtitle: str) -> None:
    """Apply consistent page config, theme, sidebar, hero header, and status banner."""
    st.set_page_config(page_title=f"{page_title} | MusicScope AI", page_icon="🎵", layout="wide")
    inject_theme()
    render_sidebar()
    render_page_header(hero_title, subtitle)


def require_feature_dataset_or_preview(page_key: str, block_reason: str) -> tuple[pd.DataFrame | None, bool, str]:
    """Load verified audio features or offer explicit labeled synthetic UI/algorithm preview."""
    df_real, _, status_msg = get_feature_dataset_for_page(use_synthetic_preview=False)
    if df_real is not None:
        return df_real, False, status_msg

    st.error(
        f"**Real Audio Research Blocked (`{status_msg}`):** {block_reason} "
        "No fabricated MTG-Jamendo audio features are stored.",
        icon="🚫",
    )
    use_synth = st.toggle(
        "Enable Synthetic Preview Mode (UI & Algorithm Verification Only)",
        value=False,
        key=f"synth_toggle_{page_key}",
    )
    if not use_synth:
        st.info("Toggle **Synthetic Preview Mode** above to test charts and algorithms on synthetic fixtures.")
        return None, False, status_msg

    df_synth, is_synth, origin = get_feature_dataset_for_page(use_synthetic_preview=True)
    render_synthetic_warning_banner()
    return df_synth, is_synth, origin
