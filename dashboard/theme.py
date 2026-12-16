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
        min-height: 144px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .ms-card-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 0.25rem;
    }
    .ms-card-value {
        font-size: clamp(1.15rem, 1.45vw, 1.5rem);
        font-weight: 700;
        color: #F8FAFC;
        line-height: 1.2;
        overflow-wrap: break-word;
        word-break: normal;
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
        display: inline-block;
        max-width: 100%;
        padding: 0.22rem 0.58rem;
        border-radius: 10px;
        font-weight: 600;
        line-height: 1.38;
        letter-spacing: 0.02em;
        white-space: normal;
        vertical-align: middle;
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
    .ms-toc-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        background: #111827;
        border: 1px solid rgba(34, 211, 238, 0.24);
        border-radius: 10px;
        padding: 0.75rem 0.9rem;
        margin-bottom: 1.1rem;
        align-items: center;
    }
    .ms-toc-label {
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94A3B8;
        margin-right: 0.35rem;
    }
    .ms-toc-link {
        display: inline-flex;
        align-items: center;
        min-height: 36px;
        padding: 0.32rem 0.72rem;
        border-radius: 999px;
        background: rgba(34, 211, 238, 0.10);
        border: 1px solid rgba(34, 211, 238, 0.32);
        color: #67E8F9 !important;
        text-decoration: none !important;
        font-size: 0.84rem;
        font-weight: 600;
    }
    .ms-toc-link:hover, .ms-toc-link:focus-visible {
        background: rgba(34, 211, 238, 0.22);
        border-color: #22D3EE;
        outline: 2px solid #22D3EE;
        outline-offset: 2px;
    }
    .stApp button:focus-visible,
    .stApp a:focus-visible,
    .stApp summary:focus-visible,
    .stApp input:focus-visible,
    .stApp [role="tab"]:focus-visible {
        outline: 2px solid #22D3EE !important;
        outline-offset: 2px !important;
    }
    .ms-stage-card {
        background: #111827;
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.65rem;
        min-height: 120px;
        overflow-wrap: anywhere;
    }
    .ms-stage-done { border-left: 4px solid #14B8A6; }
    .ms-stage-partial { border-left: 4px solid #F59E0B; }
    .ms-stage-blocked { border-left: 4px solid #FB7185; }
    .ms-stage-title {
        font-size: 0.96rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0.25rem 0 0.35rem 0;
    }
    .ms-stage-desc {
        font-size: 0.86rem;
        color: #CBD5E1;
        line-height: 1.45;
    }
    .ms-cite-box {
        margin-top: 0.55rem;
        padding: 0.45rem 0.75rem;
        border-left: 3px solid rgba(34, 211, 238, 0.5);
        background: rgba(15, 23, 42, 0.7);
        border-radius: 0 6px 6px 0;
        font-size: 0.83rem;
        color: #CBD5E1;
        overflow-wrap: anywhere;
    }
    .ms-back-top {
        display: inline-flex;
        align-items: center;
        min-height: 36px;
        margin-top: 0.4rem;
        margin-bottom: 0.8rem;
        padding: 0.28rem 0.72rem;
        border-radius: 6px;
        border: 1px solid rgba(148, 163, 184, 0.28);
        background: #0F172A;
        color: #22D3EE !important;
        text-decoration: none !important;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .katex-display {
        overflow-x: auto;
        overflow-y: hidden;
        max-width: 100%;
        padding: 0.25rem 0;
    }
    .ms-card, .ms-hero, .ms-banner, .ms-synth-banner {
        overflow-wrap: break-word;
        word-break: normal;
    }
    @media (max-width: 1080px) {
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 0.65rem !important;
        }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
        [data-testid="stHorizontalBlock"] > [data-testid="column"] {
            flex: 1 1 250px !important;
            min-width: 240px !important;
            width: auto !important;
        }
        .ms-card { min-height: 118px; }
    }
    @media (max-width: 768px) {
        .ms-hero { padding: 0.85rem 0.95rem; }
        .ms-hero h1 { font-size: 1.28rem; }
        .ms-hero p { font-size: 0.86rem; }
        .ms-card { min-height: auto; }
        .ms-card-value { font-size: 1.2rem; }
        .ms-banner { font-size: 0.76rem; padding: 0.55rem 0.75rem; }
        .ms-toc-link { font-size: 0.8rem; padding: 0.26rem 0.58rem; }
        .ms-stage-card { min-height: auto; }
    }
</style>
"""


def inject_theme() -> None:
    """Apply consistent page configuration and scientific dark-navy styling."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
