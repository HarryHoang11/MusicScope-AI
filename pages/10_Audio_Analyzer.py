"""Trang 10: Bộ Phân tích Tệp Âm thanh & Đặc trưng Librosa Tức thời."""

from __future__ import annotations

import io
import numpy as np
import pandas as pd
import soundfile as sf
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_status_panel, render_user_error, sanitize_user_message
from src.i18n.vi import PAGE_TEXT, format_feature_catalog_vi
from src.services.analytics_service import analyze_uploaded_audio_bytes, build_csv_export_bytes
from src.visualization.plotly_charts import audio_signal_plots

txt = PAGE_TEXT["10"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

c1, c2 = st.columns([2, 1])
with c1:
    uploaded = st.file_uploader(
        "Tải lên Tệp Âm thanh (.wav, .mp3, .flac, .ogg | Tối đa 50 MB)",
        type=["wav", "mp3", "flac", "ogg"],
    )
    st.caption(
        "Yêu cầu tệp hợp lệ ≥ 1.0 giây (khuyến nghị WAV 22.05 kHz). Khi tệp hợp lệ, hệ thống vừa xuất 65 đặc trưng DSP vừa chạy suy luận thử nghiệm GTZAN POC (`INTERNAL_POC_ONLY`); tệp lỗi hoặc thiếu model sẽ báo lỗi rõ ràng, không dùng dữ liệu tổng hợp thay thế."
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
        st.warning(
            "**DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA | TÍN HIỆU KIỂM THỬ TỔNG HỢP (SYNTHETIC):** "
            "Được sinh tạm trong bộ nhớ (`hợp âm 440 Hz`) nhằm kiểm chứng pipeline DSP.",
            icon="🧪",
        )

    try:
        with st.spinner("Đang giải mã và trích xuất 65 đặc trưng âm thanh bằng Librosa..."):
            analysis = analyze_uploaded_audio_bytes(file_bytes, file_name)
    except Exception as exc:
        render_user_error(
            "Giải mã hoặc kiểm định tệp âm thanh thất bại",
            "Không thể giải mã tệp âm thanh đầu vào hoặc thành phần xử lý tín hiệu chưa sẵn sàng.",
            exc=exc,
            recovery_steps=[
                "Đảm bảo tệp có định dạng .wav, .mp3, .flac hoặc .ogg hợp lệ (>= 1.0 giây)",
                "Hoặc nhấn 'Tạo Tệp WAV Sóng hài Kiểm thử (4 giây)' để kiểm tra pipeline",
            ],
            context_tag="audio_analyzer_10",
            preserve_dependency_hint=True,
            use_alert_box=True,
        )
    else:
        val = analysis["validation"]
        y_sig = analysis["waveform"]
        feats = analysis["features"]
        peak_abs = float(np.max(np.abs(y_sig))) if y_sig.size else 0.0
        silence_ratio = float(np.mean(np.abs(y_sig) < 1e-4)) if y_sig.size else 0.0

        if not analysis["classification_available"]:
            st.warning(analysis["classification_notice"], icon="🚫")

        poc_pred = analysis.get("experimental_poc_prediction") or {}
        if poc_pred.get("available"):
            with st.container(border=True):
                st.markdown(
                    "**Dự đoán Thử nghiệm 10 Thể loại GTZAN v2 (`[EXPERIMENTAL / INTERNAL POC ONLY — NOT FOR PRODUCTION]`)**"
                )
                if is_demo_tone:
                    st.caption(
                        "Lưu ý: Đang suy luận trên tín hiệu kiểm thử tổng hợp (440 Hz, ngoài phân phối nhạc thực tế) "
                        "chỉ để kiểm chứng luồng inference của mô hình `HybridSoftVoting_257d`."
                    )
                else:
                    st.caption(
                        "Suy luận tức thời bằng mô hình GTZAN Schema v2 (`HybridSoftVoting_257d`, 984 bản thu sạch, "
                        "`RESEARCH_ONLY_UNCLEAR_COPYRIGHT` / `INTERNAL_POC_ONLY`). Không thay thế mô hình đa nhãn MTG-Jamendo."
                    )
                p1, p2, p3 = st.columns(3)
                render_kpi_card(
                    p1,
                    "Thể loại Dự đoán (POC)",
                    str(poc_pred["predicted_genre"]).upper(),
                    f"Độ tin cậy: {(poc_pred.get('confidence') or 0.0) * 100:.1f}%",
                )
                render_kpi_card(
                    p2,
                    "Kiến trúc & Đặc trưng",
                    str(poc_pred.get("best_model", "HybridSoftVoting_257d")),
                    f"Input: {poc_pred.get('feature_input', 'hybrid_257d')}",
                )
                sha_short = str(poc_pred.get("model_sha256") or "")[:16]
                render_kpi_card(
                    p3,
                    "Phạm vi Pháp lý / SHA-256",
                    str(poc_pred.get("policy_disposition", "INTERNAL_POC_ONLY")),
                    f"SHA: {sha_short}..." if sha_short else "Model cục bộ",
                )
                top_df = pd.DataFrame(poc_pred.get("top_probabilities", [])[:5])
                if not top_df.empty:
                    top_df = top_df.rename(columns={"genre": "Thể loại (GTZAN 10)", "probability": "Xác suất Dự đoán"})
                    st.dataframe(top_df, width="stretch", hide_index=True)
        elif poc_pred.get("reason"):
            st_code = str(poc_pred.get("model_status_code", "MODEL_NOT_PACKAGED"))
            render_status_panel(
                "NOT_AVAILABLE",
                f"Suy luận thử nghiệm {poc_pred.get('best_model', 'HybridSoftVoting_257d')} chưa khả dụng",
                sanitize_user_message(poc_pred["reason"]),
                technical_badge=f"{st_code} · {poc_pred.get('policy_disposition', 'INTERNAL_POC_ONLY')}",
            )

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
        st.caption(
            "Bảng bên dưới hiển thị 65 đặc trưng DSP Librosa trực quan. Khi chạy suy luận GTZAN POC (`HybridSoftVoting_257d`, `INTERNAL_POC_ONLY`), "
            "hệ thống trích xuất thêm 192 thống kê Log-Mel (mean/std/max trên 64 dải Mel) từ cùng đoạn 30 giây 22.05 kHz để tạo đủ vectơ 257 chiều khớp với mô hình."
        )
        st.dataframe(format_feature_catalog_vi(feat_raw), width="stretch", hide_index=True)

        origin_lbl = "TÍN HIỆU KIỂM THỬ TỔNG HỢP (SYNTHETIC)" if is_demo_tone else "ÂM THANH NGƯỜI DÙNG TẢI LÊN TỨC THỜI"
        csv_bytes, _ = build_csv_export_bytes(
            pd.DataFrame([{"filename": file_name, **feats}]),
            "ephemeral_audio_features",
            data_status=origin_lbl,
            source_dataset=file_name,
        )
        st.download_button("Tải xuống Vectơ Đặc trưng Trích xuất CSV", data=csv_bytes, file_name="ephemeral_audio_features.csv", mime="text/csv")
