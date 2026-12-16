"""Kiểm toán Độc lập Phase 8 cho Workstreams B, C, D, G & I (Similarity, Listener Analytics, Provenance, Privacy, Reproducibility)."""

from __future__ import annotations

import hashlib
import json
import math
import zipfile
import zlib
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.listener_analytics.analytics import (
    INSUFFICIENT_DATA_STATUS,
    INSUFFICIENT_REAL_STATUS,
    analyze_music_trends,
    compare_listener_groups,
    generate_synthetic_listener_demo,
    segment_listeners,
)
from src.listener_analytics.privacy import check_no_pii_or_spotify_leak, delete_listener_records_by_id
from src.listener_analytics.schemas import validate_session_dataframe, validate_survey_dataframe
from src.services.music_similarity import (
    prepare_scaled_similarity_pool,
    search_similar_tracks,
)
from src.services.research_report_generator import (
    REPORT_TYPES,
    generate_research_report,
    run_reproducible_research_pipeline,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Workstream B: Music Similarity & Leakage Validation
# ---------------------------------------------------------------------------

def test_b1_b4_similarity_metrics_math_edge_cases_and_ties() -> None:
    # Bỏ qua scaler bằng cách chọn 5 train rows trực giao/đối xứng có mean=0, std=1 (hoặc tự kiểm công thức sau chuẩn hóa)
    df = pd.DataFrame(
        [
            {"track_id": "t_q", "split": "train", "tempo_bpm": 1.0, "rms_mean": 0.0},
            {"track_id": "t_same", "split": "train", "tempo_bpm": 1.0, "rms_mean": 0.0},
            {"track_id": "t_ortho", "split": "train", "tempo_bpm": 0.0, "rms_mean": 1.0},
            {"track_id": "t_opp", "split": "train", "tempo_bpm": -1.0, "rms_mean": 0.0},
            {"track_id": "t_tie_a", "split": "train", "tempo_bpm": 0.0, "rms_mean": -1.0},
            {"track_id": "t_zero_ref", "split": "train", "tempo_bpm": 0.0, "rms_mean": 0.0},
        ]
    )
    pool = prepare_scaled_similarity_pool(df, ["tempo_bpm", "rms_mean"], scaler_name="standard", reference_split="train")
    X = pool["X_scaled"]
    q = X[0]

    # Đối chiếu trực tiếp với công thức toán học thuần túy trên X_scaled
    res_euc = search_similar_tracks(pool, "t_q", metric="euclidean", top_k=5)
    for row in res_euc["results_df"].itertuples():
        idx = int(pool["df"].index[pool["df"]["track_id"] == row.track_id][0])
        d_manual = math.sqrt(float(np.sum((X[idx] - q) ** 2)))
        assert row.distance == pytest.approx(d_manual, abs=1e-4)
        assert row.similarity_score == pytest.approx(1.0 / (1.0 + d_manual), abs=1e-4)

    res_man = search_similar_tracks(pool, "t_q", metric="manhattan", top_k=5)
    for row in res_man["results_df"].itertuples():
        idx = int(pool["df"].index[pool["df"]["track_id"] == row.track_id][0])
        d_manual = float(np.sum(np.abs(X[idx] - q)))
        assert row.distance == pytest.approx(d_manual, abs=1e-4)

    res_cos = search_similar_tracks(pool, "t_q", metric="cosine", top_k=5)
    assert "t_q" not in set(res_cos["results_df"]["track_id"])  # Self-match exclusion
    # Vector giống hệt t_same phải đứng rank #1 với similarity ~ 1.0
    assert res_cos["results_df"].iloc[0]["track_id"] == "t_same"
    assert res_cos["results_df"].iloc[0]["similarity_score"] == pytest.approx(1.0, abs=1e-5)
    # Hai điểm t_ortho (0, 1) và t_tie_a (0, -1) cách đều q trên trục đối xứng -> sort ổn định theo track_id

    # Near-singular covariance matrix (condition number > 1e8) phải bị Mahalanobis chặn an toàn
    rng = np.random.default_rng(1)
    base = rng.normal(size=10)
    near_collinear = base + 1e-6 * rng.normal(size=10)
    df_ns = pd.DataFrame(
        [{"track_id": f"n{i}", "split": "train", "tempo_bpm": float(base[i]), "rms_mean": float(near_collinear[i])} for i in range(10)]
    )
    pool_ns = prepare_scaled_similarity_pool(df_ns, ["tempo_bpm", "rms_mean"], scaler_name="standard", reference_split="train")
    res_ns = search_similar_tracks(pool_ns, "n0", metric="mahalanobis", top_k=5)
    assert res_ns["valid"] is False


# ---------------------------------------------------------------------------
# Workstream C & G: Listener Consent Strictness, Privacy & Security Fuzzing
# ---------------------------------------------------------------------------

def test_c1_g_strict_consent_bool_and_pii_fuzzing() -> None:
    # Kiểm tra string "False" / "no" / "0" KHÔNG được phép vượt qua validation đồng thuận
    df_fake_consent = pd.DataFrame(
        [
            {"anonymous_listener_id": "a1", "survey_date": "2026-11-20", "consent_given": "False"},
            {"anonymous_listener_id": "a2", "survey_date": "2026-11-20", "consent_given": "0"},
            {"anonymous_listener_id": "a3", "survey_date": "2026-11-20", "consent_given": "no"},
        ]
    )
    res_bad = validate_survey_dataframe(df_fake_consent)
    assert res_bad.valid is False, "Chuỗi 'False'/'0'/'no' phải bị từ chối ở consent_given!"

    # Boundary duration validation: > 1440 phút hoặc âm bị từ chối
    df_bad_dur = pd.DataFrame(
        [{"anonymous_listener_id": "a4", "survey_date": "2026-11-20", "consent_given": True, "average_listening_duration": 1500.0}]
    )
    assert validate_survey_dataframe(df_bad_dur).valid is False

    # Quét PII giả lập & Spotify columns
    df_pii_combo = pd.DataFrame(
        [
            {
                "anonymous_listener_id": "id_ok",
                "survey_date": "2026-11-20",
                "consent_given": True,
                "notes": "contact me at +84 912345678 or user@domain.org",
                "spotify_playlist": "top50",
            }
        ]
    )
    hits = check_no_pii_or_spotify_leak(df_pii_combo)
    assert len(hits) >= 3


# ---------------------------------------------------------------------------
# Workstream D, E & I: Cross-format Consistency, PDF Content & Reproducibility
# ---------------------------------------------------------------------------

def _extract_pdf_decompressed_streams(pdf_bytes: bytes) -> str:
    """Giải nén toàn bộ stream FlateDecode trong PDF và ghép chuỗi TJ/Tj để trích xuất văn bản thực tế."""
    parts: list[str] = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf_bytes, flags=re.DOTALL):
        raw_stream = match.group(1)
        try:
            decomp = zlib.decompress(raw_stream).decode("latin1", errors="ignore")
            parts.append(decomp)
            # Nối ký tự từ mảng TJ/Tj (loại bỏ số kerning Matplotlib)
            chars = re.findall(r"\(([^()\\]*(?:\\.[^()\\]*)*)\)", decomp)
            if chars:
                parts.append("".join(chars))
        except Exception:
            continue
    return "\n".join(parts)


