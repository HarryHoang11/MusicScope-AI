"""Sidebar navigation and governance notice."""

from __future__ import annotations

import streamlit as st

from src.services.analytics_service import get_status_snapshot


def render_sidebar() -> None:
    """Render persistent sidebar summarizing dataset provenance and compliance rules."""
    st_info = get_status_snapshot()
    with st.sidebar:
        st.markdown("### MusicScope AI")
        st.caption("Independent Music Audio Data Science & Multi-label ML")
        st.divider()
        st.markdown("**Data Governance**")
        st.markdown(
            f"- Source: MTG-Jamendo (`cafd8e20c2`)\n"
            f"- Metadata tracks: `{st_info.metadata_tracks_count:,}`\n"
            f"- Eligible licenses: `{st_info.license_eligible_count:,}`\n"
            f"- Pilot candidates: `{st_info.pilot_candidates_count:,}`\n"
            f"- Local audio: `{st_info.local_audio_files_count}` (`{st_info.audio_status}`)"
        )
        st.divider()
        st.info(
            "Non-commercial research only (CC BY-NC-SA 4.0 metadata + per-track CC audio). "
            "Zero Spotify Content or Spotify Audio Features.",
            icon="🛡️",
        )
