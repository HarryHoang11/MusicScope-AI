"""Kiểm toán PDF Regression & Nhất quán 5 Định dạng cho 5 Báo cáo Đại diện (Phase 8.1 Workstream D)."""

from __future__ import annotations

import json
import re
import zlib
from pathlib import Path

import pytest

from src.services.research_report_generator import generate_research_report

REPRESENTATIVE_REPORTS = [
    ("dataset_overview", False),
    ("descriptive_stats", True),
    ("music_similarity", False),
    ("listener_trends", True),
    ("comprehensive", False),
]


def _extract_pdf_text_tokens(pdf_bytes: bytes) -> str:
    tokens: list[str] = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf_bytes, flags=re.DOTALL):
        try:
            decomp = zlib.decompress(match.group(1)).decode("latin1", errors="ignore")
            tokens.append(decomp)
            chars = re.findall(r"\(([^()\\]*(?:\\.[^()\\]*)*)\)", decomp)
            if chars:
                tokens.append("".join(chars))
        except Exception:
            continue
    return "\n".join(tokens)


@pytest.mark.parametrize(("report_type", "use_synth"), REPRESENTATIVE_REPORTS)
def test_workstream_d_five_pdfs_structure_cross_format_and_metadata(report_type: str, use_synth: bool) -> None:
    bundle = generate_research_report(report_type, use_synthetic_preview=use_synth, random_seed=42)
    pdf_b = bundle["pdf_bytes"]
    md_txt = bundle["markdown_bytes"].decode("utf-8")
    html_txt = bundle["html_bytes"].decode("utf-8")
    csv_txt = bundle["csv_bytes"].decode("utf-8")
    prov = json.loads(bundle["json_bytes"].decode("utf-8"))

    # 1. PDF cấu trúc hợp lệ, /Info metadata, số trang, font & image nhúng
    assert pdf_b.startswith(b"%PDF-1.")
    assert pdf_b.rstrip().endswith(b"%%EOF")
    assert b"/Title" in pdf_b and b"/Author" in pdf_b
    assert b"/Type /Font" in pdf_b
    assert b"/Subtype /Image" in pdf_b
    assert b"/Type /Page" in pdf_b

    # 2. Kiểm tra nội dung text giải mã trong PDF (chỉ số, cột, không rỗng)
    streams_txt = _extract_pdf_text_tokens(pdf_b)
    assert "MusicScope AI" in streams_txt
    if report_type == "descriptive_stats":
        assert "cv_pct" in streams_txt

    # 3. Nhất quán 5 định dạng (Markdown, HTML <table>, CSV, JSON provenance, PDF)
    assert f"`{prov['sample_size']:,}`" in md_txt
    assert f"{prov['sample_size']:,}" in html_txt
    assert "<table" in html_txt and "</table>" in html_txt
    assert prov["spotify_data_used"] is False and prov["pii_excluded"] is True
    for col in bundle["table_df"].columns:
        assert str(col) in csv_txt
        assert str(col) in html_txt

    if use_synth:
        assert "SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS" in md_txt
        assert "SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS" in html_txt
        assert "SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS" in prov["limitations"]
