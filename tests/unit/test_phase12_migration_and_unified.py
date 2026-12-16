"""Comprehensive tests for Phase 12 chunked FMA ingestion, non-GTZAN migrations, unified Canonical Schema v2, and edge cases."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import soundfile as sf
from streamlit.testing.v1 import AppTest

from src.data.atomic_io import atomic_write_parquet, sha256_file
from src.data.canonical_migration import migrate_gtzan_to_canonical_v2
from src.data.canonical_schema_v2 import (
    CANONICAL_SCHEMA_V2_COLUMNS,
    validate_canonical_v2_dataframe,
)
from src.data.fma_migration import (
    classify_fma_license,
    migrate_fma_metadata_chunked_v2,
    verify_fma_metadata_files,
)
from src.data.unified_canonical import (
    build_unified_canonical_dataset_v2,
    migrate_magnatagatune_catalog_v2,
    migrate_mtg_jamendo_catalog_v2,
)
from src.services.backup_dataset_service import get_unified_canonical_governance_summary


def _write_fma_fixture(
    meta_dir: Path,
    *,
    include_anomalies: bool = False,
    include_features: bool = True,
) -> None:
    meta_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [
            {"genre_id": 10, "#tracks": 10, "parent": 0, "title": "Pop", "top_level": 10},
            {"genre_id": 12, "#tracks": 10, "parent": 0, "title": "Rock", "top_level": 12},
            {"genre_id": 21, "#tracks": 10, "parent": 0, "title": "Hip-Hop", "top_level": 21},
        ]
    ).to_csv(meta_dir / "genres.csv", index=False)

    raw_rows = [
        {
            "track_id": 2,
            "album_id": 1,
            "artist_id": 101,
            "artist_name": "Shared Artist",
            "track_title": "Shared Song",
            "track_duration": "03:00",
            "license_parent_id": 5.0,
            "license_title": "Attribution",
            "license_url": "http://creativecommons.org/licenses/by/4.0/",
            "tags": "[]",
            "track_genres": "[]",
            "track_date_created": "2010-01-01",
        },
        {
            "track_id": 3,
            "album_id": 1,
            "artist_id": 102,
            "artist_name": "Artist Two",
            "track_title": "NC Track",
            "track_duration": "02:30",
            "license_parent_id": 5.0,
            "license_title": "Attribution-NonCommercial-ShareAlike 3.0 International",
            "license_url": "",
            "tags": "[]",
            "track_genres": "[]",
            "track_date_created": "2011-01-01",
        },
        {
            "track_id": 5,
            "album_id": 2,
            "artist_id": 103,
            "artist_name": "Artist Three",
            "track_title": "ND Track",
            "track_duration": "04:00",
            "license_parent_id": 6.0,
            "license_title": "Attribution-NonCommercial-NoDerivatives 4.0",
            "license_url": "",
            "tags": "[]",
            "track_genres": "[]",
            "track_date_created": "2012-01-01",
        },
        {
            "track_id": 10,
            "album_id": 3,
            "artist_id": 104,
            "artist_name": "Artist Four",
            "track_title": "Missing Lic Track",
            "track_duration": "01:45",
            "license_parent_id": np.nan,
            "license_title": np.nan,
            "license_url": "",
            "tags": "[]",
            "track_genres": "[]",
            "track_date_created": "2013-01-01",
        },
        {
            "track_id": 999,  # Raw-only excluded track absent from tracks.csv
            "album_id": 9,
            "artist_id": 199,
            "artist_name": "Raw Only Artist",
            "track_title": "Raw Only",
            "track_duration": "01:00",
            "license_parent_id": np.nan,
            "license_title": "FMA-Limited: Download Only",
            "license_url": "",
            "tags": "[]",
            "track_genres": "[]",
            "track_date_created": "2014-01-01",
        },
    ]
    if include_anomalies:
        raw_rows.append(dict(raw_rows[0]))  # Duplicate track_id=2 in raw_tracks
    pd.DataFrame(raw_rows).to_csv(meta_dir / "raw_tracks.csv", index=False)

    # Write FMA 3-row MultiIndex tracks.csv format
    tr_cols = [
        ("album", "id"),
        ("album", "date_released"),
        ("artist", "id"),
        ("artist", "name"),
        ("set", "split"),
        ("set", "subset"),
        ("track", "date_created"),
        ("track", "duration"),
        ("track", "genre_top"),
        ("track", "genres"),
        ("track", "genres_all"),
        ("track", "license"),
        ("track", "tags"),
        ("track", "title"),
    ]
    tr_data = [
        (2, 1, "2010-05-01", 101, "Shared Artist", "training", "small", "2010-01-01", 180, "Pop", "[10]", "[10]", "Attribution", "[]", "Shared Song"),
        (3, 1, "2011-05-01", 102, "Artist Two", "validation", "small", "2011-01-01", 150, "Rock", "[12]", "[12]", "Attribution-NonCommercial-ShareAlike 3.0 International", "[]", "NC Track"),
        (5, 2, "2012-05-01", 103, "Artist Three", "test", "small", "2012-01-01", 240, "Hip-Hop", "[21]", "[21]", "Attribution-NonCommercial-NoDerivatives 4.0", "[]", "ND Track"),
        (10, 3, "2013-05-01", 104, "Artist Four", "training", "medium", "2013-01-01", -5 if include_anomalies else 105, "Pop" if not include_anomalies else "Rock", "[10]", "[10]", "Art Libre" if not include_anomalies else np.nan, "[]", "Cond Track"),
    ]
    if include_anomalies:
        # Inject duplicate track_id=3 and artist_id mismatch on duplicate test
        tr_data.append((3, 1, "2011-05-01", 999, "Dup Artist", "validation", "small", "2011-01-01", 150, "Rock", "[12]", "[12]", "Attribution", "[]", "Dup Track"))
    lines = [
        "," + ",".join(c[0] for c in tr_cols),
        "," + ",".join(c[1] for c in tr_cols),
        "track_id" + "," * len(tr_cols),
    ]
    for r in tr_data:
        vals = ["" if (isinstance(v, float) and np.isnan(v)) else str(v) for v in r]
        lines.append(",".join(f'"{v}"' if "," in v else v for v in vals))
    (meta_dir / "tracks.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if include_features:
        f_cols = [("mfcc", "mean", "01"), ("mfcc", "mean", "02"), ("rmse", "std", "01")]
        flines = [
            "feature," + ",".join(c[0] for c in f_cols),
            "statistics," + ",".join(c[1] for c in f_cols),
            "number," + ",".join(c[2] for c in f_cols),
            "track_id" + "," * len(f_cols),
            "2,1.1,2.2,0.5",
            "3,1.2,2.3,0.6",
            "5,1.3,2.4,0.7",
            "10,1.4,2.5,0.8",
        ]
        if include_anomalies:
            flines.append("3,9.9,9.9,9.9")
        (meta_dir / "features.csv").write_text("\n".join(flines) + "\n", encoding="utf-8")


def test_fma_chunked_migration_licenses_anomalies_and_idempotency(tmp_path: Path) -> None:
    fma_root = tmp_path / "fma"
    meta_dir = fma_root / "metadata" / "fma_metadata"
    _write_fma_fixture(meta_dir, include_anomalies=True, include_features=True)
    out_full = tmp_path / "out_full"
    out_small = tmp_path / "out_small"

    manifest = migrate_fma_metadata_chunked_v2(
        root_dir=fma_root,
        output_dir=out_full,
        small_output_dir=out_small,
        tracks_chunksize=2,
        features_chunksize=2,
        require_features=True,
        extract_small_features=True,
    )
    rec = manifest["reconciliation"]
    assert rec["raw_tracks_rows_read"] == 6
    assert rec["raw_tracks_duplicate_ids"] == 1
    assert rec["tracks_csv_rows_read"] == 5
    assert rec["tracks_csv_unique_ids"] == 4
    assert rec["tracks_csv_duplicate_ids"] == 1
    assert rec["raw_only_excluded_count"] == 1
    assert rec["quality_checks"]["invalid_duration_count"] == 1
    assert rec["quality_checks"]["missing_license_count"] == 1
    assert rec["quality_checks"]["conflicting_genre_labels_count"] == 1
    assert manifest["audio_discovery"]["audio_status"] == "AUDIO_NOT_AVAILABLE"
    assert manifest["features_audit"]["rows_read"] == 5
    assert manifest["features_audit"]["duplicate_track_ids"] == 1
    assert manifest["features_audit"]["small_features_matched"] == 3

    df_small = pd.read_parquet(out_small / "canonical_tracks.parquet")
    assert list(df_small.columns) == list(CANONICAL_SCHEMA_V2_COLUMNS)
    assert len(df_small) == 3
    assert (~df_small["is_eligible"]).all()
    assert (df_small["audio_status"] == "MISSING").all()

    df_feat = pd.read_parquet(out_small / "precomputed_features.parquet")
    assert len(df_feat) == 3

    # Verify idempotent repeat migration keeps exact counts & SHA-256 of canonical parquet
    sha_before = sha256_file(out_small / "canonical_tracks.parquet")
    manifest2 = migrate_fma_metadata_chunked_v2(
        root_dir=fma_root,
        output_dir=out_full,
        small_output_dir=out_small,
        tracks_chunksize=2,
        features_chunksize=2,
    )
    assert sha256_file(out_small / "canonical_tracks.parquet") == sha_before
    assert manifest2["reconciliation"] == manifest["reconciliation"]


def test_fma_license_buckets_cover_all_policy_categories() -> None:
    assert classify_fma_license("Attribution")["policy_bucket"] == "clearly_eligible"
    assert classify_fma_license("CC0 1.0 Universal")["policy_bucket"] == "clearly_eligible"
    assert classify_fma_license("Attribution-NonCommercial-ShareAlike 3.0 International")["policy_bucket"] == "non_commercial_only"
    assert classify_fma_license("Creative Commons Attribution-NonCommercial-NoDerivatives 4.0")["policy_bucket"] == "no_derivatives"
    assert classify_fma_license("Art Libre")["policy_bucket"] == "conditionally_eligible"
    assert classify_fma_license(None)["policy_bucket"] == "missing"
    assert classify_fma_license("FMA-Limited: Download Only")["policy_bucket"] == "unknown"


def test_fma_edge_cases_empty_corrupt_missing_columns_and_interrupted_atomic(tmp_path: Path) -> None:
    # Empty CSV fails closed
    empty_root = tmp_path / "empty_fma"
    em_dir = empty_root / "metadata" / "fma_metadata"
    em_dir.mkdir(parents=True, exist_ok=True)
    (em_dir / "raw_tracks.csv").write_bytes(b"")
    (em_dir / "tracks.csv").write_bytes(b"a,b\n")
    with pytest.raises(ValueError, match="empty"):
        migrate_fma_metadata_chunked_v2(root_dir=empty_root, require_features=False)

    # Missing required columns fails closed
    miss_root = tmp_path / "miss_cols"
    mc_dir = miss_root / "metadata" / "fma_metadata"
    mc_dir.mkdir(parents=True, exist_ok=True)
    (mc_dir / "raw_tracks.csv").write_text("track_id,artist_id\n1,2\n", encoding="utf-8")
    (mc_dir / "tracks.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing required columns"):
        migrate_fma_metadata_chunked_v2(root_dir=miss_root, require_features=False)

    # Corrupted 1-line tracks.csv fails closed on MultiIndex parse
    bad_root = tmp_path / "bad_tr"
    bd_dir = bad_root / "metadata" / "fma_metadata"
    bd_dir.mkdir(parents=True, exist_ok=True)
    (bd_dir / "raw_tracks.csv").write_text("track_id,artist_id,license_title\n1,2,Attribution\n", encoding="utf-8")
    (bd_dir / "tracks.csv").write_text("single_col\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Failed parsing FMA tracks.csv MultiIndex header"):
        migrate_fma_metadata_chunked_v2(root_dir=bad_root, require_features=False)

    # Valid 3-row MultiIndex missing required columns fails closed
    (bd_dir / "tracks.csv").write_text(",album,artist\n,id,id\ntrack_id,,\n1,10,20\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing required MultiIndex columns"):
        migrate_fma_metadata_chunked_v2(root_dir=bad_root, require_features=False)

    # Interrupted atomic write leaves prior parquet untouched
    target_pq = tmp_path / "atomic_test.parquet"
    atomic_write_parquet(pd.DataFrame([{"x": 1}]), target_pq)
    old_sha = sha256_file(target_pq)
    with pytest.raises(RuntimeError, match="simulated crash"):
        with pytest.MonkeyPatch.context() as mp:
            def _boom(*_args, **_kwargs):
                raise RuntimeError("simulated crash")
            mp.setattr(pd.DataFrame, "to_parquet", _boom)
            atomic_write_parquet(pd.DataFrame([{"x": 999}]), target_pq)
    assert sha256_file(target_pq) == old_sha


def test_unified_canonical_pipeline_cross_source_overlap_and_synthetic_rejection(tmp_path: Path) -> None:
    mig_root = tmp_path / "mig"
    # 1. GTZAN fixture (2 valid WAVs + 1 corrupt)
    gtz_src = tmp_path / "gtz_src"
    sr = 22050
    t = np.linspace(0, 1.5, int(sr * 1.5), endpoint=False, dtype=np.float32)
    for g, f in (("blues", 220.0), ("rock", 440.0)):
        d = gtz_src / "genres" / g
        d.mkdir(parents=True, exist_ok=True)
        sf.write(d / f"{g}.00000.wav", 0.2 * np.sin(2 * np.pi * f * t), sr)
    (gtz_src / "genres" / "rock" / "rock.00001.wav").write_bytes(b"bad")
    migrate_gtzan_to_canonical_v2(root_dir=gtz_src, output_dir=mig_root / "gtzan", dataset_version_override="v_test")

    # 2. FMA fixture
    fma_src = tmp_path / "fma_src"
    _write_fma_fixture(fma_src / "metadata" / "fma_metadata", include_anomalies=False, include_features=False)
    migrate_fma_metadata_chunked_v2(
        root_dir=fma_src,
        output_dir=mig_root / "fma",
        small_output_dir=mig_root / "fma_small",
        require_features=False,
    )

    # 3. MagnaTagATune fixture (preserve artist_id=None, never fabricate from name; shared artist+title overlap!)
    mtt_src = tmp_path / "mtt_src" / "metadata"
    mtt_src.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [
            {"clip_id": 100, "mp3_path": "0/a.mp3", "artist": "Shared Artist", "title": "Shared Song", "segmentStart": 0, "segmentEnd": 29},
            {"clip_id": 101, "mp3_path": "0/b.mp3", "artist": "MTT Only", "title": "Untagged", "segmentStart": 0, "segmentEnd": 29},
        ]
    ).to_csv(mtt_src / "clip_info_final.csv", sep="\t", index=False)
    pd.DataFrame(
        [
            {"clip_id": 100, "guitar": 1, "rock": 0, "mp3_path": "0/a.mp3"},
            {"clip_id": 101, "guitar": 0, "rock": 0, "mp3_path": "0/b.mp3"},
        ]
    ).to_csv(mtt_src / "annotations_final.csv", sep="\t", index=False)
    mtt_res = migrate_magnatagatune_catalog_v2(root_dir=tmp_path / "mtt_src", output_dir=mig_root / "magnatagatune")
    assert mtt_res["reconciliation"]["empty_label_clips"] == 1
    df_mtt = pd.read_parquet(mig_root / "magnatagatune" / "canonical_tracks.parquet")
    assert df_mtt["artist_id"].isna().all()

    # 4. MTG-Jamendo fixture
    mtg_cat = tmp_path / "metadata_catalog.parquet"
    pd.DataFrame(
        [
            {
                "track_id": "track_1",
                "artist_id": "art_1",
                "album_id": "alb_1",
                "duration_seconds": 120.0,
                "genre_tags": "rock|pop",
                "license_category": "CC BY-SA",
                "split": "train",
                "artist_name": "Shared Artist",
                "track_title": "Shared Song",
            },
            {
                "track_id": "track_2",
                "artist_id": "art_2",
                "album_id": "alb_2",
                "duration_seconds": 90.0,
                "genre_tags": "",
                "license_category": "Other",
                "split": "test",
                "artist_name": "MTG Only",
                "track_title": "No Genre",
            },
        ]
    ).to_parquet(mtg_cat, index=False)
    mtg_res = migrate_mtg_jamendo_catalog_v2(catalog_path=mtg_cat, output_dir=mig_root / "mtg_jamendo")
    assert mtg_res["reconciliation"]["empty_genre_tracks"] == 1

    # Build Unified Dataset v2
    uni_out = tmp_path / "unified"
    uni_man = build_unified_canonical_dataset_v2(
        migration_root=mig_root,
        splits_root=tmp_path / "splits",
        mtg_catalog_path=mtg_cat,
        output_dir=uni_out,
    )
    assert uni_man["total_canonical_records"] == 3 + 3 + 2 + 2
    assert uni_man["eligible_poc_audio_records"] == 2
    assert uni_man["multi_dataset_training_ready"] is False
    assert uni_man["synthetic_data_included"] is False

    qual = json.loads((uni_out / "migration_quality_report.json").read_text(encoding="utf-8"))
    assert qual["cross_source_artist_title_overlap_candidates"] == 2  # shared in MTT + MTG

    df_uni = pd.read_parquet(uni_out / "canonical_dataset_v2.parquet")
    val_uni = validate_canonical_v2_dataframe(
        df_uni,
        task_type="multi_label",
        validation_mode="catalog_audit",
        allow_internal_poc=True,
        require_single_dataset=False,
    )
    assert val_uni.valid is True and val_uni.error_count == 0

    # Synthetic record injection must fail closed
    df_syn = df_uni.iloc[[0]].copy()
    df_syn["track_id"] = "synthetic::001"
    df_syn["dataset_track_id"] = "001"
    df_syn["dataset_id"] = "synthetic"
    syn_res = validate_canonical_v2_dataframe(
        df_syn,
        task_type="multi_label",
        validation_mode="catalog_audit",
        require_single_dataset=False,
    )
    assert not syn_res.valid


def test_real_unified_governance_summary_and_ui_pages() -> None:
    uni = get_unified_canonical_governance_summary()
    assert uni is not None
    assert uni["dataset_manifest"]["total_canonical_records"] == 90472
    assert uni["dataset_manifest"]["eligible_poc_audio_records"] == 984
    assert uni["dataset_manifest"]["multi_dataset_training_ready"] is False

    repo_root = Path(__file__).resolve().parents[2]
    at02 = AppTest.from_file(str(repo_root / "pages" / "02_Dataset_Explorer.py"), default_timeout=60).run()
    assert not at02.exception
    assert any("Canonical Schema v2" in c.value for c in at02.caption) or any("Canonical Schema v2" in e.label for e in at02.expander)

    at01 = AppTest.from_file(str(repo_root / "pages" / "01_Overview.py"), default_timeout=60).run()
    assert not at01.exception
    assert any("Canonical Schema v2" in e.label for e in at01.expander)
