"""Verification tests for Unified Canonical Pipeline migration, reconciliation, and Global UI Cleanup."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.components.status import make_error_id, sanitize_user_message
from src.classification.gtzan_v2_trainer import predict_gtzan_v2_poc_from_waveform
from src.classification.multilabel import train_and_evaluate_multilabel_suite
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import UI_STATUS_CATALOG, get_ui_status_meta
from src.services.analytics_service import get_feature_dataset_for_page
from src.services.backup_dataset_service import get_canonical_poc_model_status
from src.services.unified_data_service import (
    TIER_1_PRODUCTION_BLOCKED,
    TIER_2_INTERNAL_POC_ONLY,
    TIER_3_SYNTHETIC,
    UnifiedPipelineUnavailableError,
    audit_gtzan_v2_feature_schema_compatibility,
    compute_dataset_reconciliation_table,
    evaluate_tier1_activation_readiness,
    get_unified_dataset_registry,
    load_unified_canonical_catalog,
    load_unified_mtg_catalog_view,
    load_unified_real_feature_catalog,
    verify_idempotent_unified_reconciliation,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

ALL_16_ROUTES: tuple[str, ...] = (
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
)


def test_unified_pipeline_guards_and_reconciliation_table(tmp_path: Path) -> None:
    """Verify 5-dataset reconciliation table, strict non-fallback guards, and zero synthetic overlap."""
    with pytest.raises(UnifiedPipelineUnavailableError, match="silent fallback"):
        load_unified_canonical_catalog(project_root=tmp_path, allow_legacy_fallback=False)

    with pytest.raises(UnifiedPipelineUnavailableError):
        load_unified_mtg_catalog_view(project_root=tmp_path, allow_legacy_fallback=False)

    rec = compute_dataset_reconciliation_table()
    assert list(rec["dataset_id"]) == ["gtzan", "fma_small", "mtg_jamendo", "magnatagatune", "synthetic"]
    assert int(rec["nan_count"].sum()) == 0
    assert int(rec["inf_count"].sum()) == 0
    assert bool(rec["id_consistency_ok"].all())

    by_ds = {r["dataset_id"]: r for r in rec.to_dict(orient="records")}
    assert by_ds["gtzan"]["total_metadata"] == 1000
    assert by_ds["gtzan"]["features_valid"] == 984
    assert by_ds["gtzan"]["status_code"] == "INTERNAL_POC_ONLY"
    assert by_ds["fma_small"]["total_metadata"] == 8000
    assert by_ds["fma_small"]["audio_valid"] == 0
    assert by_ds["fma_small"]["features_valid"] == 8000
    assert by_ds["fma_small"]["eligible_for_training"] == 0
    assert by_ds["mtg_jamendo"]["total_metadata"] == 55609
    assert by_ds["mtg_jamendo"]["audio_valid"] == 0
    assert by_ds["magnatagatune"]["total_metadata"] == 25863
    assert by_ds["magnatagatune"]["license_verified"] == 0
    assert by_ds["synthetic"]["eligible_for_training"] == 0

    ver = verify_idempotent_unified_reconciliation()
    assert ver["unified_total_records"] == 90472
    assert ver["unified_unique_track_ids"] == 90472
    assert ver["splits_exact_alignment"] is True
    assert ver["synthetic_overlap_count"] == 0
    assert ver["synthetic_isolated"] is True
    assert ver["multi_dataset_training_ready"] is False

    gtz_df, gtz_prov = load_unified_real_feature_catalog("gtzan")
    assert len(gtz_df) == 984
    assert gtz_prov["policy_disposition"] == "INTERNAL_POC_ONLY"
    assert gtz_prov["promoted_to_production"] is False


def test_no_legacy_readers_or_raw_json_debug_calls_in_ui_and_services() -> None:
    """Confirm static elimination of st.json(), st.exception(), raw {exc}, and direct legacy dataset reads."""
    ui_files = [REPO_ROOT / "app.py"] + sorted((REPO_ROOT / "pages").glob("*.py")) + sorted((REPO_ROOT / "dashboard").rglob("*.py"))
    for p in ui_files:
        text = p.read_text(encoding="utf-8")
        lines = text.splitlines()
        # Allow docstring mention in status.py:render_provenance_summary
        code_lines = [line for line in lines if '"""' not in line and not line.strip().startswith("#")]
        joined_code = "\n".join(code_lines)
        assert "st.json(" not in joined_code, f"Raw st.json() found in {p}"
        assert "st.exception(" not in joined_code, f"Raw st.exception() found in {p}"
        assert "st.code(" not in joined_code, f"Raw st.code() found in {p}"
        assert "load_metadata_catalog" not in joined_code, f"Legacy load_metadata_catalog found in {p}"
        assert "music_features.parquet" not in joined_code, f"Legacy music_features.parquet found in {p}"

    for svc_rel in (
        "src/services/analytics_service.py",
        "src/services/linear_regression_service.py",
        "src/services/research_report_generator.py",
    ):
        svc_txt = (REPO_ROOT / svc_rel).read_text(encoding="utf-8")
        assert "load_metadata_catalog" not in svc_txt
        assert "music_features.parquet" not in svc_txt


