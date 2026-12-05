"""Trang 10: Bộ Phân tích Tệp Âm thanh & Đặc trưng Librosa Tức thời."""

from __future__ import annotations

import io
import json
import numpy as np
import pandas as pd
import soundfile as sf
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from src.i18n.vi import PAGE_TEXT, format_feature_catalog_vi
from src.observability.safe_logging import log_safe_exception
from src.services.analytics_service import (
    analyze_uploaded_audio_bytes,
    build_ephemeral_audio_export,
)
from src.visualization.plotly_charts import audio_signal_plots

txt = PAGE_TEXT["10"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

c1, c2 = st.columns([2, 1])
with c1:
    uploaded = st.file_uploader(
        "Tải lên Tệp Âm thanh (.wav, .mp3, .flac, .ogg | Tối đa 50 MB)",
        type=["wav", "mp3", "flac", "ogg"],
    )
with c2:
    st.markdown("**Tín hiệu Kiểm thử Thuật toán DSP**")
    use_synth_tone = st.button("Tạo Tệp WAV Sóng hài Kiểm thử (4 giây)")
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
    st.info("Hãy tải lên một tệp âm thanh ở trên — hoặc bấm **Tạo Tệp WAV Sóng hài Kiểm thử (4 giây)** — để xem Dạng sóng, Phổ Mel, MFCC và 65 đặc trưng âm học tức thời.")
else:
    if is_demo_tone:
        st.warning("**TÍN HIỆU KIỂM THỬ TỔNG HỢP (SYNTHETIC):** Được sinh tạm trong bộ nhớ (`hợp âm 440 Hz`) nhằm kiểm chứng pipeline DSP.", icon="🧪")

    try:
        with st.spinner("Đang giải mã và trích xuất 65 đặc trưng âm thanh bằng Librosa..."):
            analysis = analyze_uploaded_audio_bytes(file_bytes, file_name)
    except Exception as exc:
        # Keep temporary paths and decoder internals out of logs and the public UI.
        incident_id = log_safe_exception("audio_analysis_failed", exc)
        st.error(
            "Không thể phân tích tệp này. Hãy kiểm tra định dạng, dung lượng (≤ 50 MB), thời lượng (≤ 10 phút) và tính toàn vẹn của âm thanh. "
            f"Mã sự cố: `{incident_id}`.",
            icon="❌",
        )
    else:
        val = analysis["validation"]
        y_sig = analysis["waveform"]
        feats = analysis["features"]
        peak_abs = float(np.max(np.abs(y_sig))) if y_sig.size else 0.0
        silence_ratio = float(np.mean(np.abs(y_sig) < 1e-4)) if y_sig.size else 0.0

        if not analysis["classification_available"]:
            st.warning(analysis["classification_notice"], icon="🚫")

        k_cols = st.columns(5)
        render_kpi_card(
            k_cols[0],
            "Thời lượng",
            f"{(val.duration_seconds or 0.0):.2f} giây",
            f"{(val.sample_rate_native or analysis['sample_rate_hz']):,} Hz gốc",
        )
        render_kpi_card(k_cols[1], "Nhịp độ Ước lượng", f"{feats['tempo_bpm']:.1f} BPM", "Bộ theo dõi nhịp Librosa")
        render_kpi_card(k_cols[2], "Trọng tâm Phổ", f"{feats['spectral_centroid_mean']:.0f} Hz", "Độ sáng âm sắc")
        render_kpi_card(k_cols[3], "Năng lượng RMS", f"{feats['rms_mean']:.4f}", f"Biên độ đỉnh {peak_abs:.3f}")
        render_kpi_card(k_cols[4], "Tỷ lệ Khoảng lặng", f"{silence_ratio * 100:.1f}%", f"Số kênh gốc: {val.channels_native or 1}")

        plots = audio_signal_plots(analysis["waveform"], analysis["sample_rate_hz"])
        render_plotly_chart(plots["waveform"], key="audio_wf")
        left, right = st.columns(2)
        with left:
            render_plotly_chart(plots["mel_spectrogram"], key="audio_mel")
        with right:
            render_plotly_chart(plots["mfcc"], key="audio_mfcc")

        feat_raw = analysis["feature_catalog"].copy()
        feat_raw["extracted_value"] = [round(float(feats[name]), 6) for name in feat_raw["name"]]
        st.markdown("#### Bảng 65 Đặc trưng Âm thanh Đã Trích xuất")
        st.dataframe(format_feature_catalog_vi(feat_raw), use_container_width=True, hide_index=True)

        origin_lbl = "TÍN HIỆU KIỂM THỬ TỔNG HỢP (SYNTHETIC)" if is_demo_tone else "ÂM THANH NGƯỜI DÙNG TẢI LÊN TỨC THỜI"
        export_source = "SYNTHETIC_TEST_SIGNAL" if is_demo_tone else "USER_UPLOAD"
        export_df = pd.DataFrame([{"source": export_source, **feats}])
        csv_bytes, provenance = build_ephemeral_audio_export(export_df, data_status=origin_lbl)
        st.download_button("Tải xuống Vectơ Đặc trưng Trích xuất CSV", data=csv_bytes, file_name="ephemeral_audio_features.csv", mime="text/csv")
        provenance_bytes = json.dumps(provenance, ensure_ascii=False, indent=2).encode("utf-8")
        st.download_button(
            "Tải xuống Hồ sơ Nguồn gốc JSON",
            data=provenance_bytes,
            file_name="ephemeral_audio_features_provenance.json",
            mime="application/json",
        )
