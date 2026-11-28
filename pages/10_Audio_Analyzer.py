"""Page 10: Real-Time Ephemeral Audio Signal & Librosa Descriptor Analyzer."""

from __future__ import annotations

import io
import numpy as np
import pandas as pd
import soundfile as sf
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from src.services.analytics_service import analyze_uploaded_audio_bytes, export_table_with_provenance
from src.visualization.plotly_charts import audio_signal_plots

init_page(
    "Audio Analyzer",
    "10 · Ephemeral Audio Signal Analyzer (Librosa DSP)",
    "Upload a local audio file (.wav, .mp3, .flac, .ogg <= 50 MB) for transient Librosa signal inspection. Uploaded audio is never stored permanently.",
)

c1, c2 = st.columns([2, 1])
with c1:
    uploaded = st.file_uploader("Upload Audio Track (.wav, .mp3, .flac, .ogg | Max 50 MB)", type=["wav", "mp3", "flac", "ogg"])
with c2:
    st.markdown("**Algorithmic DSP Smoke Signal**")
    use_synth_tone = st.button("Generate Ephemeral 4s Harmonic Test WAV")
    if use_synth_tone:
        sr_demo = 22050
        t = np.linspace(0.0, 4.0, sr_demo * 4, endpoint=False)
        sig = 0.45 * np.sin(2 * np.pi * 220.0 * t) + 0.25 * np.sin(2 * np.pi * 440.0 * t) + 0.10 * np.sin(2 * np.pi * 660.0 * t)
        buf = io.BytesIO()
        sf.write(buf, sig.astype(np.float32), sr_demo, format="WAV")
        st.session_state["ephemeral_demo_bytes"] = buf.getvalue()
        st.session_state["ephemeral_demo_name"] = "SYNTHETIC_440Hz_test_signal.wav"

file_bytes: bytes | None = None
file_name: str | None = None
is_demo_tone = False

if uploaded is not None:
    file_bytes = uploaded.getvalue()
    file_name = uploaded.name
    st.audio(file_bytes)
elif "ephemeral_demo_bytes" in st.session_state:
    file_bytes = st.session_state["ephemeral_demo_bytes"]
    file_name = st.session_state["ephemeral_demo_name"]
    is_demo_tone = True

if file_bytes is None or file_name is None:
    st.info("Upload an audio file above—or click **Generate Ephemeral 4s Harmonic Test WAV**—to inspect real-time Waveform, Mel Spectrogram, MFCCs, and 65 acoustic descriptors.")
else:
    if is_demo_tone:
        st.warning("**SYNTHETIC TEST SIGNAL:** Generated purely in memory (`440 Hz` harmonic chord) for DSP pipeline verification.", icon="🧪")

    try:
        analysis = analyze_uploaded_audio_bytes(file_bytes, file_name)
    except Exception as exc:
        st.error(f"Audio validation/decoding failed: {exc}", icon="❌")
    else:
        val = analysis["validation"]
        feats = analysis["features"]

        if not analysis["classification_available"]:
            st.warning(analysis["classification_notice"], icon="🚫")

        k_cols = st.columns(5)
        render_kpi_card(k_cols[0], "Duration", f"{val['duration_sec']:.2f} s", f"{val['sample_rate_hz']:,} Hz native")
        render_kpi_card(k_cols[1], "Tempo Estimate", f"{feats['tempo_bpm']:.1f} BPM", "Librosa beat tracker")
        render_kpi_card(k_cols[2], "Spectral Centroid", f"{feats['spectral_centroid_mean']:.0f} Hz", "Tonal brightness")
        render_kpi_card(k_cols[3], "RMS Energy", f"{feats['rms_mean']:.4f}", f"Peak {val['peak_abs']:.3f}")
        render_kpi_card(k_cols[4], "Silence Ratio", f"{val['silence_ratio'] * 100:.1f}%", f"Channels: {val['channels']}")

        plots = audio_signal_plots(analysis["waveform"], analysis["sample_rate_hz"])
        render_plotly_chart(plots["waveform"], key="audio_wf")
        left, right = st.columns(2)
        with left:
            render_plotly_chart(plots["mel_spectrogram"], key="audio_mel")
        with right:
            render_plotly_chart(plots["mfcc"], key="audio_mfcc")

        feat_rows = analysis["feature_catalog"].copy()
        feat_rows["extracted_value"] = [round(float(feats[name]), 6) for name in feat_rows["feature"]]
        st.markdown("#### Extracted 65 Acoustic Feature Vector")
        st.dataframe(feat_rows, use_container_width=True, hide_index=True)

        origin_lbl = "SYNTHETIC_SIGNAL_TEST" if is_demo_tone else "USER_UPLOADED_EPHEMERAL_AUDIO"
        csv_bytes, _, _, _ = export_table_with_provenance(
            pd.DataFrame([{"filename": file_name, **feats}]),
            "ephemeral_audio_features",
            data_status=origin_lbl,
            source_dataset=file_name,
        )
        st.download_button("Export Extracted Feature Vector CSV", data=csv_bytes, file_name="ephemeral_audio_features.csv", mime="text/csv")