def test_standardized_11_status_mapping_and_error_sanitizer() -> None:
    """Validate all 11 status codes in VI & EN and confirm path/secret/traceback stripping."""
    required_codes = (
        "AVAILABLE",
        "INTERNAL_POC_ONLY",
        "METADATA_ONLY",
        "AUDIO_MISSING",
        "EXTRACTION_PENDING",
        "BLOCKED_BY_LICENSE",
        "VALIDATION_FAILED",
        "NOT_TRAINED",
        "NOT_AVAILABLE",
        "SYNTHETIC_ONLY",
        "PARTIALLY_RESOLVED",
    )
    assert set(required_codes) == set(UI_STATUS_CATALOG.keys())
    for code in required_codes:
        vi_meta = get_ui_status_meta(code, lang="vi")
        en_meta = get_ui_status_meta(code, lang="en")
        assert vi_meta["canonical_code"] == code
        assert vi_meta["label"]
        assert en_meta["label"]

    noisy = (
        r"File error at D:\CSA\MusicScope AI\secret\token.json "
        "with key AIzaSyD1234567890abcdef and sk-testsecret123456 "
        "Traceback (most recent call last): File \"foo.py\", line 1"
    )
    cleaned = sanitize_user_message(noisy)
    assert "D:\\CSA" not in cleaned
    assert "AIzaSy" not in cleaned
    assert "sk-testsecret" not in cleaned
    assert "Traceback (most recent call last)" not in cleaned
    assert make_error_id("ctx", "msg").startswith("MS-")


