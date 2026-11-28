"""Unit tests for static verified charts, provenance reporting, and generated artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from src.config import OFFICIAL_COMMIT_SHA
from src.preprocessing.dataset_builder import load_metadata_catalog
from src.reporting.generator import build_provenance_record, generate_all_research_reports
from src.services.analytics_service import (
    filter_metadata_catalog,
    get_license_summary_dict,
    get_split_audit_dict,
    paginate_dataframe,
)
from src.visualization.static_charts import save_verified_metadata_charts


def test_build_provenance_record_and_filters() -> None:
    prov = build_provenance_record("sample.csv", "VERIFIED", "MTG-Jamendo")
    assert prov["spotify_data_used"] is False
    assert prov["dataset_version"] == OFFICIAL_COMMIT_SHA

    cat = load_metadata_catalog()
    assert len(cat) == 55609
    assert int(cat["audio_available_locally"].sum()) == 0

    filtered = filter_metadata_catalog(cat, license_filter="ELIGIBLE_ONLY", split_filter="train")
    assert len(filtered) > 0
    assert (filtered["eligibility_decision"] == "ELIGIBLE").all()
    assert (filtered["split"] == "train").all()
    page_df, n_pages = paginate_dataframe(filtered, page=1, page_size=50)
    assert len(page_df) == 50
    assert n_pages >= 1


def test_generate_reports_and_verified_charts_in_tmp(tmp_path: Path) -> None:
    cat = load_metadata_catalog()
    lic = get_license_summary_dict()
    split_a = get_split_audit_dict()

    charts = save_verified_metadata_charts(cat, lic, tmp_path / "charts")
    assert len(charts) == 6
    assert all(p.is_file() and p.stat().st_size > 10_000 for p in charts)

    reports = generate_all_research_reports(
        cat,
        lic,
        split_a,
        tmp_path / "reports",
        tmp_path / "tables",
        tmp_path / "exports",
    )
    assert "model_evaluation_report.md" in reports
    eval_txt = reports["model_evaluation_report.md"].read_text(encoding="utf-8")
    assert "MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN" in eval_txt
    assert "CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ" in eval_txt
    assert "THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN" in eval_txt

    prov_json = json.loads(reports["research_provenance.json"].read_text(encoding="utf-8"))
    assert prov_json["spotify_data_used"] is False
    assert prov_json["dataset_version"] == OFFICIAL_COMMIT_SHA


def test_canonical_workspace_outputs_exist() -> None:
    expected_charts = [
        "01_dataset_overview.png",
        "02_genre_distribution.png",
        "03_artist_distribution.png",
        "04_license_distribution.png",
        "05_tag_frequency.png",
        "06_multilabel_distribution.png",
    ]
    for fname in expected_charts:
        p = Path("outputs/charts") / fname
        assert p.is_file() and p.stat().st_size > 10_000, f"Missing/empty chart: {p}"

    assert Path("outputs/reports/final_research_report.md").is_file()
    assert Path("outputs/reports/final_research_report.html").is_file()
    assert Path("outputs/exports/research_provenance.json").is_file()
