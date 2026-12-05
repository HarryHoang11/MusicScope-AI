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
        overflow-wrap: anywhere;
    }
    @media (max-width: 768px) {
        .ms-hero { padding: 0.85rem 0.95rem; }
        .ms-hero h1 { font-size: 1.28rem; }
        .ms-hero p { font-size: 0.86rem; }
        .ms-card-value { font-size: 1.26rem; }
        .ms-banner { font-size: 0.76rem; padding: 0.55rem 0.75rem; }
        .ms-toc-link { font-size: 0.8rem; padding: 0.26rem 0.58rem; }
        .ms-stage-card { min-height: auto; }
    }

    /* MusicScope AI UI/UX refresh: shared layout and responsive controls */
    :root {
        --ms-bg: #080f1d; --ms-surface: #101b2d; --ms-border: rgba(148,163,184,.18);
        --ms-text: #e6edf7; --ms-muted: #9aabc2; --ms-accent: #22d3ee;
        --ms-radius: 14px; --ms-shadow: 0 12px 32px rgba(0,0,0,.16);
    }
    .stApp {
        background: radial-gradient(ellipse at 8% 0%, rgba(14,116,144,.10), transparent 34%),
                    linear-gradient(180deg,#0a1424 0%,var(--ms-bg) 52%);
        color: var(--ms-text);
    }
    [data-testid="stAppViewContainer"] .main .block-container {
        max-width: 1480px; padding: 2rem clamp(1rem,3vw,2.75rem) 4rem;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg,#101c30 0%,#0b1423 100%);
        border-right: 1px solid var(--ms-border);
    }
    section[data-testid="stSidebar"] > div { padding-top: 1.15rem; }
    .ms-hero {
        position: relative; background: linear-gradient(115deg,rgba(17,35,57,.98),rgba(13,27,45,.96));
        border: 1px solid rgba(34,211,238,.30); border-left: 4px solid var(--ms-accent);
        border-radius: 16px; padding: clamp(1.15rem,2.4vw,1.8rem);
        margin: .15rem 0 1.1rem; box-shadow: var(--ms-shadow); overflow: hidden;
    }
    .ms-hero::after {
        content: ""; position: absolute; width: 210px; height: 210px; right: -95px; top: -115px;
        border-radius: 50%; background: rgba(34,211,238,.08); pointer-events: none;
    }
    .ms-hero-eyebrow {
        color: #67e8f9; font-size: .70rem; font-weight: 800; letter-spacing: .15em;
        text-transform: uppercase; margin-bottom: .55rem;
    }
    .ms-hero h1 {
        font-size: clamp(1.35rem,2.2vw,2rem); line-height: 1.22;
        letter-spacing: -.035em; margin: 0 0 .55rem; color: #f8fafc;
    }
    .ms-hero p { max-width: 1000px; color: #b6c5d8; font-size: .94rem; line-height: 1.65; margin: 0; }
    .ms-banner {
        border-radius: 12px; border-color: var(--ms-border); background: rgba(16,27,45,.82);
        padding: .8rem 1rem; gap: .7rem 1rem; box-shadow: 0 5px 18px rgba(0,0,0,.10);
    }
    .ms-card, .ms-stage-card {
        border-radius: var(--ms-radius); border-color: var(--ms-border);
        background: linear-gradient(155deg,rgba(20,34,56,.96),rgba(14,25,42,.98));
        box-shadow: 0 7px 22px rgba(0,0,0,.12);
        transition: border-color 160ms ease, transform 160ms ease, box-shadow 160ms ease;
    }
    .ms-card:hover, .ms-stage-card:hover {
        border-color: rgba(34,211,238,.42); transform: translateY(-2px);
        box-shadow: 0 12px 28px rgba(0,0,0,.20);
    }
    .ms-card-label { color: #9fb0c7; font-size: .72rem; font-weight: 750; letter-spacing: .075em; }
    .ms-card-value { font-size: clamp(1.35rem,2vw,1.85rem); letter-spacing: -.035em; font-variant-numeric: tabular-nums; }
    .ms-card-sub { color: #9bddea; line-height: 1.45; }
    .stApp h1, .stApp h2, .stApp h3 { letter-spacing: -.025em; color: #f1f5f9; }
    .stApp h2 { margin-top: 1.7rem; margin-bottom: .8rem; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--ms-border) !important; border-radius: var(--ms-radius) !important;
        background: rgba(16,27,45,.62);
    }
    [data-testid="stMetric"] {
        background: rgba(16,27,45,.72); border: 1px solid var(--ms-border);
        border-radius: 12px; padding: .85rem 1rem;
    }
    [data-testid="stMetricLabel"] { color: var(--ms-muted); }
    [data-testid="stMetricValue"] { color: #f8fafc; font-variant-numeric: tabular-nums; }
    [data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stPlotlyChart"] {
        border-radius: 12px; overflow: hidden;
    }
    .stApp button[kind="primary"] {
        border: 1px solid rgba(34,211,238,.48); background: linear-gradient(105deg,#0891b2,#0e7490);
        color: #f0fdff; font-weight: 700; border-radius: 9px;
    }
    .stApp button[kind="secondary"] { border-radius: 9px; border-color: var(--ms-border); }
    .stApp [data-baseweb="tab-list"] { gap: .35rem; border-bottom: 1px solid var(--ms-border); }
    .stApp [data-baseweb="tab"] { border-radius: 8px 8px 0 0; padding-left: .9rem; padding-right: .9rem; }
    .stApp [data-testid="stExpander"] {
        border-color: var(--ms-border); border-radius: 11px; background: rgba(16,27,45,.45);
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
        border-radius: 8px; min-height: 2.55rem; padding: .35rem .55rem;
        transition: background 140ms ease, border-color 140ms ease;
    }
    section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background: rgba(34,211,238,.09); }
    .ms-sidebar-brand { display: flex; align-items: center; gap: .7rem; padding: .25rem 0 .9rem; }
    .ms-sidebar-mark {
        display: grid; place-items: center; width: 42px; height: 42px; flex: 0 0 42px;
        border: 1px solid rgba(34,211,238,.42); border-radius: 12px;
        background: linear-gradient(145deg,rgba(8,145,178,.28),rgba(15,23,42,.8));
        color: #67e8f9; font-size: 1.3rem; font-weight: 800;
    }
    .ms-sidebar-brand-name { color: #f8fafc; font-weight: 800; font-size: 1.05rem; line-height: 1.25; }
    .ms-sidebar-brand-sub { color: #91a4bd; font-size: .72rem; line-height: 1.4; margin-top: .18rem; }
    .ms-nav-group {
        color: #7dd3fc; font-size: .69rem; font-weight: 800; letter-spacing: .10em;
        text-transform: uppercase; margin: .85rem 0 .3rem;
    }
    .ms-section-kicker {
        color: #67e8f9; font-size: .7rem; font-weight: 800; letter-spacing: .12em;
        text-transform: uppercase; margin-bottom: .25rem;
    }
    @media (max-width: 768px) {
        [data-testid="stAppViewContainer"] .main .block-container { padding: 1rem .8rem 2.5rem; }
        .ms-hero { padding: 1rem; border-radius: 12px; }
        .ms-hero h1 { font-size: 1.3rem; } .ms-hero p { font-size: .84rem; }
        .ms-card { padding: .8rem .85rem; } .ms-banner { padding: .65rem .75rem; font-size: .74rem; }
        [data-testid="stMetric"] { padding: .7rem; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after { scroll-behavior: auto !important; transition-duration: .01ms !important;
            animation-duration: .01ms !important; animation-iteration-count: 1 !important; }
    }

</style>
"""


def inject_theme() -> None:
    """Apply consistent page configuration and scientific dark-navy styling."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