@pytest.mark.parametrize("route_rel", ALL_16_ROUTES)
def test_all_16_routes_clean_ui_no_tracebacks_or_secret_leaks(route_rel: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Run all 16 Streamlit routes and assert clean rendering without tracebacks, Windows paths, or raw dumps."""
    monkeypatch.setattr("src.services.analytics_service.EXPORTS_DIR", tmp_path)
    at = AppTest.from_file(str(REPO_ROOT / route_rel), default_timeout=90)
    at.run()
    assert not at.exception, f"Route {route_rel} crashed: {at.exception}"
    assert len(at.json) == 0, f"Route {route_rel} still emitted raw st.json()"

    all_widgets = (
        list(at.markdown)
        + list(at.info)
        + list(at.warning)
        + list(at.error)
        + list(at.success)
        + list(at.caption)
    )
    combined = "\n".join(str(getattr(w, "value", "")) for w in all_widgets)
    assert "Traceback (most recent call last)" not in combined
    assert "D:\\CSA\\" not in combined
    assert "C:\\Users\\" not in combined
    assert "REAL AUDIO FEATURES NOT AVAILABLE" not in combined
    assert "DEPENDENCY_UNAVAILABLE" not in combined


def test_page_15_regression_error_handling_and_clean_provenance() -> None:
    """Confirm Page 15 sanitizes regression errors cleanly and renders structured provenance without st.json."""
    at = AppTest.from_file(str(REPO_ROOT / "pages/15_Linear_Regression.py"), default_timeout=60)
    at.run()
    assert not at.exception
    assert len(at.json) == 0

    # Switch Page 15 language to EN and verify clean UI continuity
    lang_radio = next(r for r in at.radio if r.key == "lr_lang")
    lang_radio.set_value("en").run()
    assert not at.exception
    assert len(at.json) == 0
    md_text = "\n".join(m.value for m in at.markdown)
    assert "Provenance & Reproducibility Summary" in md_text


def test_user_error_logs_server_side_and_masks_raw_path_in_ui(caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    """Confirm render_user_error logs server-side exception details while hiding raw paths/tracebacks from UI."""
    from dashboard.components import status as st_mod

    captured_alerts: list[str] = []
    monkeypatch.setattr(st_mod.st, "error", lambda msg, **_kw: captured_alerts.append(str(msg)))

    with caplog.at_level("ERROR", logger="musicscope.ui"):
        err_id = st_mod.render_user_error(
            "Không thể đọc dữ liệu",
            r"Lỗi tại C:\Users\Admin\secret.parquet với token AIzaSy1234567890",
            exc=RuntimeError(r"Failure opening D:\CSA\MusicScope AI\private\key.json"),
            context_tag="unit_test",
        )

    assert err_id.startswith("MS-")
    assert len(captured_alerts) == 1
    assert "C:\\Users\\Admin" not in captured_alerts[0]
    assert "AIzaSy" not in captured_alerts[0]
    assert err_id in captured_alerts[0]
    assert any("private\\key.json" in rec.message for rec in caplog.records)


def test_three_tier_unified_registry_and_tier1_blockers() -> None:
    """Verify Three-Tier architecture metadata across all 5 sources and strict non-activation of Tier 1."""
    reg = get_unified_dataset_registry()
    assert len(reg) == 5
    by_id = {r["dataset_id"]: r for r in reg}

    required_keys = {
        "dataset_id",
        "dataset_tier",
        "dataset_version",
        "schema_version",
        "provenance",
        "license_status",
        "audio_availability",
        "feature_extraction_status",
        "training_eligibility",
        "model_compatibility",
    }
    for row in reg:
        assert required_keys.issubset(row.keys())

    for tid in ("mtg_jamendo", "fma_small", "magnatagatune"):
        assert by_id[tid]["dataset_tier"] == TIER_1_PRODUCTION_BLOCKED
        assert by_id[tid]["training_eligibility"].startswith("BLOCKED_")
        act = evaluate_tier1_activation_readiness(tid)
        assert act["ready_for_activation"] is False
        assert "AUDIO_FILES_MISSING_ON_DISK" in act["blockers"]

    assert evaluate_tier1_activation_readiness("magnatagatune")["license_verified_count"] == 0
    assert by_id["gtzan"]["dataset_tier"] == TIER_2_INTERNAL_POC_ONLY
    assert by_id["gtzan"]["provenance"]["verified_split_sizes"] == {"train": 688, "validation": 148, "test": 148}
    assert by_id["synthetic"]["dataset_tier"] == TIER_3_SYNTHETIC
    assert by_id["synthetic"]["is_synthetic"] is True
    assert by_id["synthetic"]["provenance"]["is_synthetic"] is True


def test_gtzan_257d_schema_parity_page10_disclosure_and_missing_bundle(tmp_path: Path) -> None:
    """Verify 257D training vs inference schema, exact 984 split counts, and MODEL_NOT_PACKAGED status."""
    spl_df = pd.read_parquet(REPO_ROOT / "data" / "processed" / "splits" / "gtzan_v2" / "split_assignments.parquet")
    assert len(spl_df) == 984
    assert spl_df["split"].value_counts().to_dict() == {"train": 688, "validation": 148, "test": 148}

    audit = audit_gtzan_v2_feature_schema_compatibility()
    assert audit["dataset_tier"] == TIER_2_INTERNAL_POC_ONLY
    assert audit["policy_disposition"] == "INTERNAL_POC_ONLY"
    assert audit["page_10_dsp_feature_count"] == 65
    assert audit["mel_summary_feature_count"] == 192
    assert audit["total_hybrid_model_dims"] == 257
    assert audit["training_tabular_order_exact"] is True
    assert audit["cache_v2_65f_exact"] is True
    assert audit["training_inference_parity"] is True

    missing_poc = get_canonical_poc_model_status("gtzan", experiments_root=tmp_path)
    assert missing_poc["available"] is False
    assert missing_poc["bundle_available"] is False
    assert missing_poc["model_status_code"] == "MODEL_NOT_PACKAGED"
    assert missing_poc["policy_disposition"] == "INTERNAL_POC_ONLY"

    pred_missing = predict_gtzan_v2_poc_from_waveform(
        np.ones(22050 * 2, dtype=np.float32),
        22050,
        bundle_dir=tmp_path / "gtzan_v2",
    )
    assert pred_missing["available"] is False
    assert pred_missing["model_status_code"] == "MODEL_NOT_PACKAGED"
    assert pred_missing["policy_disposition"] == "INTERNAL_POC_ONLY"

    at10 = AppTest.from_file(str(REPO_ROOT / "pages/10_Audio_Analyzer.py"), default_timeout=60)
    at10.run()
    at10.button[0].click()
    at10.run()
    assert not at10.exception
    cap_txt = "\n".join(c.value for c in at10.caption)
    assert "65" in cap_txt and "192" in cap_txt and "257" in cap_txt


def test_tier3_synthetic_isolation_service_and_multilabel_training(monkeypatch: pytest.MonkeyPatch) -> None:
    """Confirm Tier 3 synthetic records stay flagged, isolated on default loads, and blocked in real/mixed training."""
    from types import SimpleNamespace

    syn_df = pd.read_parquet(REPO_ROOT / "data" / "synthetic" / "synthetic_audio_features.parquet")
    assert len(syn_df) == 240
    assert "is_synthetic" in syn_df.columns
    assert bool(syn_df["is_synthetic"].all()) is True

    real_df, is_synth_flag, _ = get_feature_dataset_for_page(use_synthetic_preview=False)
    assert real_df is None
    assert is_synth_flag is False

    # Pure synthetic without allow_synthetic=True must be rejected
    with pytest.raises(RuntimeError, match="allow_synthetic=True"):
        train_and_evaluate_multilabel_suite(syn_df, feature_cols=list(FEATURE_NAMES), allow_synthetic=False)

    # Mixed real + synthetic batch must be rejected even if allow_synthetic=True
    mixed_df = syn_df.head(20).copy()
    mixed_df.loc[mixed_df.index[:10], "is_synthetic"] = False
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        train_and_evaluate_multilabel_suite(mixed_df, feature_cols=list(FEATURE_NAMES), allow_synthetic=True)

    # Even if real audio gate is open, masked synthetic records (is_synthetic=False) must still be rejected
    monkeypatch.setattr("src.classification.multilabel.inspect_platform_status", lambda: SimpleNamespace(audio_status="VERIFIED"))
    masked_synth = syn_df.head(20).copy()
    masked_synth["is_synthetic"] = False
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        train_and_evaluate_multilabel_suite(masked_synth, feature_cols=list(FEATURE_NAMES), allow_synthetic=False)
