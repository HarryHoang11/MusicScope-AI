"""Page 02: Interactive MTG-Jamendo Metadata Explorer."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from src.preprocessing.dataset_builder import load_metadata_catalog
from src.services.analytics_service import (
    export_table_with_provenance,
    filter_metadata_catalog,
    paginate_dataframe,
)
from src.visualization.plotly_charts import bar_distribution

init_page(
    "Dataset Explorer",
    "02 · MTG-Jamendo Metadata Explorer (Verified Real Metadata)",
    "Explore 55,609 tracks, 3,565 artists, tag taxonomies, artist-disjoint splits, and Creative Commons licenses.",
)

df_meta = load_metadata_catalog()

with st.sidebar:
    st.markdown("### Metadata Filters")
    all_genres = sorted(df_meta["genre_tags"].loc[df_meta["genre_tags"] != ""].str.split("|").explode().unique().tolist())
    sel_genre = st.selectbox("Genre", ["ALL", *all_genres])
    sel_split = st.selectbox("Split (split-0)", ["ALL", "train", "validation", "test", "unassigned"])
    sel_cat = st.selectbox("Tag Category", ["ALL", "genre", "instrument", "mood/theme"])
    lic_opts = ["ALL", "ELIGIBLE_ONLY", *sorted(df_meta["license_category"].unique().tolist())]
    sel_lic = st.selectbox("License", lic_opts)
    artist_q = st.text_input("Artist / Track Search", "")

filtered = filter_metadata_catalog(df_meta, sel_genre, artist_q, sel_lic, sel_split, sel_cat)

c1, c2, c3, c4 = st.columns(4)
render_kpi_card(c1, "Filtered Tracks", f"{len(filtered):,}", f"of {len(df_meta):,} total")
render_kpi_card(c2, "Unique Artists", f"{filtered['artist_id'].nunique():,}", "In filtered view")
render_kpi_card(c3, "Eligible Tracks", f"{int((filtered['eligibility_decision'] == 'ELIGIBLE').sum()):,}", "Non-ND CC licenses")
render_kpi_card(c4, "Multi-Label Genre Tracks", f"{int((filtered['n_genre_tags'] >= 2).sum()):,}", "Tracks with >=2 genres")

tabs = st.tabs(["Distributions", "Data Table & Pagination", "Licensed Export"])

with tabs[0]:
    t1, t2 = st.columns(2)
    with t1:
        g_top = (
            filtered["genre_tags"].loc[filtered["genre_tags"] != ""].str.split("|").explode()
            .value_counts().head(15).rename_axis("Genre").reset_index(name="Tracks")
        )
        if not g_top.empty:
            render_plotly_chart(
                bar_distribution(g_top, "Genre", "Tracks", "Top 15 Genre Tags (Filtered)", "Genre", "Tracks", horizontal=True),
                key="de_genre",
            )
        i_top = (
            filtered["instrument_tags"].loc[filtered["instrument_tags"] != ""].str.split("|").explode()
            .value_counts().head(12).rename_axis("Instrument").reset_index(name="Tracks")
        )
        if not i_top.empty:
            render_plotly_chart(
                bar_distribution(i_top, "Instrument", "Tracks", "Top 12 Instrument Tags", "Instrument", "Tracks", horizontal=True),
                key="de_inst",
            )
    with t2:
        m_top = (
            filtered["mood_theme_tags"].loc[filtered["mood_theme_tags"] != ""].str.split("|").explode()
            .value_counts().head(12).rename_axis("Mood/Theme").reset_index(name="Tracks")
        )
        if not m_top.empty:
            render_plotly_chart(
                bar_distribution(m_top, "Mood/Theme", "Tracks", "Top 12 Mood/Theme Tags", "Mood/Theme", "Tracks", horizontal=True),
                key="de_mood",
            )
        ml_df = (
            filtered.loc[filtered["n_genre_tags"] > 0, "n_genre_tags"]
            .value_counts().sort_index().rename_axis("Genres per Track").reset_index(name="Tracks")
        )
        if not ml_df.empty:
            render_plotly_chart(
                bar_distribution(ml_df, "Genres per Track", "Tracks", "Multi-label Genre Cardinality", "Genre Tags per Track", "Tracks"),
                key="de_ml",
            )

    s1, s2, s3 = st.columns(3)
    with s1:
        sp_df = filtered["split"].value_counts().rename_axis("Split").reset_index(name="Tracks")
        render_plotly_chart(bar_distribution(sp_df, "Split", "Tracks", "Split Distribution", "Partition", "Tracks"), key="de_sp")
    with s2:
        lc_df = filtered["license_category"].value_counts().rename_axis("License").reset_index(name="Tracks")
        render_plotly_chart(bar_distribution(lc_df, "License", "Tracks", "License Distribution", "CC License", "Tracks"), key="de_lc")
    with s3:
        art_top = filtered["artist_id"].value_counts().head(12).rename_axis("Artist ID").reset_index(name="Tracks")
        render_plotly_chart(bar_distribution(art_top, "Artist ID", "Tracks", "Top 12 Artists by Track Count", "Artist ID", "Tracks", horizontal=True), key="de_art")

with tabs[1]:
    page_size = st.selectbox("Rows per page", [25, 50, 100], index=1)
    total_pages = max(1, (len(filtered) + page_size - 1) // page_size)
    page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
    page_df, _ = paginate_dataframe(filtered, int(page_num), int(page_size))
    display_df = pd.DataFrame(
        {
            "TRACK_ID": page_df["track_id"],
            "ARTIST_ID": page_df["artist_id"],
            "TRACK_TITLE": page_df["track_title"],
            "ARTIST_NAME": page_df["artist_name"],
            "TAGS": (
                page_df["genre_tags"].fillna("")
                + page_df["instrument_tags"].apply(lambda s: f" | inst:{s}" if s else "")
                + page_df["mood_theme_tags"].apply(lambda s: f" | mood:{s}" if s else "")
            ),
            "SPLIT": page_df["split"],
            "LICENSE_STATUS": page_df["license_status"] + " (" + page_df["license_category"] + ")",
        }
    )
    st.caption(f"Showing page {int(page_num)} of {total_pages} ({len(filtered):,} matching tracks).")
    st.dataframe(display_df, use_container_width=True, hide_index=True)

with tabs[2]:
    licensed_only = filtered[filtered["eligibility_decision"] == "ELIGIBLE"].copy()
    st.info(
        f"Export restricts to **{len(licensed_only):,}** license-eligible tracks (`ELIGIBLE` non-ND Creative Commons). "
        "ND/REQUIRES_REVIEW rows are excluded from export.",
        icon="📄",
    )
    if st.button("Prepare Licensed Metadata CSV Export", disabled=licensed_only.empty):
        export_cols = ["track_id", "artist_id", "track_title", "artist_name", "genre_tags", "instrument_tags", "mood_theme_tags", "split", "license_category", "license_url"]
        csv_bytes, prov, _, _ = export_table_with_provenance(
            licensed_only[export_cols],
            "licensed_metadata_export",
            data_status="VERIFIED_METADATA_ELIGIBLE_ONLY",
            source_dataset="MTG-Jamendo Metadata (CC BY-NC-SA 4.0)",
        )
        st.download_button("Download CSV", data=csv_bytes, file_name="musicscope_licensed_metadata.csv", mime="text/csv")
        st.json(prov)
