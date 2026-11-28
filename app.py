"""MusicScope AI — Streamlit Scientific Analytics Platform Entrypoint."""

from __future__ import annotations

import streamlit as st

from dashboard.components.metrics import render_kpi_card
from dashboard.components.sidebar import render_sidebar
from dashboard.components.status import render_page_header
from dashboard.theme import inject_theme
from src.services.analytics_service import get_verified_overview_metrics

st.set_page_config(
    page_title="MusicScope AI — Scientific Music Analytics",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()
render_sidebar()
render_page_header(
    "MusicScope AI — Modern Music Analytics & ML Platform",
    "Reproducible MTG-Jamendo metadata audit, independent Librosa signal analysis, K-Means, PCA, and Multi-label Genre Classification.",
)

overview = get_verified_overview_metrics()
st_info = overview["status"]

c1, c2, c3, c4 = st.columns(4)
render_kpi_card(c1, "Metadata Tracks (Verified)", f"{overview['total_metadata_tracks']:,}", "raw_30s_cleantags_50artists.tsv")
render_kpi_card(c2, "Unique Artists (Verified)", f"{overview['total_artists']:,}", "Artist-disjoint split-0 checked")
render_kpi_card(c3, "License Eligible Tracks", f"{overview['eligible_license_count']:,}", "Excludes 18,973 ND/Review tracks")
render_kpi_card(c4, "Local Decoded Audio", f"{overview['successfully_decoded_audio']}", f"Pilot Candidates: {overview['pilot_candidates_count']} | {st_info.audio_status}")

st.markdown("### Navigation & Module Readiness")
col_a, col_b = st.columns(2)
with col_a:
    st.markdown(
        """
        **Verified Metadata & Signal Tools (Available Now)**
        - **01 Overview**: Verified pipeline funnel, data quality & split-0 integrity.
        - **02 Dataset Explorer**: Interactive 55,609-track MTG-Jamendo explorer, tag/license/split filters & licensed CSV export.
        - **03 Audio Features**: 65-feature Librosa schema specification + optional clearly-labeled synthetic preview.
        - **10 Audio Analyzer**: Upload local WAV/MP3/FLAC/OGG audio for ephemeral Librosa signal & spectrogram analysis.
        """
    )
with col_b:
    st.markdown(
        """
        **Audio-Dependent Research Modules (Awaiting Real Archive)**
        - **04 Statistical Analysis & 05 Correlation**: Descriptive stats, normality, Pearson/Spearman + Benjamini–Hochberg FDR.
        - **06 K-Means & 07 PCA**: Standardized unsupervised clustering, Elbow/Silhouette, PCA 2D/3D, before/after comparison.
        - **08 Classification & 09 Evaluation**: Multi-label artist-disjoint models & full evaluation metrics.
        """
    )

st.warning(
    "Real MTG-Jamendo audio archive `data/interim/raw_30s_audio-10.tar` is currently `MISSING` "
    "(official channels returned HTTP 403 / 404). No fake MTG-Jamendo audio features or ML scores are generated. "
    "You can explore real verified metadata on pages 01–02, inspect algorithm workflows using clearly-labeled "
    "`SYNTHETIC DATA — FOR UI/TESTING ONLY` mode on pages 03–09, or upload your own audio on page 10.",
    icon="⚠️",
)
