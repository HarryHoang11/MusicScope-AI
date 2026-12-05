"""Metric KPI card components."""

from __future__ import annotations

import html

import streamlit as st


def render_kpi_card(col: st.delta_generator.DeltaGenerator, label: str, value: str, subtitle: str = "") -> None:
    """Render high-contrast scientific KPI card inside a Streamlit column."""
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_subtitle = html.escape(str(subtitle)) if subtitle else ""
    sub_html = f'<div class="ms-card-sub">{safe_subtitle}</div>' if safe_subtitle else ""
    col.markdown(
        f'<div class="ms-card">'
        f'<div class="ms-card-label">{safe_label}</div>'
        f'<div class="ms-card-value">{safe_value}</div>'
        f"{sub_html}"
        f"</div>",
        unsafe_allow_html=True,
    )
