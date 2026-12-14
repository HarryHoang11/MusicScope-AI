"""Kiểm thử tập trung hệ thống Việt hóa (src/i18n/vi.py), UTF-8 và bảo toàn schema gốc."""

from __future__ import annotations

from pathlib import Path

from src.feature_extraction.extractor import get_feature_catalog_df
from src.i18n.vi import (
    COLUMN_DISPLAY_MAP,
    NAV_PAGES,
    PAGE_TEXT,
    STATUS_TEXT,
    format_feature_catalog_vi,
    rename_columns_for_display,
    translate_runtime_status,
)
from src.preprocessing.dataset_builder import load_metadata_catalog

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_i18n_navigation_and_statuses_complete() -> None:
    assert len(NAV_PAGES) == 16
    for script_path, icon, label in NAV_PAGES:
        assert (REPO_ROOT / script_path).is_file()
        assert len(icon) >= 1
        assert len(label.strip()) > 0
        # Không giữ tên tiếng Anh thô trong nhãn điều hướng phân tích chính
        assert "Overview" not in label
        assert "Dataset Explorer" not in label
        assert "Audio Analyzer" not in label

    assert any(
        script == "pages/11_Research_FAQ.py" and "Research & FAQ — Câu hỏi và phương pháp nghiên cứu" in lbl
        for script, _, lbl in NAV_PAGES
    )
    assert any(
        script == "pages/12_Listener_Trends.py" and "Listener Trends — Phân tích xu hướng và hành vi người nghe" in lbl
        for script, _, lbl in NAV_PAGES
    )
    assert any(
        script == "pages/13_Music_Similarity.py" and "Music Similarity — Phân tích độ tương đồng âm nhạc" in lbl
        for script, _, lbl in NAV_PAGES
    )
    assert any(
        script == "pages/14_Research_Reports.py" and "Research Reports — Báo cáo nghiên cứu tự động" in lbl
        for script, _, lbl in NAV_PAGES
    )
    assert any(
        script == "pages/15_Linear_Regression.py" and "Linear Regression Analysis" in lbl
        for script, _, lbl in NAV_PAGES
    )

    assert STATUS_TEXT["METADATA_VERIFIED"] == "SIÊU DỮ LIỆU ĐÃ XÁC MINH"
    assert STATUS_TEXT["AUDIO_PILOT_BLOCKED"] == "THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN"
    assert STATUS_TEXT["MODEL_NOT_TRAINED"] == "MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN"
    assert STATUS_TEXT["EVALUATION_NOT_AVAILABLE"] == "CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ"
    assert translate_runtime_status("BLOCKED") == "ĐANG BỊ CHẶN"
    assert translate_runtime_status("VERIFIED") == "ĐÃ XÁC MINH"
    assert translate_runtime_status("NOT VERIFIED") == "CHƯA XÁC MINH"
    assert len(PAGE_TEXT) == 16
    assert "15" in PAGE_TEXT and "Linear Regression Analysis" in PAGE_TEXT["15"]["page_title"]


def test_display_column_mapping_preserves_original_schemas() -> None:
    cat = get_feature_catalog_df()
    orig_cols = list(cat.columns)
    vi_cat = format_feature_catalog_vi(cat)
    assert list(cat.columns) == orig_cols  # DataFrame gốc không bị biến đổi
    assert "Tên đặc trưng" in vi_cat.columns
    assert "Nhóm đặc trưng" in vi_cat.columns
    assert "Ý nghĩa âm học" in vi_cat.columns
    assert "Đơn vị" in vi_cat.columns
    assert "Nhịp điệu" in set(vi_cat["Nhóm đặc trưng"])

    meta = load_metadata_catalog()
    assert "track_id" in meta.columns
    assert "artist_id" in meta.columns
    assert "genre_tags" in meta.columns
    assert len(meta) == 55609

    sample_stats = meta[["split"]].head(3).rename(columns={"split": "mean"})
    renamed = rename_columns_for_display(sample_stats)
    assert COLUMN_DISPLAY_MAP["mean"] in renamed.columns


def test_glossary_and_source_files_valid_utf8() -> None:
    glossary = REPO_ROOT / "docs" / "VIETNAMESE_GLOSSARY.md"
    assert glossary.is_file()
    txt = glossary.read_text(encoding="utf-8")
    assert "Phân tích thành phần chính" in txt
    assert "Hệ số cepstral tần số Mel" in txt
    assert "Trọng tâm phổ" in txt
