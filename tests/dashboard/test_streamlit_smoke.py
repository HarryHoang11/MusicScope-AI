"""Streamlit AppTest smoke tests across app.py and all 16 dashboard pages."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ALL_SCRIPTS = [
    "app.py",
    "pages/01_Overview.py",
    "pages/02_Dataset_Explorer.py",
    "pages/03_Audio_Features.py",
    "pages/04_Statistical_Analysis.py",
    "pages/05_Correlation_Analysis.py",
    "pages/06_KMeans_Clustering.py",
    "pages/07_PCA_Analysis.py",
    "pages/08_Genre_Classification.py",
    "pages/09_Model_Evaluation.py",
    "pages/10_Audio_Analyzer.py",
    "pages/11_Research_FAQ.py",
    "pages/12_Listener_Trends.py",
    "pages/13_Music_Similarity.py",
    "pages/14_Research_Reports.py",
    "pages/15_Linear_Regression.py",
]


REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("script_path", ALL_SCRIPTS)
def test_streamlit_page_renders_without_exceptions(script_path: str) -> None:
    target = REPO_ROOT / script_path
    assert target.is_file()
    at = AppTest.from_file(str(target), default_timeout=40)
    at.run()
    assert not at.exception, f"Unhandled Streamlit exception in {script_path}: {at.exception}"


def test_page_09_shows_model_blocked_banner_by_default() -> None:
    at = AppTest.from_file(str(REPO_ROOT / "pages/09_Model_Evaluation.py"), default_timeout=40)
    at.run()
    assert not at.exception
    error_texts = " ".join(err.value for err in at.error)
    assert "MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN" in error_texts
    assert "CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ" in error_texts
    assert "THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN" in error_texts


def test_page_06_synthetic_toggle_renders_kmeans_without_error() -> None:
    at = AppTest.from_file(str(REPO_ROOT / "pages/06_KMeans_Clustering.py"), default_timeout=45)
    at.run()
    assert not at.exception
    toggle = next(t for t in at.toggle if t.key == "synth_toggle_06_kmeans")
    toggle.set_value(True).run()
    assert not at.exception
    md_text = " ".join(m.value for m in at.markdown)
    assert "DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA)" in md_text
    assert "Chỉ số Silhouette" in md_text


def test_page_08_and_09_synthetic_flow_and_page_10_ephemeral_dsp() -> None:
    at8 = AppTest.from_file(str(REPO_ROOT / "pages/08_Genre_Classification.py"), default_timeout=45)
    at8.run()
    next(t for t in at8.toggle if t.key == "synth_toggle_08_cls").set_value(True).run()
    assert not at8.exception
    assert "SYNTHETIC" in " ".join(w.value for w in at8.warning)

    at9 = AppTest.from_file(str(REPO_ROOT / "pages/09_Model_Evaluation.py"), default_timeout=45)
    at9.run()
    next(t for t in at9.toggle if t.key == "eval_synth_toggle").set_value(True).run()
    assert not at9.exception
    assert "THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN" in " ".join(e.value for e in at9.error)

    at10 = AppTest.from_file(str(REPO_ROOT / "pages/10_Audio_Analyzer.py"), default_timeout=45)
    at10.run()
    assert not at10.exception
    btn = next(b for b in at10.button if "Sóng hài Kiểm thử" in b.label)
    btn.click().run()
    assert not at10.exception


def test_phase7_upgraded_pages_04_and_05_interactive_controls() -> None:
    at4 = AppTest.from_file(str(REPO_ROOT / "pages/04_Statistical_Analysis.py"), default_timeout=45)
    at4.run()
    next(t for t in at4.toggle if t.key == "synth_toggle_04_stats").set_value(True).run()
    assert not at4.exception
    ht_sb = next(s for s in at4.selectbox if s.key == "stat_ht_choice")
    ht_sb.set_value("welch_anova").run()
    assert not at4.exception
    md4 = " ".join(m.value for m in at4.markdown)
    assert "Khoảng tin cậy" in md4 and "Trạm Kiểm định Giả thuyết" in md4

    at5 = AppTest.from_file(str(REPO_ROOT / "pages/05_Correlation_Analysis.py"), default_timeout=45)
    at5.run()
    next(t for t in at5.toggle if t.key == "synth_toggle_05_corr").set_value(True).run()
    assert not at5.exception
    rad5 = next(r for r in at5.radio)
    rad5.set_value("kendall").run()
    assert not at5.exception
    md5 = " ".join(m.value for m in at5.markdown)
    assert "Partial Correlation" in md5
