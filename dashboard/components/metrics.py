"""Metric KPI card components."""

from __future__ import annotations

import streamlit as st


def render_kpi_card(col: st.delta_generator.DeltaGenerator, label: str, value: str, subtitle: str = "") -> None:
    """Render high-contrast scientific KPI card inside a Streamlit column."""
    sub_html = f'<div class="ms-card-sub">{subtitle}</div>' if subtitle else ""
    col.markdown(
        f'<div class="ms-card">'
        f'<div class="ms-card-label">{label}</div>'
        f'<div class="ms-card-value">{value}</div>'
        f"{sub_html}"
        f"</div>",
        unsafe_allow_html=True,
    )
