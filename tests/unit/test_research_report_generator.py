"""Kiểm thử đơn vị cho Workstream D & E — Báo cáo Nghiên cứu Tự động & Pipeline 10 bước (Trang 14)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.services.research_report_generator import (
    REPORT_TYPES,
    generate_research_report,
    run_reproducible_research_pipeline,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("report_type", list(REPORT_TYPES.keys()))
def test_all_seven_report_types_produce_valid_five_formats_and_provenance(report_type: str) -> None:
    bundle = generate_research_report(report_type, use_synthetic_preview=False, random_seed=42)
    assert len(bundle["sections"]) == 12
    md_txt = bundle["markdown_bytes"].decode("utf-8")
    html_txt = bundle["html_bytes"].decode("utf-8")
    assert "MusicScope AI" in md_txt
    assert "<!DOCTYPE html>" in html_txt and "0 PII" in html_txt
    assert bundle["pdf_bytes"].startswith(b"%PDF-")
    assert len(bundle["pdf_bytes"]) > 5000

    prov = json.loads(bundle["json_bytes"].decode("utf-8"))
    assert prov["report_type"] == report_type
    assert prov["spotify_data_used"] is False
    assert prov["pii_excluded"] is True
    assert prov["secrets_present"] is False
    assert len(prov["dataset_fingerprint_sha256"]["metadata_catalog_parquet"]) == 64


def test_reproducible_ten_step_pipeline_and_page_14_on_demand_execution() -> None:
    run_out = run_reproducible_research_pipeline(report_type="comprehensive", use_synthetic_preview=True, random_seed=7)
    assert run_out["pipeline_status"] == "COMPLETED"
    assert len(run_out["steps"]) == 10
    assert all(s["validation_passed"] for s in run_out["steps"])
    assert "SYNTHETIC" in run_out["report_bundle"]["provenance"]["data_status"]

    # Trang 14 KHÔNG chạy tự động pipeline nặng khi mới tải
    at = AppTest.from_file(str(REPO_ROOT / "pages/14_Research_Reports.py"), default_timeout=45)
    at.run()
    assert not at.exception
    assert "phase7_report_run" not in at.session_state

    # Chỉ chạy khi người dùng nhấn nút
    btn = next(b for b in at.button if b.key == "rr_run_pipeline_btn")
    btn.click().run()
    assert not at.exception
    assert "phase7_report_run" in at.session_state
    assert at.session_state["phase7_report_run"]["pipeline_status"] == "COMPLETED"
