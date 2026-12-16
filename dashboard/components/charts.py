"""Dashboard chart wrapper helpers."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st


def render_plotly_chart(fig: go.Figure, key: str | None = None) -> None:
    """Render Plotly figure cleanly with full container width."""
    st.plotly_chart(fig, width="stretch", key=key)
