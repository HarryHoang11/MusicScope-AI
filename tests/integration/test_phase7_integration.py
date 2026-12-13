"""Phase 7 integration and UI smoke tests for MusicScope AI GTZAN v2 integration."""

from __future__ import annotations

import io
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
from src.feature_extraction.extractor import extract_features_from_file
from src.services.analytics_service import analyze_uploaded_audio_bytes
from src.services.backup_dataset_service import (
    get_backup_benchmark_report,
    get_backup_feature_status_map,
    get_v2_pipeline_governance_summary,
    load_failed_tracks_log,
    load_real_cached_features,
)


_HAS_GTZAN_V2_MODEL = (
    PROJECT_ROOT / "models" / "experiments" / "gtzan_v2" / "model_bundle.joblib"
).is_file() and (PROJECT_ROOT / "models" / "experiments" / "gtzan_v2" / "evaluation_report.json").is_file()
_HAS_GTZAN_WAVS = (PROJECT_ROOT / "data" / "backup" / "gtzan" / "genres" / "blues" / "blues.00001.wav").is_file()


@pytest.mark.research_local
@pytest.mark.skipif(not _HAS_GTZAN_V2_MODEL, reason="Research-local GTZAN v2 bundle excluded in minimal clean Cloud clone")
def test_backup_service_prefers_schema_v2_cache_and_model_while_preserving_custom_roots(tmp_path: Path):
    status_map = get_backup_feature_status_map()
    gtzan_cache = status_map["gtzan"]
    assert gtzan_cache["cache_available"] is True
    assert gtzan_cache["extracted_count"] == 984
    assert gtzan_cache["failed_count"] == 0
    assert gtzan_cache.get("schema_v2_acoustic_cache") is True

    # Read-only visualization join gives 984 rows with primary_label + split without mutating cache_v2 parquet
    df_feat = load_real_cached_features("gtzan")
    assert df_feat is not None
    assert len(df_feat) == 984
    assert {"primary_label", "split"}.issubset(df_feat.columns)
    assert set(df_feat["split"].unique()) == {"train", "validation", "test"}

    raw_cache_cols = set(
        pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "cache_v2" / "gtzan" / "acoustic" / "features.parquet").columns
    )
    assert "primary_label" not in raw_cache_cols
    assert "split" not in raw_cache_cols

    # Quarantined track disclosure surfaced via failed-tracks log helper
    df_fail = load_failed_tracks_log("gtzan")
    assert any("jazz.00054" in str(v) for v in df_fail["track_id"].tolist())

    # Benchmark report resolves gtzan_v2 by default with full provenance & CIs
    rep = get_backup_benchmark_report("gtzan")
    assert rep is not None
    assert rep["best_model"] == "HybridSoftVoting_257d"
    assert rep["policy_disposition"] == "INTERNAL_POC_ONLY"
    assert rep["promoted_to_production"] is False
    assert "provenance_v2" in rep and "error_analysis_v2" in rep
    assert "cross_taxonomy_caveat" in rep

    gov = get_v2_pipeline_governance_summary("gtzan")
    assert gov["migration_manifest"] is not None
    assert gov["migration_manifest"]["reconciliation"]["eligible"] == 984
    assert gov["split_manifest"] is not None
    assert gov["split_manifest"]["layer_2_near_duplicate_scan"]["cross_split_candidate_pairs"] == 6
    assert gov["model_provenance"] is not None

    # Custom roots still preserve untouched fallback behavior
    assert get_backup_benchmark_report("gtzan", experiments_root=tmp_path) is None
    assert get_backup_feature_status_map(cache_root=tmp_path)["gtzan"]["cache_available"] is False


