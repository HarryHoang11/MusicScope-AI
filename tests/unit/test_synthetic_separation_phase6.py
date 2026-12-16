"""Phase 6 verification tests for strict separation between real research data and synthetic demonstration fixtures."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.classification.benchmark import run_dataset_benchmark
from src.classification.gtzan_v2_trainer import train_and_evaluate_gtzan_v2
from src.classification.multilabel import (
    save_verified_model_bundle,
    train_and_evaluate_multilabel_suite,
)
from src.config import PROJECT_ROOT as CFG_ROOT, SYNTHETIC_DIR
from src.data.canonical_schema_v2 import (
    assert_no_synthetic_records,
    inspect_schema_compatibility,
    validate_canonical_v2_dataframe,
)
from src.feature_extraction.extractor import FEATURE_NAMES
from src.feature_extraction.pipeline import (
    extract_and_cache_dataset_features,
    extract_v2_acoustic_cache,
)
from src.preprocessing.dataset_builder import load_or_create_synthetic_demo
from src.services.analytics_service import get_feature_dataset_for_page
from src.validation.multisource_splits import assign_post_dedup_splits


def _valid_gtzan_v2_row(idx: int = 1) -> dict:
    return {
        "track_id": f"gtzan::blues.{idx:05d}",
        "dataset_id": "gtzan",
        "dataset_track_id": f"blues.{idx:05d}",
        "artist_id": None,
        "album_id": None,
        "audio_path": f"genres/blues/blues.{idx:05d}.wav",
        "audio_sha256": f"{idx:064x}",
        "audio_size_bytes": 1_323_632,
        "duration_seconds": 30.013,
        "sample_rate": 22050,
        "channels": 1,
        "audio_status": "PASS",
        "primary_label": "blues",
        "labels": ["blues"],
        "label_source": "directory_name",
        "taxonomy_version": "gtzan_10_genres@v1",
        "label_mapping_version": "native_identity@v1",
        "source_dataset": "GTZAN Genre Collection (Backup Priority 2)",
        "dataset_version": "b28cc067ff6199bd826f5d1a6931458586d64acae7f44b2e882b7a97af057531",
        "source_record_id": f"genres/blues/blues.{idx:05d}.wav",
        "metadata_sha256": "4e49bf65b66263fc798e3d0114e9cb4933a8eed3edf26cf42ed3b65ffcb04d21",
        "license_id": "UNLICENSED_ACADEMIC_BENCHMARK",
        "license_status": "RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        "attribution_required": True,
        "commercial_use_allowed": False,
        "derivatives_allowed": False,
        "redistribution_allowed": False,
        "is_eligible": True,
        "exclusion_reason": None,
        "validation_status": "VALIDATED",
        "provenance_status": "PARTIAL_MISSING_ARTIST_ID",
    }


def test_synthetic_fixture_on_disk_is_isolated_and_labeled():
    synth_pq = SYNTHETIC_DIR / "synthetic_audio_features.parquet"
    assert synth_pq.is_file()
    df_synth = load_or_create_synthetic_demo()
    assert len(df_synth) == 240
    assert bool(df_synth["is_synthetic"].all())
    assert set(df_synth["data_origin"].unique()) == {"SYNTHETIC DATA — FOR UI/TESTING ONLY"}
    assert all(str(t).startswith("synth_track_") for t in df_synth["track_id"])

    compat = inspect_schema_compatibility(df_synth)
    assert compat.detected_schema == "SYNTHETIC_DEMO_FIXTURE"
    assert compat.is_synthetic is True
    assert compat.compatible_with_v2 is False
    assert compat.ready_for_v2_training is False


@pytest.mark.parametrize(
    "mutation",
    [
        {"dataset_id": "synthetic"},
        {"track_id": "synth_track_00001"},
        {"is_synthetic": True},
        {"IS_SYNTHETIC": np.bool_(True)},
        {"data_origin": "SYNTHETIC DATA — FOR UI/TESTING ONLY"},
        {"source_dataset": "SYNTHETIC demo corpus"},
    ],
)
def test_canonical_schema_and_guard_reject_every_synthetic_vector(mutation: dict):
    row = _valid_gtzan_v2_row(7)
    row.update(mutation)
    df = pd.DataFrame([row])

    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        assert_no_synthetic_records(df, context="unit_test")

    val_res = validate_canonical_v2_dataframe(
        df,
        task_type="single_label",
        validation_mode="training",
        allow_internal_poc=True,
        require_single_dataset=False,
    )
    assert not val_res.valid
    assert "SYNTHETIC_RECORD_REJECTED_AS_REAL" in val_res.summary_by_error_code


def test_feature_cache_splits_and_trainer_reject_synthetic_inputs(tmp_path: Path):
    df_synth = load_or_create_synthetic_demo().head(5).copy()

    # 1. Feature cache v2 / v1 refuse synthetic tables or dataset_id="synthetic"
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        extract_and_cache_dataset_features(
            dataset_id="synthetic",
            catalog_df=df_synth,
            cache_root=tmp_path / "cache_a",
        )
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        extract_and_cache_dataset_features(
            dataset_id="gtzan",
            catalog_df=df_synth,
            cache_root=tmp_path / "cache_b",
        )

    mig_dir = tmp_path / "mig"
    mig_dir.mkdir(parents=True, exist_ok=True)
    df_bad_mig = pd.DataFrame([{**_valid_gtzan_v2_row(1), "is_synthetic": True}])
    bad_mig_pq = mig_dir / "eligible_tracks.parquet"
    df_bad_mig.to_parquet(bad_mig_pq, index=False)

    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        extract_v2_acoustic_cache(
            dataset_id="gtzan",
            eligible_parquet=bad_mig_pq,
            source_root=tmp_path,
            cache_root=tmp_path / "cache_v2",
        )

    # 2. Split builder rejects synthetic records before any split assignment
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        assign_post_dedup_splits(df_bad_mig)

    # 3. GTZAN v2 trainer rejects synthetic contamination in ANY of the 3 persisted inputs
    spl_dir = tmp_path / "spl"
    cac_dir = tmp_path / "cac"
    spl_dir.mkdir(parents=True, exist_ok=True)
    cac_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([_valid_gtzan_v2_row(1)]).to_parquet(bad_mig_pq, index=False)
    pd.DataFrame([{"track_id": "synth_track_00001", "audio_sha256": f"{1:064x}", "split": "train"}]).to_parquet(
        spl_dir / "split_assignments.parquet", index=False
    )
    feat_row = {"track_id": "gtzan::blues.00001", "audio_sha256": f"{1:064x}", "extractor_fingerprint": "fp"}
    for fn in FEATURE_NAMES:
        feat_row[fn] = 0.0
    pd.DataFrame([feat_row]).to_parquet(cac_dir / "features.parquet", index=False)

    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        train_and_evaluate_gtzan_v2(
            migration_dir=mig_dir,
            split_dir=spl_dir,
            cache_dir=cac_dir,
            output_dir=tmp_path / "out_model",
            save_artifacts=False,
        )


def test_legacy_benchmark_and_multilabel_refuse_synthetic_by_default(tmp_path: Path):
    df_synth = load_or_create_synthetic_demo()

    with pytest.raises(RuntimeError, match="allow_synthetic=True"):
        run_dataset_benchmark(
            dataset_id="gtzan",
            df_features=df_synth,
            task_type="single_label",
            taxonomy_name="synthetic_demo",
            allow_synthetic=False,
            experiments_root=tmp_path / "exp",
            save_artifacts=False,
        )

    with pytest.raises(RuntimeError, match="allow_synthetic=True"):
        train_and_evaluate_multilabel_suite(
            df_synth,
            feature_cols=list(FEATURE_NAMES),
            allow_synthetic=False,
        )

    with pytest.raises(RuntimeError, match="synthetic model"):
        save_verified_model_bundle({"is_synthetic": True}, tmp_path / "forbidden.joblib")


_HAS_LIVE_GTZAN_V2 = (
    CFG_ROOT / "models" / "experiments" / "gtzan_v2" / "model_provenance.json"
).is_file() and (CFG_ROOT / "models" / "experiments" / "gtzan_v2" / "evaluation_report.json").is_file()


@pytest.mark.research_local
@pytest.mark.skipif(not _HAS_LIVE_GTZAN_V2, reason="Research-local gitignored gtzan_v2 provenance/evaluation JSONs absent in clean clone")
def test_live_gtzan_v2_artifacts_have_zero_synthetic_contamination():
    mig_df = pd.read_parquet(CFG_ROOT / "data" / "processed" / "migration" / "gtzan" / "eligible_tracks.parquet")
    spl_df = pd.read_parquet(CFG_ROOT / "data" / "processed" / "splits" / "gtzan_v2" / "split_assignments.parquet")
    feat_df = pd.read_parquet(CFG_ROOT / "data" / "processed" / "cache_v2" / "gtzan" / "acoustic" / "features.parquet")

    assert len(mig_df) == len(spl_df) == len(feat_df) == 984
    assert_no_synthetic_records(mig_df, context="live_gtzan_migration")
    assert_no_synthetic_records(spl_df, context="live_gtzan_splits")
    assert_no_synthetic_records(feat_df, context="live_gtzan_cache_v2")

    prov = json.loads((CFG_ROOT / "models" / "experiments" / "gtzan_v2" / "model_provenance.json").read_text(encoding="utf-8"))
    eval_rep = json.loads((CFG_ROOT / "models" / "experiments" / "gtzan_v2" / "evaluation_report.json").read_text(encoding="utf-8"))
    assert prov["synthetic_data_used"] is False
    assert prov["spotify_data_used"] is False
    assert prov["promoted_to_production"] is False
    assert eval_rep["verified_real_data"] is True
    assert eval_rep["policy_disposition"] == "INTERNAL_POC_ONLY"


def test_default_real_page_loader_never_returns_synthetic_silently():
    df_real, is_synth, _status_msg = get_feature_dataset_for_page(use_synthetic_preview=False)
    assert is_synth is False
    if df_real is not None:
        assert_no_synthetic_records(df_real, context="default_page_feature_loader")
    else:
        assert df_real is None

    df_demo, demo_flag, demo_msg = get_feature_dataset_for_page(use_synthetic_preview=True)
    assert df_demo is not None
    assert demo_flag is True
    assert "SYNTHETIC" in demo_msg.upper()
