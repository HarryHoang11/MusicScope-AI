"""Phase 13 Scientific Audit, Cross-Source Duplicate, Split Integrity & Readiness Tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.config import PROJECT_ROOT
from src.data.canonical_schema_v2 import (
    CANONICAL_SCHEMA_V2_COLUMNS,
    assert_no_synthetic_records,
    validate_canonical_v2_dataframe,
)
from src.validation.multisource_splits import verify_pairwise_split_integrity
from src.validation.phase13_scientific_audit import (
    FMA_518_EXPECTED_FAMILIES,
    audit_fma_518_precomputed_features,
    classify_duplicate_pair,
    evaluate_multisource_training_readiness,
    propose_multisource_group_splits,
    scan_all_pairwise_metadata_duplicates,
)


def _sha256_path(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def test_duplicate_classification_never_promotes_metadata_to_confirmed() -> None:
    """Metadata similarity without audio SHA-256 must never claim Confirmed duplicate."""
    pair_exact_dur = classify_duplicate_pair(
        {
            "track_id": "fma_small::000001",
            "dataset_id": "fma_small",
            "artist_norm": "josh woodward",
            "title_norm": "insomnia",
            "duration_seconds": 210.0,
            "audio_sha256": None,
            "split_assignment": "unassigned_audio_missing",
            "upstream_split": "training",
            "license_status": "ELIGIBLE_PERMISSIVE",
        },
        {
            "track_id": "mtg_jamendo::track_0078306",
            "dataset_id": "mtg_jamendo",
            "artist_norm": "josh woodward",
            "title_norm": "insomnia",
            "duration_seconds": 210.1,
            "audio_sha256": None,
            "split_assignment": "unassigned_audio_missing",
            "upstream_split": "validation",
            "license_status": "EXCLUDED_ND",
        },
    )
    assert pair_exact_dur["classification"] == "Likely duplicate"
    assert pair_exact_dur["audio_identity_proven"] is False
    assert pair_exact_dur["crosses_upstream_split"] is True
    assert pair_exact_dur["crosses_active_split"] is False
    assert pair_exact_dur["license_conflict"] is True
    assert pair_exact_dur["strictest_license_status"] == "EXCLUDED_ND"

    pair_mtt = classify_duplicate_pair(
        {
            "track_id": "fma_small::012521",
            "dataset_id": "fma_small",
            "artist_norm": "brad sucks",
            "title_norm": "never get out",
            "duration_seconds": 122.0,
            "audio_sha256": None,
        },
        {
            "track_id": "magnatagatune::36480",
            "dataset_id": "magnatagatune",
            "artist_norm": "brad sucks",
            "title_norm": "never get out",
            "duration_seconds": 29.0,
            "audio_sha256": None,
            "license_status": "RIGHTS_CONFLICT_HOLD",
        },
    )
    assert pair_mtt["classification"] == "Likely duplicate"
    assert pair_mtt["audio_identity_proven"] is False

    pair_uncertain = classify_duplicate_pair(
        {
            "track_id": "fma_small::075412",
            "dataset_id": "fma_small",
            "duration_seconds": 100.0,
            "audio_sha256": None,
        },
        {
            "track_id": "mtg_jamendo::track_0868271",
            "dataset_id": "mtg_jamendo",
            "duration_seconds": 109.5,
            "audio_sha256": None,
        },
    )
    assert pair_uncertain["classification"] == "Uncertain"

    pair_not_dup = classify_duplicate_pair(
        {
            "track_id": "fma_small::075751",
            "dataset_id": "fma_small",
            "duration_seconds": 66.0,
            "audio_sha256": None,
        },
        {
            "track_id": "mtg_jamendo::track_1138773",
            "dataset_id": "mtg_jamendo",
            "duration_seconds": 359.4,
            "audio_sha256": None,
        },
    )
    assert pair_not_dup["classification"] == "Not duplicate"

    same_sha = "a" * 64
    diff_sha = "b" * 64
    confirmed = classify_duplicate_pair(
        {"track_id": "a", "dataset_id": "fma_small", "audio_sha256": same_sha},
        {"track_id": "b", "dataset_id": "mtg_jamendo", "audio_sha256": same_sha},
    )
    assert confirmed["classification"] == "Confirmed duplicate"
    assert confirmed["audio_identity_proven"] is True

    disproved = classify_duplicate_pair(
        {"track_id": "a", "dataset_id": "fma_small", "audio_sha256": same_sha, "duration_seconds": 120.0},
        {"track_id": "b", "dataset_id": "mtg_jamendo", "audio_sha256": diff_sha, "duration_seconds": 120.0},
    )
    assert disproved["classification"] == "Not duplicate"
    assert disproved["audio_identity_proven"] is True


def test_pairwise_scanner_catches_all_internal_and_cross_source_pairs() -> None:
    """Scanner must catch intra-source and MTT<->MTG pairs without setdefault truncation."""
    records = pd.DataFrame(
        [
            {
                "track_id": "fma_small::000010",
                "dataset_id": "fma_small",
                "artist_name": "Shared Artist",
                "track_title": "Shared Song",
                "duration_seconds": 200.0,
                "upstream_split": "training",
                "license_status": "ELIGIBLE_PERMISSIVE",
            },
            {
                "track_id": "fma_small::000011",
                "dataset_id": "fma_small",
                "artist_name": "Shared Artist",
                "track_title": "Shared Song",
                "duration_seconds": 200.5,
                "upstream_split": "test",
                "license_status": "ELIGIBLE_PERMISSIVE",
            },
            {
                "track_id": "mtg_jamendo::track_1",
                "dataset_id": "mtg_jamendo",
                "artist_name": "shared artist ",
                "track_title": " shared  song",
                "duration_seconds": 201.0,
                "upstream_split": "validation",
                "license_status": "EXCLUDED_ND",
            },
            {
                "track_id": "magnatagatune::100",
                "dataset_id": "magnatagatune",
                "artist_name": "Williamson",
                "track_title": "Rubber",
                "duration_seconds": 29.0,
                "upstream_split": None,
                "license_status": "RIGHTS_CONFLICT_HOLD",
            },
            {
                "track_id": "mtg_jamendo::track_0124360",
                "dataset_id": "mtg_jamendo",
                "artist_name": "Williamson",
                "track_title": "Rubber",
                "duration_seconds": 251.7,
                "upstream_split": "test",
                "license_status": "ELIGIBLE_PERMISSIVE",
            },
        ]
    )
    all_pairs = scan_all_pairwise_metadata_duplicates(records, cross_source_only=False)
    # 3 choose 2 = 3 pairs on Shared Artist/Song + 1 MTT<->MTG pair = 4 total pairs
    assert len(all_pairs) == 4
    assert all((all_pairs["audio_identity_proven"] == False))  # noqa: E712
    cross_only = scan_all_pairwise_metadata_duplicates(records, cross_source_only=True)
    # Internal FMA<->FMA excluded -> 3 cross-source pairs remain (2 FMA<->MTG + 1 MTT<->MTG)
    assert len(cross_only) == 3
    assert any(set((r.dataset_a, r.dataset_b)) == {"magnatagatune", "mtg_jamendo"} for r in cross_only.itertuples())


def test_proposed_multisource_group_splits_blocks_artist_and_duplicate_leakage() -> None:
    """Connected-component splitter must co-locate linked artists, SHAs, and cross-source duplicates."""
    rows = []
    for i in range(18):
        rows.append(
            {
                "track_id": f"fma_small::{100 + i:06d}",
                "dataset_id": "fma_small",
                "artist_id": f"fma_artist_{i // 2}",  # 2 tracks per artist
                "artist_name": f"Artist {i}",
                "track_title": f"Song {i}",
                "duration_seconds": 180.0,
                "audio_sha256": f"{i + 1:064x}",
                "license_status": "ELIGIBLE_PERMISSIVE",
            }
        )
    # Add cross-source MTG twin matching fma_small::000100 without verified audio hash (Likely duplicate)
    rows.append(
        {
            "track_id": "mtg_jamendo::track_999999",
            "dataset_id": "mtg_jamendo",
            "artist_id": "mtg_artist_999",
            "artist_name": "Artist 0",
            "track_title": "Song 0",
            "duration_seconds": 180.5,
            "audio_sha256": None,
            "license_status": "ELIGIBLE_PERMISSIVE",
        }
    )
    # Also set audio_sha256=None on track 000100 to test pre-audio-hash cross-source co-location
    rows[0]["audio_sha256"] = None
    df_elig = pd.DataFrame(rows)
    dups = scan_all_pairwise_metadata_duplicates(df_elig, cross_source_only=True)
    assert len(dups) == 1
    assert dups.iloc[0]["classification"] == "Likely duplicate"
    assigned, info = propose_multisource_group_splits(df_elig, duplicate_pairs_df=dups, seed=42)
    assert info["post_split_duplicate_boundary_crossings"] == 0
    assert info["artist_disjoint_verified"] is True
    assert info["cross_source_edges_grouped"] == 1
    assert assigned.iloc[0] == assigned.iloc[-1]  # FMA twin and MTG twin placed in identical split

    # Verify zero same-dataset artist_id crossings across train/validation/test
    df_elig = df_elig.copy()
    df_elig["split"] = assigned
    for ds_id, ds_grp in df_elig.groupby("dataset_id"):
        splits_map = {sp: set(ds_grp.loc[ds_grp["split"] == sp, "artist_id"]) for sp in ("train", "validation", "test")}
        assert len(splits_map["train"] & splits_map["validation"]) == 0, ds_id
        assert len(splits_map["train"] & splits_map["test"]) == 0, ds_id
        assert len(splits_map["validation"] & splits_map["test"]) == 0, ds_id


def test_synthetic_isolation_and_readiness_fail_closed() -> None:
    """Synthetic markers must fail closed and missing audio must prevent READY verdict."""
    synth_df = pd.DataFrame([{"track_id": "synth_track_001", "dataset_id": "synthetic", "artist_name": "A", "track_title": "B"}])
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        scan_all_pairwise_metadata_duplicates(synth_df)
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        propose_multisource_group_splits(synth_df)
    with pytest.raises(RuntimeError, match="SYNTHETIC_CONTAMINATION_REJECTED"):
        evaluate_multisource_training_readiness(synth_df)

    # Check empty readiness fails closed to BLOCKED
    empty_df = pd.DataFrame(columns=list(CANONICAL_SCHEMA_V2_COLUMNS))
    empty_res = evaluate_multisource_training_readiness(empty_df)
    assert empty_res["verdict"] == "BLOCKED"
    assert empty_res["multi_source_training_ready"] is False


def test_real_unified_dataset_splits_fma518_and_gtzan_model_integrity() -> None:
    """Read-only Phase 13 verification against real on-disk unified artifacts and GTZAN v2 bundle."""
    unified_pq = PROJECT_ROOT / "data/processed/unified/canonical_dataset_v2.parquet"
    splits_pq = PROJECT_ROOT / "data/processed/unified/unified_split_assignments.parquet"
    pre_pq = PROJECT_ROOT / "data/processed/migration/fma_small/precomputed_features.parquet"
    model_path = PROJECT_ROOT / "models/experiments/gtzan_v2/model_bundle.joblib"
    zip_path = PROJECT_ROOT / "dist/MusicScope_AI_Complete.zip"

    if not (unified_pq.is_file() and splits_pq.is_file() and pre_pq.is_file()):
        pytest.skip("Phase 12 unified artifacts absent on disk")

    df_uni = pd.read_parquet(unified_pq)
    df_spl = pd.read_parquet(splits_pq)
    assert_no_synthetic_records(df_uni, context="phase13_test_real")

    assert df_uni.shape == (90472, 31)
    assert list(df_uni.columns) == list(CANONICAL_SCHEMA_V2_COLUMNS)
    assert int(df_uni["track_id"].duplicated().sum()) == 0
    assert df_uni["dataset_id"].value_counts().to_dict() == {
        "mtg_jamendo": 55609,
        "magnatagatune": 25863,
        "fma_small": 8000,
        "gtzan": 1000,
    }
    val_res = validate_canonical_v2_dataframe(
        df_uni,
        task_type="multi_label",
        validation_mode="catalog_audit",
        allow_internal_poc=True,
        allow_held_datasets=False,
        require_single_dataset=False,
    )
    assert val_res.valid is True
    assert val_res.error_count == 0
    assert val_res.warning_count == 4615

    # Split integrity on real unified_split_assignments.parquet
    assert len(df_spl) == 90472
    assert int(df_spl["track_id"].nunique()) == 90472
    assert df_spl["split_assignment"].value_counts().to_dict() == {
        "unassigned_audio_missing": 89472,
        "train": 688,
        "test": 148,
        "validation": 148,
        "excluded_rejected": 13,
        "excluded_quarantined": 3,
    }
    gtz_split = (
        df_uni[df_uni["dataset_id"] == "gtzan"][
            ["track_id", "dataset_id", "dataset_track_id", "artist_id", "audio_path", "audio_sha256", "primary_label"]
        ]
        .merge(df_spl[["track_id", "split_assignment"]], on="track_id", how="inner")
        .rename(columns={"split_assignment": "split"})
    )
    gtz_active = gtz_split[gtz_split["split"].isin(["train", "validation", "test"])].copy()
    integrity = verify_pairwise_split_integrity(gtz_active, artist_disjoint_verified=False)
    assert integrity["status"] == "PASS_TRACK_ONLY_NO_ARTIST_ID"
    assert integrity["split_sizes"] == {"train": 688, "validation": 148, "test": 148}

    # FMA 518 precomputed feature audit
    pre_df = pd.read_parquet(pre_pq)
    fma_canon = df_uni[df_uni["dataset_id"] == "fma_small"]
    fma_audit = audit_fma_518_precomputed_features(pre_df, canonical_fma_df=fma_canon)
    assert fma_audit["row_count"] == 8000
    assert fma_audit["feature_count"] == 518
    assert fma_audit["families"] == FMA_518_EXPECTED_FAMILIES
    assert fma_audit["nan_count"] == 0
    assert fma_audit["inf_count"] == 0
    assert fma_audit["zero_variance_cols"] == 0
    assert fma_audit["linkage_exact_to_canonical"] is True
    assert fma_audit["license_status_breakdown"] == {
        "ELIGIBLE_NC_SA": 3814,
        "EXCLUDED_ND": 2790,
        "ELIGIBLE_PERMISSIVE": 1374,
        "EXCLUDED_UNKNOWN_OR_OTHER": 22,
    }
    assert fma_audit["eligible_non_nd_metadata_rows"] == 5188
    assert fma_audit["usable_for_verified_audio_training"] is False
    assert fma_audit["interchangeable_with_musicscope_257d"] is False

    # Readiness gate fail-closed verification
    readiness = evaluate_multisource_training_readiness(df_uni, splits_df=df_spl, validation_result=val_res)
    assert readiness["verdict"] == "AUDIO_ACQUISITION_REQUIRED"
    assert readiness["multi_source_training_ready"] is False
    assert readiness["production_ready"] is False
    assert readiness["audio_verified_datasets"] == ["gtzan"]
    assert readiness["non_gtzan_verified_audio_records"] == 0

    # Protected baseline model & ZIP hashes intact
    if model_path.is_file():
        assert _sha256_path(model_path) == "061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67"
    if zip_path.is_file():
        assert _sha256_path(zip_path) == "f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d"


def test_real_cross_source_duplicate_audit_224_pairs_and_license_conflicts() -> None:
    """Verify full pairwise cross-source duplicate scan finds 174 Phase 12 + 50 missed overlaps."""
    unified_pq = PROJECT_ROOT / "data/processed/unified/canonical_dataset_v2.parquet"
    splits_pq = PROJECT_ROOT / "data/processed/unified/unified_split_assignments.parquet"
    fma_pq = PROJECT_ROOT / "data/processed/migration/fma/fma_full_metadata.parquet"
    mtt_pq = PROJECT_ROOT / "data/processed/migration/magnatagatune/clip_metadata_audit.parquet"
    mtg_pq = PROJECT_ROOT / "data/metadata/metadata_catalog.parquet"
    if not all(p.is_file() for p in (unified_pq, splits_pq, fma_pq, mtt_pq, mtg_pq)):
        pytest.skip("Required migration/metadata artifacts absent on disk")

    df_uni = pd.read_parquet(unified_pq, columns=["track_id", "dataset_id", "duration_seconds", "audio_sha256", "license_status"])
    df_spl = pd.read_parquet(splits_pq, columns=["track_id", "split_assignment", "upstream_split"])
    fma_full = pd.read_parquet(fma_pq, columns=["fma_track_id", "subset", "artist_name", "track_title"])
    fma_sm = fma_full[fma_full["subset"] == "small"].copy()
    fma_sm["track_id"] = fma_sm["fma_track_id"].map(lambda x: f"fma_small::{int(x):06d}")
    mtt_clip = pd.read_parquet(mtt_pq, columns=["track_id", "artist_name", "track_title"])
    mtg_cat = pd.read_parquet(mtg_pq, columns=["track_id", "artist_name", "track_title"])
    mtg_cat["track_id"] = mtg_cat["track_id"].map(lambda x: f"mtg_jamendo::{x}")
    meta_names = pd.concat([fma_sm[["track_id", "artist_name", "track_title"]], mtt_clip, mtg_cat], ignore_index=True)

    non_gtzan = (
        df_uni[df_uni["dataset_id"] != "gtzan"]
        .merge(df_spl, on="track_id", how="left")
        .merge(meta_names, on="track_id", how="left")
    )
    cross = scan_all_pairwise_metadata_duplicates(non_gtzan, cross_source_only=True)
    assert len(cross) == 224
    assert int((cross["audio_identity_proven"] == True).sum()) == 0  # noqa: E712
    assert int(cross["crosses_active_split"].sum()) == 0
    assert int(cross["crosses_upstream_split"].sum()) == 100
    assert int(cross["license_conflict"].sum()) == 83
    pair_counts = cross.apply(lambda r: " <-> ".join(sorted([r["dataset_a"], r["dataset_b"]])), axis=1).value_counts().to_dict()
    assert pair_counts == {
        "fma_small <-> mtg_jamendo": 172,
        "magnatagatune <-> mtg_jamendo": 49,
        "fma_small <-> magnatagatune": 3,
    }
    assert cross["classification"].value_counts().to_dict() == {
        "Likely duplicate": 206,
        "Uncertain": 10,
        "Not duplicate": 8,
    }
