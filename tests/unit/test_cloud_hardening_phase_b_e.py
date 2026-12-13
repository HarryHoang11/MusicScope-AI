"""Tests for Streamlit Community Cloud deployment hardening (Phases B-E).

Covers:
1. Canonical GTZAN v2 POC model identity without silent fallback to legacy models.
2. Safe unpickle/sklearn-version mismatch handling on waveform inference and report status.
3. Cloud metadata-only dataset status augmentation when `data/backup/` is absent.
4. Zero render-time disk writes to `outputs/exports/` + optional secret status checks.
5. Multi-page Streamlit AppTest safety when `gtzan_v2` bundle is unavailable.
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest
import sklearn
from streamlit.testing.v1 import AppTest

from src import config
from src.classification import gtzan_v2_trainer
from src.services import analytics_service, backup_dataset_service


def test_canonical_poc_model_status_and_no_legacy_fallback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When gtzan_v2 is missing, get_backup_benchmark_report() must NOT fall back to legacy gtzan/."""
    legacy_dir = tmp_path / "models" / "experiments" / "gtzan"
    legacy_dir.mkdir(parents=True)
    (legacy_dir / "evaluation_report.json").write_text(
        json.dumps(
            {
                "dataset_id": "gtzan",
                "best_model": "LinearSVC_Calibrated",
                "runtime_versions": {"scikit-learn": sklearn.__version__},
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(backup_dataset_service, "PROJECT_ROOT", tmp_path)

    status = backup_dataset_service.get_canonical_poc_model_status("gtzan")
    assert status["canonical_model_id"] == "HybridSoftVoting_257d"
    assert status["policy_disposition"] == "INTERNAL_POC_ONLY"
    assert status["promoted_to_production"] is False
    assert status["report_available"] is False
    assert status["bundle_available"] is False
    assert status["available"] is False

    # Critical regression guard: default call must return None rather than legacy LinearSVC_Calibrated.
    assert backup_dataset_service.get_backup_benchmark_report("gtzan") is None


def test_canonical_poc_status_requires_bundle_and_compatible_sklearn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report alone without bundle OR mismatched sklearn minor version marks POC model unavailable."""
    v2_dir = tmp_path / "models" / "experiments" / "gtzan_v2"
    v2_dir.mkdir(parents=True)
    (v2_dir / "evaluation_report.json").write_text(
        json.dumps(
            {
                "dataset_id": "gtzan_v2",
                "best_model": "HybridSoftVoting_257d",
                "policy_disposition": "INTERNAL_POC_ONLY",
                "promoted_to_production": False,
            }
        ),
        encoding="utf-8",
    )
    (v2_dir / "model_provenance.json").write_text(
        json.dumps({"software_versions": {"scikit_learn": "1.9.1"}}),
        encoding="utf-8",
    )

    monkeypatch.setattr(backup_dataset_service, "PROJECT_ROOT", tmp_path)

    # 1. Report exists, bundle missing -> available=False and benchmark report suppressed on Cloud default path.
    st_no_bundle = backup_dataset_service.get_canonical_poc_model_status("gtzan")
    assert st_no_bundle["report_available"] is True
    assert st_no_bundle["bundle_available"] is False
    assert st_no_bundle["available"] is False
    assert backup_dataset_service.get_backup_benchmark_report("gtzan") is None

    # 2. Create dummy bundle, simulate runtime scikit-learn 1.10.0 mismatch -> sklearn_compatible=False.
    (v2_dir / "model_bundle.joblib").write_bytes(b"placeholder")
    monkeypatch.setattr(sklearn, "__version__", "1.10.0")
    st_mismatch = backup_dataset_service.get_canonical_poc_model_status("gtzan")
    assert st_mismatch["report_available"] is True
    assert st_mismatch["bundle_available"] is True
    assert st_mismatch["trained_scikit_learn"] == "1.9.1"
    assert st_mismatch["runtime_scikit_learn"] == "1.10.0"
    assert st_mismatch["sklearn_compatible"] is False
    assert st_mismatch["available"] is False


def test_waveform_poc_inference_handles_missing_bundle_and_unpickle_mismatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Waveform prediction must never crash on missing bundle or sklearn Tree __cinit__ TypeError."""
    y = 0.2 * np.sin(
        2.0 * np.pi * 440.0 * np.linspace(0.0, 2.0, 22050 * 2, endpoint=False, dtype=np.float32)
    )

    res_missing = gtzan_v2_trainer.predict_gtzan_v2_poc_from_waveform(y, 22050, bundle_dir=tmp_path)
    assert res_missing["available"] is False
    assert res_missing["best_model"] == "HybridSoftVoting_257d"
    assert res_missing["promoted_to_production"] is False
    assert "D:\\" not in res_missing["reason"]

    # Simulate bundle file present on disk but incompatible joblib/sklearn unpickling.
    (tmp_path / "model_bundle.joblib").write_bytes(b"corrupted-or-incompatible-pickle")

    def _raise_tree_cinit(_path: Path) -> object:
        raise TypeError("__cinit__() takes exactly 4 positional arguments (3 given)")

    monkeypatch.setattr(joblib, "load", _raise_tree_cinit)
    res_incompatible = gtzan_v2_trainer.predict_gtzan_v2_poc_from_waveform(
        y, 22050, bundle_dir=tmp_path
    )
    assert res_incompatible["available"] is False
    assert res_incompatible["best_model"] == "HybridSoftVoting_257d"
    assert res_incompatible["promoted_to_production"] is False
    assert "TypeError" in res_incompatible["reason"]


def test_dataset_status_bundle_augments_cloud_metadata_without_backup_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When data/backup/ is absent, committed migration/manifest metadata reports honest 0 WAV + METADATA_VERIFIED_AUDIO_MISSING."""
    mig_gtzan = tmp_path / "data" / "processed" / "migration" / "gtzan"
    mig_fma = tmp_path / "data" / "processed" / "migration" / "fma_small"
    mig_magna = tmp_path / "data" / "processed" / "migration" / "magnatagatune"
    manifests_dir = tmp_path / "data" / "manifests"
    for d in (mig_gtzan, mig_fma, mig_magna, manifests_dir):
        d.mkdir(parents=True, exist_ok=True)

    (mig_gtzan / "migration_manifest.json").write_text(
        json.dumps(
            {
                "migrated_at_utc": "2026-12-13T00:00:00Z",
                "reconciliation": {"discovered": 1000, "eligible": 984, "corrupt_failed": 1},
                "eligible_class_distribution": {f"genre_{i}": 98 for i in range(10)},
                "caveats": ["INTERNAL_POC_ONLY"],
            }
        ),
        encoding="utf-8",
    )
    (manifests_dir / "gtzan_manifest.json").write_text(
        json.dumps(
            {
                "corrupted_files": [
                    {
                        "path": "D:\\CSA\\MusicScope AI\\data\\backup\\gtzan\\genres\\jazz\\jazz.00054.wav",
                        "status": "FAIL_SOUNDFILE_DECODE",
                        "error": "Error opening 'D:\\\\CSA\\\\MusicScope AI\\\\data\\\\backup\\\\gtzan\\\\genres\\\\jazz\\\\jazz.00054.wav'",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    (mig_fma / "migration_manifest.json").write_text(
        json.dumps(
            {
                "migrated_at_utc": "2026-12-13T00:00:00Z",
                "reconciliation": {"discovered": 8000},
            }
        ),
        encoding="utf-8",
    )
    (mig_magna / "migration_manifest.json").write_text(
        json.dumps(
            {
                "migrated_at_utc": "2026-12-13T00:00:00Z",
                "reconciliation": {"discovered": 25863, "tagged_clips": 21642},
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(backup_dataset_service, "PROJECT_ROOT", tmp_path)

    # Mock raw adapter inspection as if data/backup/ does not exist on Streamlit Cloud.
    from src.data.adapters.dataset_registry import inspect_all_datasets

    empty_raw = inspect_all_datasets(
        verify_audio=False,
        custom_roots={
            "gtzan": tmp_path / "nonexistent_gtzan",
            "fma_small": tmp_path / "nonexistent_fma",
            "magnatagatune": tmp_path / "nonexistent_magna",
        },
    )
    monkeypatch.setattr(
        backup_dataset_service, "inspect_all_datasets", lambda verify_audio=False: empty_raw
    )

    bundle = backup_dataset_service.get_dataset_status_bundle()
    gtzan_man = bundle["manifests"]["gtzan"]
    fma_man = bundle["manifests"]["fma_small"]
    magna_man = bundle["manifests"]["magnatagatune"]

    assert gtzan_man.overall_status == "METADATA_VERIFIED_AUDIO_MISSING"
    assert gtzan_man.metadata_available is True
    assert gtzan_man.audio_available is False
    assert gtzan_man.audio_files_valid == 0
    assert gtzan_man.track_count_metadata == 1000
    assert gtzan_man.track_count_usable == 984
    assert all("D:\\" not in json.dumps(item) for item in gtzan_man.corrupted_files)

    assert fma_man.overall_status == "METADATA_VERIFIED_AUDIO_MISSING"
    assert fma_man.track_count_metadata == 8000
    assert fma_man.audio_available is False

    assert magna_man.overall_status == "METADATA_VERIFIED_AUDIO_MISSING"
    assert magna_man.track_count_metadata == 25863
    assert magna_man.audio_available is False

    caps = bundle["capabilities"]
    assert caps["gtzan"]["metadata_available"] is True
    assert caps["gtzan"]["audio_available"] is False
    assert caps["gtzan"]["model_available"] is False
    assert caps["gtzan"]["synthetic_records"] == 0


def test_build_csv_export_bytes_and_optional_secrets_do_not_write_repo_exports(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In-memory CSV helper creates 0 files in outputs/exports/ and optional secret checks never raise."""
    real_exports_dir = config.EXPORTS_DIR
    before_files = (
        {p.name: p.stat().st_mtime_ns for p in real_exports_dir.iterdir()}
        if real_exports_dir.exists()
        else {}
    )

    df = pd.DataFrame([{"track_id": "t1", "genre": "classical", "score": 0.91}])
    csv_bytes, prov = analytics_service.build_csv_export_bytes(
        df=df,
        export_stem="cloud_hardening_test_export",
        data_status="SYNTHETIC_DEMO",
        source_dataset="synthetic",
    )
    assert b"track_id,genre,score" in csv_bytes
    assert prov["configuration"]["row_count"] == 1
    assert prov["data_status"] == "SYNTHETIC_DEMO"

    after_files = (
        {p.name: p.stat().st_mtime_ns for p in real_exports_dir.iterdir()}
        if real_exports_dir.exists()
        else {}
    )
    assert before_files == after_files

    monkeypatch.delenv("MUSICSCOPE_TEST_OPTIONAL_KEY", raising=False)
    sec_unset = config.get_optional_secret_status("MUSICSCOPE_TEST_OPTIONAL_KEY")
    assert sec_unset["configured"] is False
    assert sec_unset["source"] == "none"

    monkeypatch.setenv("MUSICSCOPE_TEST_OPTIONAL_KEY", "dummy-value-never-returned")
    sec_env = config.get_optional_secret_status("MUSICSCOPE_TEST_OPTIONAL_KEY")
    assert sec_env["configured"] is True
    assert sec_env["source"] == "environment"
    assert "dummy-value-never-returned" not in json.dumps(sec_env)


@pytest.mark.parametrize(
    "page_rel",
    [
        "pages/01_Overview.py",
        "pages/08_Genre_Classification.py",
        "pages/09_Model_Evaluation.py",
        "pages/10_Audio_Analyzer.py",
        "pages/11_Research_FAQ.py",
    ],
)
def test_cloud_pages_render_safely_when_gtzan_v2_bundle_missing(
    page_rel: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Affected pages must render cleanly without exceptions or repo export writes when Cloud omits model_bundle.joblib."""
    unavailable_poc = {
        "dataset_id": "gtzan",
        "canonical_model_id": "HybridSoftVoting_257d",
        "policy_disposition": "INTERNAL_POC_ONLY",
        "promoted_to_production": False,
        "report_available": False,
        "bundle_available": False,
        "available": False,
        "sklearn_compatible": True,
        "trained_scikit_learn": "1.9.1",
        "runtime_scikit_learn": sklearn.__version__,
        "reason": "Simulated Cloud mode without gitignored model_bundle.joblib",
    }
    from dashboard.components import backup_datasets

    monkeypatch.setattr(
        backup_dataset_service,
        "get_canonical_poc_model_status",
        lambda dataset_id="gtzan", experiments_root=None: unavailable_poc,
    )
    monkeypatch.setattr(
        backup_dataset_service,
        "get_backup_benchmark_report",
        lambda dataset_id, experiments_root=None: None,
    )
    monkeypatch.setattr(
        backup_datasets,
        "get_canonical_poc_model_status",
        lambda dataset_id="gtzan", experiments_root=None: unavailable_poc,
    )
    monkeypatch.setattr(
        backup_datasets,
        "get_backup_benchmark_report",
        lambda dataset_id, experiments_root=None: None,
    )

    real_exports_dir = config.EXPORTS_DIR
    before_snapshot = (
        {p.name: p.stat().st_mtime_ns for p in real_exports_dir.iterdir()}
        if real_exports_dir.exists()
        else {}
    )

    at = AppTest.from_file(str(config.PROJECT_ROOT / page_rel))
    at.run(timeout=30)
    assert len(at.exception) == 0, f"{page_rel} raised on Cloud-mode render: {at.exception}"

    # Verify zero silent fallback to LinearSVC_Calibrated in rendered metrics/tables or non-disclaimer prose
    if page_rel in {"pages/08_Genre_Classification.py", "pages/09_Model_Evaluation.py"}:
        metric_and_df_text = "\n".join(
            [str(getattr(m, "value", "")) for m in list(at.metric) + list(at.success)]
            + [str(d.value) for d in list(at.dataframe) + list(at.table)]
        )
        assert "LinearSVC_Calibrated" not in metric_and_df_text
        for widget in list(at.markdown) + list(at.info) + list(at.warning):
            txt = getattr(widget, "value", "")
            if "LinearSVC_Calibrated" in txt:
                assert "không fallback" in txt

    after_snapshot = (
        {p.name: p.stat().st_mtime_ns for p in real_exports_dir.iterdir()}
        if real_exports_dir.exists()
        else {}
    )
    assert before_snapshot == after_snapshot
