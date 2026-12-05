"""Kiểm thử toàn diện cho trang Research & FAQ, nội dung học thuật, tính nhất quán dữ liệu và link tham khảo."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from src.config import inspect_platform_status
from src.services.research_faq_content import (
    DATA_SOURCE_FACTS,
    QUALITATIVE_QUESTIONS,
    QUANTITATIVE_QUESTIONS,
    REFERENCE_BY_ID,
    REFERENCE_SOURCES,
    RESEARCH_PIPELINE_STAGES,
)
from src.visualization.plotly_charts import research_pipeline_diagram

REPO_ROOT = Path(__file__).resolve().parents[2]
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _count_sentences(text: str) -> int:
    parts = [s.strip() for s in SENTENCE_SPLIT_RE.split(text.strip()) if len(s.strip()) > 5]
    return len(parts)


def test_question_counts_sentences_formulas_and_citations() -> None:
    assert len(QUALITATIVE_QUESTIONS) >= 6
    assert len(QUANTITATIVE_QUESTIONS) >= 8

    # Kiểm tra đầy đủ chủ đề bắt buộc Định tính (6) và Định lượng (10)
    qual_blob = " ".join(q.question.lower() for q in QUALITATIVE_QUESTIONS)
    for kw in ("định tính", "thể loại", "khác nhau", "âm sắc", "kết hợp", "ứng dụng"):
        assert kw in qual_blob, f"Thiếu chủ đề định tính: {kw}"

    quant_blob = " ".join(q.question.lower() for q in QUANTITATIVE_QUESTIONS)
    for kw in ("định lượng", "tempo", "rms", "spectral centroid", "mfcc", "correlation", "k-means", "pca", "f1-score", "train"):
        assert kw in quant_blob, f"Thiếu chủ đề định lượng: {kw}"

    q_by_id = {q.qid: q for q in QUANTITATIVE_QUESTIONS}
    assert "không phải thuật toán phân loại" in q_by_id["QUANT-08"].answer.lower()
    assert "phân loại (classification" in q_by_id["QUANT-07"].answer.lower()
    assert "không bao giờ đồng nghĩa với quan hệ nhân quả" in q_by_id["QUANT-06"].answer.lower()

    for q in QUALITATIVE_QUESTIONS:
        assert _count_sentences(q.answer) >= 2, f"{q.qid} phải có ít nhất 2 câu hoàn chỉnh"
        assert len(q.example.strip()) > 20
        assert len(q.evidence_distinction.strip()) > 20
        assert len(q.citation_ids) >= 1
        for cid in q.citation_ids:
            assert cid in REFERENCE_BY_ID

    for q in QUANTITATIVE_QUESTIONS:
        assert _count_sentences(q.answer) >= 2, f"{q.qid} phải có ít nhất 2 câu hoàn chỉnh"
        assert len(q.latex_formula.strip()) >= 5
        assert len(q.variables_explanation) >= 2
        assert "src/" in q.module_link or "data/" in q.module_link
        assert len(q.evidence_note.strip()) > 20
        assert len(q.citation_ids) >= 1
        for cid in q.citation_ids:
            assert cid in REFERENCE_BY_ID


def test_data_source_numbers_match_verified_project_artifacts() -> None:
    st = inspect_platform_status()
    assert st.metadata_tracks_count == DATA_SOURCE_FACTS["total_cleantags_tracks"] == 55609
    assert st.license_entries_count == DATA_SOURCE_FACTS["total_license_records"] == 55701
    assert st.license_eligible_count == DATA_SOURCE_FACTS["eligible_license_records"] == 36728
    assert st.pilot_candidates_count == DATA_SOURCE_FACTS["pilot_candidates"] == 349
    assert st.local_audio_files_count == DATA_SOURCE_FACTS["extracted_audio_files"] == 0
    assert st.audio_status == "BLOCKED"
    assert st.trained_model_available is False
    assert st.spotify_allowed is False
    assert DATA_SOURCE_FACTS["real_audio_decoding"] is False
    assert DATA_SOURCE_FACTS["real_model_training"] is False

    meta = pd.read_parquet(REPO_ROOT / "data/metadata/metadata_catalog.parquet")
    assert len(meta) == 55609
    assert int(meta["artist_id"].nunique()) == DATA_SOURCE_FACTS["unique_artists"] == 3565
    assert int((meta["eligibility_decision"] == "ELIGIBLE").sum()) == DATA_SOURCE_FACTS["eligible_clean_tracks"] == 36664
    assert (
        DATA_SOURCE_FACTS["eligible_license_records"] - DATA_SOURCE_FACTS["eligible_clean_tracks"]
        == DATA_SOURCE_FACTS["clean_vs_license_diff"]
        == 64
    )

    pilot_csv = REPO_ROOT / "data/manifests/pilot_candidates_proposed.csv"
    if pilot_csv.is_file():
        pilot_df = pd.read_csv(pilot_csv)
        counts = pilot_df["split_name"].value_counts().to_dict()
        assert len(pilot_df) == 349
        assert counts["train"] == DATA_SOURCE_FACTS["pilot_train"] == 211
        assert counts["validation"] == DATA_SOURCE_FACTS["pilot_validation"] == 61
        assert counts["test"] == DATA_SOURCE_FACTS["pilot_test"] == 77


def test_pipeline_stages_references_and_anti_fabrication_guards() -> None:
    assert len(RESEARCH_PIPELINE_STAGES) == 10
    status_by_name = {s.name: s.status_code for s in RESEARCH_PIPELINE_STAGES}
    assert status_by_name["Audio Feature Extraction (khi có audio hợp lệ)"] == "blocked"
    assert status_by_name["Clustering / Classification"] == "blocked"
    assert status_by_name["Model Evaluation"] == "blocked"

    required_urls = {
        "https://github.com/MTG/mtg-jamendo-dataset",
        "https://www.upf.edu/web/mtg",
        "https://scikit-learn.org/stable/",
        "https://librosa.org/doc/latest/",
        "https://docs.streamlit.io/",
        "https://scikit-learn.org/stable/modules/decomposition.html",
        "https://scikit-learn.org/stable/modules/clustering.html#k-means",
    }
    present_urls = {r.url for r in REFERENCE_SOURCES}
    assert required_urls.issubset(present_urls)

    fig = research_pipeline_diagram(RESEARCH_PIPELINE_STAGES)
    assert len(fig.data) >= 3


def test_page_11_runs_independently_with_toc_filter_and_docs() -> None:
    at = AppTest.from_file(str(REPO_ROOT / "pages/11_Research_FAQ.py"), default_timeout=45)
    at.run()
    assert not at.exception

    all_text = " ".join(
        el.value
        for group in (at.markdown, at.success, at.error, at.info, at.warning, at.caption)
        for el in group
    )
    for expected in (
        "Phần A — Câu hỏi Định tính",
        "Phần B — Câu hỏi Định lượng",
        "Phần C — Nguồn Dữ liệu Nghiên cứu",
        "Phần D — Quy trình Nghiên cứu",
        "Phần E — Tài liệu Tham khảo",
        "36.728",
        "36.664",
        "64 track IDs",
        "không phải lỗi dữ liệu",
        "HTTP 403",
        "HTTP 404",
        "10.5281/zenodo.3826813",
        "AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS",
        "DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA",
        "211",
        "61",
        "77",
    ):
        assert expected in all_text, f"Thiếu nội dung bắt buộc trong Page 11: {expected}"

    # Không chứa tuyên bố giả mạo huấn luyện mô hình hay sử dụng Spotify làm nguồn dữ liệu
    assert "đã huấn luyện mô hình trên âm thanh MTG-Jamendo thật" not in all_text
    assert "trích xuất đặc trưng Spotify" not in all_text

    assert len(at.latex) == len(QUANTITATIVE_QUESTIONS)
    assert len(at.expander) >= len(QUALITATIVE_QUESTIONS) + len(QUANTITATIVE_QUESTIONS)

    # Kiểm thử tìm kiếm từ khóa trực tiếp trên giao diện
    search_box = next(t for t in at.text_input if t.key == "faq_search_input")
    search_box.set_value("MFCC").run()
    assert not at.exception
    filtered_labels = [e.label for e in at.expander]
    assert any("MFCC" in lbl for lbl in filtered_labels)

    # Kiểm tra tài liệu hướng dẫn và FAQ đồng bộ
    for doc_rel in ("README.md", "docs/USER_GUIDE.md", "docs/RESEARCH_METHODOLOGY.md", "docs/DATA_DICTIONARY.md", "docs/RESEARCH_FAQ.md"):
        doc_path = REPO_ROOT / doc_rel
        assert doc_path.is_file()
        doc_txt = doc_path.read_text(encoding="utf-8")
        assert "Research & FAQ" in doc_txt or "65" in doc_txt