@pytest.mark.research_local
@pytest.mark.skipif(
    not (_HAS_GTZAN_V2_MODEL and _HAS_GTZAN_WAVS),
    reason="Research-local GTZAN WAV audio & gitignored gtzan_v2 bundle absent in clean clone",
)
def test_real_test_waveform_and_uploaded_bytes_experimental_poc_inference():
    # Pick a real clean test-split GTZAN track (guaranteed unseen in training!)
    df_elig = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "migration" / "gtzan" / "eligible_tracks.parquet")
    df_spl = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "splits" / "gtzan_v2" / "split_assignments.parquet")
    merged = df_elig.merge(df_spl[["track_id", "split"]], on="track_id", how="inner")
    sample_row = merged[(merged["split"] == "test") & (merged["primary_label"] == "classical")].iloc[0]
    wav_path = PROJECT_ROOT / "data" / "backup" / "gtzan" / str(sample_row["audio_path"])
    assert wav_path.is_file()

    ext = extract_features_from_file(wav_path)
    pred = predict_gtzan_v2_poc_from_waveform(ext["waveform"], ext["sample_rate_hz"], ext["features"])
    assert pred["available"] is True
    assert pred["dataset_id"] == "gtzan"
    assert pred["policy_disposition"] == "INTERNAL_POC_ONLY"
    assert pred["promoted_to_production"] is False
    assert pred["best_model"] == "HybridSoftVoting_257d"
    assert pred["feature_input"] == "hybrid_257d"
    assert len(pred["top_probabilities"]) == 10
    assert pred["predicted_genre"] == "classical"

    # Also test analyze_uploaded_audio_bytes service preserving MTG blocked banner alongside POC output
    out = analyze_uploaded_audio_bytes(wav_path.read_bytes(), wav_path.name)
    assert out["classification_available"] is False
    assert "MTG-Jamendo" in out["classification_notice"]
    assert out["experimental_poc_prediction"]["available"] is True
    assert "INTERNAL POC ONLY" in out["experimental_poc_prediction"]["experimental_disclaimer"]


@pytest.mark.research_local
@pytest.mark.skipif(not _HAS_GTZAN_V2_MODEL, reason="Research-local GTZAN v2 bundle excluded in minimal clean Cloud clone")
def test_streamlit_pages_03_08_09_10_render_v2_and_preserve_safety_gates(tmp_path: Path, monkeypatch):
    monkeypatch.setattr("src.services.analytics_service.EXPORTS_DIR", tmp_path)

    for pg in (
        "pages/01_Overview.py",
        "pages/03_Audio_Features.py",
        "pages/08_Genre_Classification.py",
        "pages/09_Model_Evaluation.py",
        "pages/10_Audio_Analyzer.py",
    ):
        app = AppTest.from_file(str(PROJECT_ROOT / pg), default_timeout=90)
        app.run()
        assert not app.exception, f"{pg} raised exception: {app.exception}"

    # Verify Page 09 preserves MTG-Jamendo production blocked banner AND shows HybridSoftVoting_257d GTZAN v2 results
    app09 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "09_Model_Evaluation.py"), default_timeout=90)
    app09.run()
    assert any("MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN" in e.value for e in app09.error)
    assert any("HybridSoftVoting_257d" in s.value for s in app09.success)

    # Verify Page 08 shows Schema v2 CV/Bootstrap/Split caveats cleanly (non-zero reconciliation & Layer-2 count)
    app08 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "08_Genre_Classification.py"), default_timeout=90)
    app08.run()
    assert any("HybridSoftVoting_257d" in s.value for s in app08.success)
    assert any("PASS_TRACK_ONLY_NO_ARTIST_ID" in c.value and "6" in c.value for c in app08.caption)

    # Verify Page 10 synthetic test button triggers both DSP extraction and EXPERIMENTAL POC badge cleanly without polluting real exports
    app10 = AppTest.from_file(str(PROJECT_ROOT / "pages" / "10_Audio_Analyzer.py"), default_timeout=90)
    app10.run()
    app10.button[0].click()
    app10.run()
    assert not app10.exception
    assert any("MÔ HÌNH PHÂN LOẠI CHƯA KHẢ DỤNG" in w.value for w in app10.warning)
    assert any("SYNTHETIC" in w.value for w in app10.warning)
    assert any("INTERNAL POC ONLY" in m.value for m in app10.markdown)
