"""Phase 9 end-to-end acceptance tests covering real vs synthetic separation, evaluation KPI fidelity, and Audio Analyzer safety paths."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.classification.gtzan_v2_trainer import predict_gtzan_v2_poc_from_waveform
from src.services.analytics_service import analyze_uploaded_audio_bytes
from src.services.backup_dataset_service import get_backup_benchmark_report

_HAS_GTZAN_V2_MODEL = (
    PROJECT_ROOT / "models" / "experiments" / "gtzan_v2" / "model_bundle.joblib"
).is_file() and (PROJECT_ROOT / "models" / "experiments" / "gtzan_v2" / "evaluation_report.json").is_file()
_HAS_GTZAN_WAVS = (PROJECT_ROOT / "data" / "backup" / "gtzan" / "genres" / "blues" / "blues.00001.wav").is_file()


@pytest.mark.research_local
@pytest.mark.skipif(not _HAS_GTZAN_V2_MODEL, reason="Research-local GTZAN v2 bundle excluded in clean Cloud clone")
def test_phase9_evaluation_dashboard_exact_metrics_and_confusion_matrix_match_canonical(tmp_path: Path):
    eval_path = PROJECT_ROOT / "models" / "experiments" / "gtzan_v2" / "evaluation_report.json"
    err_path = PROJECT_ROOT / "models" / "experiments" / "gtzan_v2" / "error_analysis.json"
    canonical = json.loads(eval_path.read_text(encoding="utf-8"))
    err_json = json.loads(err_path.read_text(encoding="utf-8"))

    best = canonical["models"][canonical["best_model"]]
    agg = best["test_aggregate"]
    cm = np.asarray(best["confusion_matrix"], dtype=int)
    assert round(float(agg["accuracy"]), 4) == 0.7703
    assert round(float(agg["balanced_accuracy"]), 4) == 0.7705
    assert round(float(agg["macro_f1"]), 4) == 0.7660
    assert round(float(agg["weighted_f1"]), 4) == 0.7659
    assert round(float(agg["map"]), 4) == 0.8265
    assert int(cm.sum()) == 148 == int(err_json["test_total"])
    assert int(np.trace(cm)) == 114 == int(err_json["test_correct"])
    assert best["class_names"] == canonical["class_names"]

    # Verify Page 09 renders exact 4-decimal metrics, CIs, test count 114/148, and MTG blocked gate
    at09 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "09_Model_Evaluation.py"), default_timeout=120)
    at09.run()
    assert not at09.exception
    assert any("MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN" in e.value for e in at09.error)
    assert any("REAL DATA — GTZAN — INTERNAL_POC_ONLY" in s.value for s in at09.success)
    rendered_md = "\n".join(m.value for m in at09.markdown)
    for token in ("0.7703", "0.7705", "0.7660", "0.7659", "0.8265", "0.7740 ± 0.0444", "0.7745 ± 0.0445", "114/148", "0.7027", "0.8378", "REAL DATA — GTZAN — INTERNAL POC ONLY"):
        assert token in rendered_md, f"Expected evaluation metric/label token {token!r} missing from Page 09 UI"
    per_cls_dfs = [df.value for df in at09.dataframe if {"label", "precision", "recall", "f1"}.issubset(df.value.columns)]
    assert len(per_cls_dfs) == 1
    assert list(per_cls_dfs[0]["label"]) == canonical["class_names"]

    # Missing evaluation report state returns explicit None cleanly without fabrication
    assert get_backup_benchmark_report("gtzan", experiments_root=tmp_path) is None


def test_phase9_real_vs_synthetic_ui_separation_across_pages(tmp_path: Path, monkeypatch):
    monkeypatch.setattr("src.services.analytics_service.EXPORTS_DIR", tmp_path)

    at01 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "01_Overview.py"), default_timeout=120)
    at01.run()
    assert not at01.exception
    assert any("984" in c.value and "INTERNAL_POC_ONLY" in c.value for c in at01.caption)

    at03 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "03_Audio_Features.py"), default_timeout=120)
    at03.run()
    assert not at03.exception
    assert any("REAL DATA — GTZAN — INTERNAL POC ONLY" in s.value for s in at03.success)

    if _HAS_GTZAN_V2_MODEL:
        at08 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "08_Genre_Classification.py"), default_timeout=120)
        at08.run()
        assert not at08.exception
        assert any("SYNTHETIC" not in s.value for s in at08.success)
        # Toggling synthetic preview displays explicit SYNTHETIC warning banner
        at08.toggle[0].set_value(True)
        at08.run()
        assert not at08.exception
        assert any("SYNTHETIC" in w.value or "MÔ PHỎNG" in w.value for w in at08.warning)

    at12 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "12_Listener_Trends.py"), default_timeout=120)
    at12.run()
    assert not at12.exception
    assert any("INSUFFICIENT REAL LISTENER DATA" in e.value for e in at12.error)
    at12.toggle[0].set_value(True)
    at12.run()
    assert not at12.exception
    rendered12 = "\n".join(m.value for m in at12.markdown)
    assert "SYNTHETIC DATA" in rendered12

    # Verify Home (app.py) includes 9-step presentation guide & explicit 3-tier separation
    at_home = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=120)
    at_home.run()
    assert not at_home.exception
    home_md = "\n".join(m.value for m in at_home.markdown)
    assert "INTERNAL_POC_ONLY" in home_md and "BLOCKED" in home_md and "HybridSoftVoting_257d" in home_md

    # Verify Page 11 disambiguates MTG-Jamendo production blocked status vs GTZAN INTERNAL_POC_ONLY
    at11 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "11_Research_FAQ.py"), default_timeout=120)
    at11.run()
    assert not at11.exception
    assert any("INTERNAL_POC_ONLY" in m.value and "models/trained/" in m.value for m in at11.markdown)


def test_phase9_audio_analyzer_valid_and_failure_paths(tmp_path: Path, monkeypatch):
    # 0. Valid real local GTZAN WAV input end-to-end flow (only when research-local WAV + v2 bundle exist)
    real_wav = PROJECT_ROOT / "data" / "backup" / "gtzan" / "genres" / "blues" / "blues.00001.wav"
    if _HAS_GTZAN_WAVS and _HAS_GTZAN_V2_MODEL:
        assert real_wav.is_file()
        real_out = analyze_uploaded_audio_bytes(real_wav.read_bytes(), real_wav.name)
        assert real_out["classification_available"] is False
        assert real_out["experimental_poc_prediction"]["available"] is True
        assert real_out["experimental_poc_prediction"]["predicted_genre"] == "blues"
        assert real_out["experimental_poc_prediction"]["policy_disposition"] == "INTERNAL_POC_ONLY"

    # 1. Unsupported extension
    with pytest.raises(ValueError, match="Unsupported audio format"):
        analyze_uploaded_audio_bytes(b"plain text", "invalid.txt")

    # 2. Empty bytes
    with pytest.raises(ValueError, match="empty"):
        analyze_uploaded_audio_bytes(b"", "empty.wav")

    # 3. Corrupt WAV
    with pytest.raises(ValueError, match="FAIL_SOUNDFILE_DECODE"):
        analyze_uploaded_audio_bytes(b"RIFF\x00\x00\x00\x00WAVEbad", "corrupt.wav")

    # 4. Audio shorter than supported min duration (0.4s < 1.0s)
    short_buf = io.BytesIO()
    sf.write(short_buf, np.sin(np.linspace(0.0, 200.0, int(22050 * 0.4))).astype(np.float32), 22050, format="WAV")
    with pytest.raises(ValueError, match="FAIL_TRUNCATED"):
        analyze_uploaded_audio_bytes(short_buf.getvalue(), "short.wav")

    # 5. Zero-sample-rate & missing-feature inference guards
    with pytest.raises(ValueError, match="Sample rate must be positive"):
        predict_gtzan_v2_poc_from_waveform(np.ones(22050, dtype=np.float32), 0)
    with pytest.raises(ValueError, match="Missing required audio features"):
        predict_gtzan_v2_poc_from_waveform(np.ones(22050, dtype=np.float32), 22050, {"tempo_bpm": 120.0})
    bad_wave = np.ones(22050, dtype=np.float32)
    bad_wave[5] = np.nan
    with pytest.raises(ValueError, match="NaN or Inf"):
        predict_gtzan_v2_poc_from_waveform(bad_wave, 22050)

    # 6. Missing model bundle returns safe unavailable status (no synthetic fallback)
    missing_res = predict_gtzan_v2_poc_from_waveform(
        np.ones(22050 * 2, dtype=np.float32), 22050, bundle_dir=tmp_path / "missing_model"
    )
    assert missing_res["available"] is False
    assert missing_res["policy_disposition"] == "INTERNAL_POC_ONLY"

    # 7. Missing extractor dependency simulated inside Page 10 displays clean st.error without uncaught crash
    def _broken_extractor(*_args, **_kwargs):
        raise RuntimeError("Missing feature extractor dependency: simulated_librosa_unavailable")

    monkeypatch.setattr("src.services.analytics_service.extract_features_from_file", _broken_extractor)
    monkeypatch.setattr("src.services.analytics_service.EXPORTS_DIR", tmp_path)
    at10 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "10_Audio_Analyzer.py"), default_timeout=120)
    at10.run()
    at10.button[0].click()
    at10.run()
    assert not at10.exception
    assert any("thất bại" in e.value and "Missing feature extractor dependency" in e.value for e in at10.error)