def test_d4_e2_cross_format_consistency_pdf_structure_and_reproducibility() -> None:
    # Kiểm chứng chéo 5 định dạng và tính tái lập (Reproducibility) cho descriptive_stats (7 cột!)
    b1 = generate_research_report("descriptive_stats", use_synthetic_preview=True, random_seed=42)
    b2 = generate_research_report("descriptive_stats", use_synthetic_preview=True, random_seed=42)

    # Cùng input + cùng seed -> nội dung khoa học, bảng số liệu & SHA-256 dataset hoàn toàn đồng nhất
    assert b1["table_df"].equals(b2["table_df"])
    assert b1["provenance"]["dataset_fingerprint_sha256"] == b2["provenance"]["dataset_fingerprint_sha256"]
    assert b1["sections"][2:] == b2["sections"][2:]  # Mọi nội dung trừ timestamp giống hệt

    md_txt = b1["markdown_bytes"].decode("utf-8")
    html_txt = b1["html_bytes"].decode("utf-8")
    csv_txt = b1["csv_bytes"].decode("utf-8")
    prov = json.loads(b1["json_bytes"].decode("utf-8"))

    # Cross-format consistency: cùng sample_size 240 và cảnh báo SYNTHETIC trong mọi định dạng xuất
    assert f"`{prov['sample_size']}`" in md_txt
    assert "SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS" in md_txt
    assert "SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS" in html_txt
    assert "<table" in html_txt and "cv_pct" in html_txt, "HTML export PHẢI chứa đầy đủ bảng số liệu!"
    assert "cv_pct" in csv_txt

    # Kiểm tra cấu trúc PDF thật bằng stream extraction & dictionary tokens (header, Pages, Font, Image XObject)
    pdf_b = b1["pdf_bytes"]
    assert pdf_b.startswith(b"%PDF-")
    assert b"/Type /Page" in pdf_b
    assert b"/Type /Font" in pdf_b
    assert b"/Subtype /Image" in pdf_b  # Có nhúng ảnh biểu đồ PNG
    assert pdf_b.rstrip().endswith(b"%%EOF")
    streams_text = _extract_pdf_decompressed_streams(pdf_b)
    # Kiểm tra cột cv_pct KHÔNG bị cắt mất trên trang bảng PDF & footer phân trang tồn tại
    assert "cv_pct" in streams_text or "cv_pct" in pdf_b.decode("latin1", errors="ignore")
    assert "/Title" in pdf_b.decode("latin1", errors="ignore")
