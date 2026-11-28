"""Page 01: Verified Project & Dataset Overview."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from src.services.analytics_service import (
    get_license_summary_dict,
    get_split_audit_dict,
    get_verified_overview_metrics,
)
from src.visualization.plotly_charts import bar_distribution

init_page(
    "Overview",
    "01 · MusicScope AI — Dataset & Pipeline Overview",
    "Verified MTG-Jamendo metadata audit, licensing eligibility, split-0 leakage status, and research readiness.",
)

ov = get_verified_overview_metrics()
st_info = ov["status"]
split_audit = get_split_audit_dict()
lic_summary = get_license_summary_dict()

r1c1, r1c2, r1c3, r1c4 = st.columns(4)
render_kpi_card(r1c1, "Total Metadata Tracks", f"{ov['total_metadata_tracks']:,}", "Official raw_30s_cleantags_50artists.tsv")
render_kpi_card(r1c2, "Unique Artists", f"{ov['total_artists']:,}", "Artist-disjoint checked")
render_kpi_card(r1c3, "Genre Tags", f"{ov['genre_tag_count']}", f"Inst: {ov['instrument_tag_count']} | Mood: {ov['mood_tag_count']}")
render_kpi_card(r1c4, "Eligible Licenses", f"{ov['eligible_license_count']:,}", f"Out of {ov['license_entries_total']:,} entries")

r2c1, r2c2, r2c3, r2c4 = st.columns(4)
render_kpi_card(r2c1, "Pilot Candidates", f"{ov['pilot_candidates_count']}", "Bucket 10 (train 211 / val 61 / test 77)")
render_kpi_card(r2c2, "Locally Available Audio", f"{ov['locally_available_audio']}", "Archive raw_30s_audio-10.tar MISSING")
render_kpi_card(r2c3, "Successfully Decoded Audio", f"{ov['successfully_decoded_audio']}", f"Phase 2.1 Gate: {st_info.phase_2_1_gate}")
render_kpi_card(r2c4, "ML Experiments Status", st_info.ml_experiments_status, f"Access: {st_info.phase_2_2_decision}")

funnel_df = pd.DataFrame(
    [
        {"Stage": "1. Official Metadata Tracks", "Tracks": ov["total_metadata_tracks"]},
        {"Stage": "2. Genre-Tagged Tracks", "Tracks": ov["genre_tagged_tracks"]},
        {"Stage": "3. Multi-label Genre Tracks (>=2)", "Tracks": ov["multi_label_genre_tracks"]},
        {"Stage": "4. License-Eligible (Non-ND)", "Tracks": ov["eligible_license_count"]},
        {"Stage": "5. Proposed Pilot Candidates (Bucket 10)", "Tracks": ov["pilot_candidates_count"]},
        {"Stage": "6. Locally Decoded Real Audio", "Tracks": ov["successfully_decoded_audio"]},
    ]
)
col_l, col_r = st.columns(2)
with col_l:
    render_plotly_chart(
        bar_distribution(
            funnel_df,
            "Stage",
            "Tracks",
            "Verified Data Availability Funnel",
            "Pipeline Stage",
            "Track Count",
            caption="Source: MTG-Jamendo commit cafd8e20c2 + local manifests (verified)",
            horizontal=True,
        ),
        key="ov_funnel",
    )
with col_r:
    lic_df = pd.DataFrame([{"License": k, "Tracks": v} for k, v in lic_summary.items()])
    render_plotly_chart(
        bar_distribution(
            lic_df,
            "License",
            "Tracks",
            "Per-Track License Distribution (audio_licenses.txt)",
            "Creative Commons Category",
            "Track Count",
            caption="ND & Other tracks marked REQUIRES_REVIEW and excluded from Pilot",
            horizontal=True,
        ),
        key="ov_lic",
    )

st.markdown("### Split-0 Integrity & Pipeline Readiness")
if split_audit:
    genre_sub = split_audit.get("genre_subset", {})
    st.json(
        {
            "split_id": genre_sub.get("split_id"),
            "artist_overlap_counts": genre_sub.get("artist_overlap_counts"),
            "track_overlap_counts": genre_sub.get("track_overlap_counts"),
            "cross_split_audio_sha256_groups": genre_sub.get("audio_checksum_audit", {}).get("cross_split_duplicate_hash_count"),
            "phase_2_1_gate": st_info.phase_2_1_gate,
            "phase_2_2_decision": st_info.phase_2_2_decision,
        }
    )

pipeline_df = pd.DataFrame(
    [
        {"Stage": "Metadata Acquisition & Schema Audit", "Status": "VERIFIED", "Details": "31 official files checksummed"},
        {"Stage": "Artist-Disjoint Split Audit (split-0)", "Status": "VERIFIED", "Details": "0 artist/track overlaps; 25 cross-split SHA256 groups excluded"},
        {"Stage": "Per-Track License Audit (55,701)", "Status": "VERIFIED", "Details": "36,728 ELIGIBLE; 18,973 REQUIRES_REVIEW"},
        {"Stage": "Pilot Audio Acquisition & Decoding", "Status": st_info.audio_status, "Details": "raw_30s_audio-10.tar MISSING (HTTP 403/404 upstream)"},
        {"Stage": "Librosa Feature Extraction & EDA", "Status": st_info.ml_experiments_status, "Details": "Code ready; awaiting real Pilot audio"},
        {"Stage": "Multi-label Classification & Eval", "Status": "NOT TRAINED", "Details": "Refuses training without verified real audio"},
    ]
)
st.dataframe(pipeline_df, use_container_width=True, hide_index=True)
