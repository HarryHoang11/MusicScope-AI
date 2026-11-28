"""Modern Scientific Analytics Dashboard CSS theme and typography."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
    .stApp {
        background-color: #0B1120;
        color: #E2E8F0;
    }
    section[data-testid="stSidebar"] {
        background-color: #0F172A;
        border-right: 1px solid rgba(148, 163, 184, 0.16);
    }
    .ms-hero {
        background: #111827;
        border: 1px solid rgba(34, 211, 238, 0.25);
        border-left: 4px solid #22D3EE;
        border-radius: 10px;
        padding: 1.2rem 1.4rem;
        margin-bottom: 1rem;
    }
    .ms-hero h1 {
        margin: 0 0 0.35rem 0;
        font-size: 1.75rem;
        color: #F8FAFC;
        letter-spacing: -0.02em;
    }
    .ms-hero p {
        margin: 0;
        color: #94A3B8;
        font-size: 0.95rem;
    }
    .ms-card {
        background: #111827;
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 10px;
        padding: 0.95rem 1.1rem;
        margin-bottom: 0.75rem;
    }
    .ms-card-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 0.25rem;
    }
    .ms-card-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #F8FAFC;
        line-height: 1.15;
    }
    .ms-card-sub {
        font-size: 0.8rem;
        color: #22D3EE;
        margin-top: 0.25rem;
    }
    .ms-banner {
        display: flex;
        flex-wrap: wrap;
        gap: 0.65rem;
        align-items: center;
        background: #111827;
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 8px;
        padding: 0.65rem 1rem;
        margin-bottom: 1rem;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.82rem;
    }
    .ms-pill {
        padding: 0.2rem 0.55rem;
        border-radius: 999px;
        font-weight: 600;
        letter-spacing: 0.03em;
    }
    .ms-pill-ok { background: rgba(20, 184, 166, 0.16); color: #2DD4BF; border: 1px solid rgba(20, 184, 166, 0.45); }
    .ms-pill-block { background: rgba(244, 63, 94, 0.16); color: #FB7185; border: 1px solid rgba(244, 63, 94, 0.45); }
    .ms-pill-warn { background: rgba(245, 158, 11, 0.16); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.45); }
    .ms-pill-info { background: rgba(34, 211, 238, 0.14); color: #22D3EE; border: 1px solid rgba(34, 211, 238, 0.4); }
    .ms-synth-banner {
        background: rgba(245, 158, 11, 0.14);
        border: 1px solid rgba(245, 158, 11, 0.55);
        border-left: 4px solid #F59E0B;
        color: #FDE68A;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 1rem;
        font-weight: 600;
    }
</style>
"""


def inject_theme() -> None:
    """Apply consistent page configuration and scientific dark-navy styling."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
