"""Page 03: Independent Librosa Audio Feature Engineering Specification & Preview."""

from __future__ import annotations

import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.page_helpers import init_page, require_feature_dataset_or_preview
from src.feature_extraction.extractor import FEATURE_NAMES, get_feature_catalog_df
from src.services.analytics_service import export_table_with_provenance
from src.visualization.plotly_charts import feature_distribution_plot

init_page(
    "Audio Features",
    "03 · Audio Feature Engineering (Independent Librosa Schema)",
    "65 independent acoustic signal descriptors across Time-domain, Spectral, Rhythm, Harmonic, and Cepstral groups. Zero Spotify features.",
)

catalog_df = get_feature_catalog_df()
group_sel = st.selectbox("Filter Feature Catalog by Group", ["ALL", *sorted(catalog_df["group"].unique().tolist())])
view_cat = catalog_df if group_sel == "ALL" else catalog_df[catalog_df["group"] == group_sel]
st.dataframe(view_cat, use_container_width=True, hide_index=True)

st.divider()
df_feat, is_synth, origin = require_feature_dataset_or_preview(
    "03_audio_features",
    "Librosa dataset feature extraction requires verified local MTG-Jamendo audio files.",
)

if df_feat is not None:
    feat_choice = st.selectbox("Inspect Feature Distribution", list(FEATURE_NAMES), index=0)
    unit = catalog_df.loc[catalog_df["name"] == feat_choice, "unit"].iloc[0]
    kind = st.radio("Plot Type", ["histogram", "boxplot", "violin"], horizontal=True)
    render_plotly_chart(
        feature_distribution_plot(df_feat, feat_choice, unit=unit, kind=kind, caption=f"Data origin: {origin}"),
        key="af_dist",
    )
    if st.button("Export Feature Table with Provenance"):
        csv_bytes, prov, _, _ = export_table_with_provenance(
            df_feat,
            "synthetic_audio_features" if is_synth else "verified_audio_features",
            data_status=origin,
            source_dataset=origin,
        )
        st.download_button("Download Feature CSV", data=csv_bytes, file_name="audio_features.csv", mime="text/csv")
        st.json(prov)
