"""Leakage and split-integrity tests for official MTG-Jamendo splits."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.classification.benchmark import run_dataset_benchmark
from src.classification.multilabel import train_and_evaluate_multilabel_suite
from src.clustering.kmeans_pipeline import fit_kmeans_clustering, run_kmeans_k_sweep
from src.data.canonical_schema_v2 import NEW_FORBIDDEN_MODEL_COLUMNS_V2
from src.dimensionality_reduction.pca_pipeline import compare_kmeans_before_after_pca, fit_pca_analysis
from src.feature_extraction.extractor import FEATURE_NAMES
from src.preprocessing.dataset_builder import (
    ALLOWED_MODEL_FEATURE_COLUMNS,
    AUDIO_CACHE_METADATA_COLUMNS,
    DATASET_PROVENANCE_COLUMNS,
    FORBIDDEN_MODEL_COLUMNS,
    LICENSE_RIGHTS_COLUMNS,
    TARGET_LABEL_COLUMNS,
    assert_no_leakage_columns,
    select_model_features,
)
from src.services.music_similarity import prepare_scaled_similarity_pool
from src.validation.splits import SplitLeakageError, audit_cross_split_checksums, audit_split_partitions


def _write_tsv(path: Path, rows: list[str]) -> Path:
    path.write_text(
        "\n".join(["TRACK_ID\tARTIST_ID\tALBUM_ID\tPATH\tDURATION\tTAGS", *rows]),
        encoding="utf-8",
    )
    return path


def test_split_audit_raises_on_artist_overlap(tmp_path: Path) -> None:
    files = {
        "train": _write_tsv(tmp_path / "tr.tsv", ["track_0000001\tartist_000001\talbum_000001\t01/1.mp3\t60.0\tgenre---rock"]),
        "validation": _write_tsv(tmp_path / "va.tsv", ["track_0000002\tartist_000001\talbum_000002\t02/2.mp3\t60.0\tgenre---pop"]),
        "test": _write_tsv(tmp_path / "te.tsv", ["track_0000003\tartist_000003\talbum_000003\t03/3.mp3\t60.0\tgenre---jazz"]),
    }
    with pytest.raises(SplitLeakageError):
        audit_split_partitions(files, split_name="synthetic", raise_on_leakage=True)


def test_split_audit_raises_on_track_overlap(tmp_path: Path) -> None:
    files = {
        "train": _write_tsv(tmp_path / "tr.tsv", ["track_0000001\tartist_000001\talbum_000001\t01/1.mp3\t60.0\tgenre---rock"]),
        "validation": _write_tsv(tmp_path / "va.tsv", ["track_0000002\tartist_000002\talbum_000002\t02/2.mp3\t60.0\tgenre---pop"]),
        "test": _write_tsv(tmp_path / "te.tsv", ["track_0000001\tartist_000003\talbum_000003\t01/1.mp3\t60.0\tgenre---jazz"]),
    }
    with pytest.raises(SplitLeakageError):
        audit_split_partitions(files, split_name="synthetic", raise_on_leakage=True)


def test_cross_split_checksum_detection(tmp_path: Path) -> None:
    files = {
        "train": _write_tsv(tmp_path / "tr.tsv", ["track_0000001\tartist_000001\talbum_000001\t01/1.mp3\t60.0\tgenre---rock"]),
        "validation": _write_tsv(tmp_path / "va.tsv", ["track_0000002\tartist_000002\talbum_000002\t02/2.mp3\t60.0\tgenre---pop"]),
        "test": _write_tsv(tmp_path / "te.tsv", ["track_0000003\tartist_000003\talbum_000003\t03/3.mp3\t60.0\tgenre---jazz"]),
    }
    sha_map = {"track_0000001": "dup_sha", "track_0000002": "unique_sha", "track_0000003": "dup_sha"}
    res = audit_cross_split_checksums(files, sha_map)
    assert res["cross_split_duplicate_hash_count"] == 1
    assert res["cross_split_affected_track_ids"] == ["track_0000001", "track_0000003"]


def test_real_split_audit_json_passes_id_checks() -> None:
    audit = json.loads(Path("data/splits/split_audit.json").read_text(encoding="utf-8"))
    assert audit["artist_and_track_id_status"] == "PASS"
    for subset in ("overall", "genre_subset"):
        assert audit[subset]["status"] == "PASS"
        assert all(v == 0 for v in audit[subset]["artist_overlap_counts"].values())
        assert all(v == 0 for v in audit[subset]["track_overlap_counts"].values())


def _sample_canonical_feature_frame(n_rows: int = 12) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    data: dict[str, object] = {
        "track_id": [f"t_{i:03d}" for i in range(n_rows)],
        "dataset_id": ["gtzan"] * n_rows,
        "artist_id": [f"a_{i:03d}" for i in range(n_rows)],
        "title": [f"Song {i}" for i in range(n_rows)],
        "audio_path": [f"/tmp/{i}.wav" for i in range(n_rows)],
        "audio_sha256": [f"{i:064d}" for i in range(n_rows)],
        "audio_size_bytes": [100000 + i for i in range(n_rows)],
        "native_sample_rate_hz": [22050] * n_rows,
        "target_sample_rate_hz": [22050] * n_rows,
        "task_type": ["single_label"] * n_rows,
        "taxonomy_name": ["gtzan_10"] * n_rows,
        "target_labels": ["rock" if i % 2 == 0 else "jazz" for i in range(n_rows)],
        "primary_label": ["rock" if i % 2 == 0 else "jazz" for i in range(n_rows)],
        "license_info": ["RESEARCH_ONLY"] * n_rows,
        "is_corrupted": [False] * n_rows,
        "corruption_reason": [""] * n_rows,
        "cache_schema_version": ["musicscope_fe_v2_65f_mel64"] * n_rows,
        "tempo_reliable": [True] * n_rows,
        "tempo_stability_score": [0.95] * n_rows,
        "split": ["train"] * (n_rows // 2) + ["test"] * (n_rows - n_rows // 2),
    }
    for f_idx, fname in enumerate(FEATURE_NAMES):
        data[fname] = rng.normal(loc=float(f_idx) * 0.1, scale=1.0, size=n_rows)
    return pd.DataFrame(data)


def test_every_forbidden_column_is_blocked_and_domains_are_distinct() -> None:
    expected_union = (
        TARGET_LABEL_COLUMNS
        | DATASET_PROVENANCE_COLUMNS
        | AUDIO_CACHE_METADATA_COLUMNS
        | LICENSE_RIGHTS_COLUMNS
        | NEW_FORBIDDEN_MODEL_COLUMNS_V2
    )
    assert FORBIDDEN_MODEL_COLUMNS == expected_union
    assert NEW_FORBIDDEN_MODEL_COLUMNS_V2.issubset(FORBIDDEN_MODEL_COLUMNS)
    assert ALLOWED_MODEL_FEATURE_COLUMNS == {f.lower() for f in FEATURE_NAMES}
    assert ALLOWED_MODEL_FEATURE_COLUMNS.isdisjoint(FORBIDDEN_MODEL_COLUMNS)

    # Specifically verify all 17 canonical/cache columns audited in Phase 0-1
    audited_17 = {
        "dataset_id",
        "title",
        "audio_path",
        "audio_sha256",
        "audio_size_bytes",
        "native_sample_rate_hz",
        "target_sample_rate_hz",
        "task_type",
        "taxonomy_name",
        "target_labels",
        "primary_label",
        "license_info",
        "is_corrupted",
        "corruption_reason",
        "cache_schema_version",
        "tempo_reliable",
        "tempo_stability_score",
    }
    assert audited_17.issubset(FORBIDDEN_MODEL_COLUMNS)

    df_valid = _sample_canonical_feature_frame()[list(FEATURE_NAMES)]
    for col in sorted(FORBIDDEN_MODEL_COLUMNS):
        bad_df = df_valid.copy()
        bad_df[col] = 1.0
        with pytest.raises(ValueError, match="Leakage guard triggered"):
            assert_no_leakage_columns(bad_df)


def test_aliases_case_variants_and_unknown_columns_fail_closed() -> None:
    df_valid = _sample_canonical_feature_frame()[list(FEATURE_NAMES)]

    # Representative aliases and mixed-case variants MUST fail
    for alias in ("Audio_Size_Bytes", " TARGET_LABELS ", "clip_id", "mp3_path", "genre_top", "sha256", "echonest"):
        bad_df = df_valid.copy()
        bad_df[alias] = 1.0
        with pytest.raises(ValueError, match="Leakage guard triggered"):
            assert_no_leakage_columns(bad_df)

    # Unknown columns MUST NOT silently enter model features (fail-closed)
    unknown_df = df_valid.copy()
    unknown_df["unexpected_metadata_proxy"] = 42.0
    with pytest.raises(ValueError, match="unapproved="):
        assert_no_leakage_columns(unknown_df)
    with pytest.raises(ValueError, match="Leakage guard triggered"):
        select_model_features(unknown_df, list(FEATURE_NAMES)[:5] + ["unexpected_metadata_proxy"])


def test_leakage_blocked_across_clustering_and_pca_boundaries() -> None:
    df = _sample_canonical_feature_frame(n_rows=12)
    base_cols = list(FEATURE_NAMES)[:8]

    for leak_col in ("audio_size_bytes", "native_sample_rate_hz", "primary_label", "tempo_reliable", "mystery_col"):
        bad_x = df[base_cols].copy()
        bad_x[leak_col] = df[leak_col] if leak_col in df.columns else np.arange(len(df), dtype=float)
        with pytest.raises(ValueError, match="Leakage guard triggered"):
            run_kmeans_k_sweep(bad_x, k_values=[2, 3])
        with pytest.raises(ValueError, match="Leakage guard triggered"):
            fit_kmeans_clustering(bad_x, n_clusters=2)
        with pytest.raises(ValueError, match="Leakage guard triggered"):
            fit_pca_analysis(bad_x)
        with pytest.raises(ValueError, match="Leakage guard triggered"):
            compare_kmeans_before_after_pca(bad_x, n_clusters=2)

    # Evaluation frame leakage is also rejected cleanly in PCA
    with pytest.raises(ValueError, match="Leakage guard triggered"):
        fit_pca_analysis(df[base_cols], X_eval_df=pd.concat([df[base_cols], df[["dataset_id"]]], axis=1))

    # Multi-label training boundary also blocks canonical/cache/unknown columns passed in feature_cols
    df_ml = _sample_canonical_feature_frame(n_rows=18)
    df_ml["split"] = ["train"] * 6 + ["validation"] * 6 + ["test"] * 6
    df_ml["genre_tags"] = ["rock|pop"] * 9 + ["jazz"] * 9
    df_ml["is_synthetic"] = True
    for bad_col in ("audio_size_bytes", "tempo_reliable", "unapproved_proxy_col"):
        df_case = df_ml.copy()
        df_case[bad_col] = np.arange(len(df_case), dtype=float)
        with pytest.raises(ValueError, match="Leakage guard triggered"):
            train_and_evaluate_multilabel_suite(df_case, base_cols + [bad_col], allow_synthetic=True)

    # Benchmark boundary enforces numeric valid audio features via select_model_features
    df_bench_bad = _sample_canonical_feature_frame(n_rows=18)
    df_bench_bad["split"] = ["train"] * 6 + ["validation"] * 6 + ["test"] * 6
    df_bench_bad["tempo_bpm"] = "not_numeric"
    with pytest.raises(TypeError, match="numeric"):
        run_dataset_benchmark("gtzan", df_bench_bad, task_type="single_label", taxonomy_name="bad_dtype", save_artifacts=False)


def test_select_model_features_preserves_audio_features_separates_targets_and_handles_missing_metadata() -> None:
    df_full = _sample_canonical_feature_frame(n_rows=10)
    # Add an extra unapproved column and verify fail-closed filtering drops all non-feature/unknown cols cleanly
    df_full["unlisted_auxiliary_col"] = np.arange(10, dtype=float)

    X_clean = select_model_features(df_full, require_all_allowed=True)
    assert list(X_clean.columns) == list(FEATURE_NAMES)
    assert set(X_clean.columns).isdisjoint(TARGET_LABEL_COLUMNS | DATASET_PROVENANCE_COLUMNS | AUDIO_CACHE_METADATA_COLUMNS | LICENSE_RIGHTS_COLUMNS)
    assert "unlisted_auxiliary_col" not in X_clean.columns

    # Missing optional metadata (e.g., no artist_id, no license_info, only subset of features) still works
    df_minimal = df_full[["tempo_bpm", "rms_mean", "spectral_centroid_mean"]].copy()
    X_minimal = select_model_features(df_minimal, require_all_allowed=False)
    assert list(X_minimal.columns) == ["tempo_bpm", "rms_mean", "spectral_centroid_mean"]

    # Non-numeric dtype inside a legitimate feature column must fail rather than corrupting sklearn pipelines
    df_bad_dtype = df_minimal.copy()
    df_bad_dtype["tempo_bpm"] = "120.0"
    with pytest.raises(TypeError, match="numeric"):
        select_model_features(df_bad_dtype)


def test_boolean_nullable_mixed_and_complex_features_policy() -> None:
    df_valid = _sample_canonical_feature_frame(n_rows=12)
    base_cols = list(FEATURE_NAMES)[:8]

    # Boolean dtypes (native bool, nullable boolean, object bool), complex, and mixed object MUST be rejected
    bad_series_cases = {
        "native_bool": pd.Series([True, False] * 6, dtype=bool),
        "nullable_boolean": pd.Series(pd.array([True, False, pd.NA] * 4, dtype="boolean")),
        "object_bool": pd.Series([True, False, None] * 4, dtype=object),
        "mixed_object": pd.Series([1.0, "2.0", 3.0] * 4, dtype=object),
        "complex_dtype": pd.Series(np.arange(12, dtype=np.complex128)),
    }
    for case_name, bad_col_series in bad_series_cases.items():
        df_bad = df_valid[base_cols].copy()
        df_bad["tempo_bpm"] = bad_col_series
        with pytest.raises(TypeError, match="Boolean|numeric"):
            select_model_features(df_bad, base_cols)
        with pytest.raises(TypeError, match="Boolean|numeric"):
            run_kmeans_k_sweep(df_bad, k_values=[2, 3])
        with pytest.raises(TypeError, match="Boolean|numeric"):
            fit_kmeans_clustering(df_bad, n_clusters=2)
        with pytest.raises(TypeError, match="Boolean|numeric"):
            fit_pca_analysis(df_bad)
        with pytest.raises(TypeError, match="Boolean|numeric"):
            compare_kmeans_before_after_pca(df_bad, n_clusters=2)

        df_sim = pd.concat([df_valid[["track_id", "split"]].iloc[:12].reset_index(drop=True), df_bad.reset_index(drop=True)], axis=1)
        with pytest.raises(TypeError, match="Boolean|numeric"):
            prepare_scaled_similarity_pool(df_sim, base_cols, is_metadata_only=False)

    # Also verify multilabel rejects boolean feature columns
    df_ml_bool = df_valid.iloc[:12].copy()
    df_ml_bool["split"] = ["train"] * 4 + ["validation"] * 4 + ["test"] * 4
    df_ml_bool["genre_tags"] = ["rock|pop"] * 6 + ["jazz"] * 6
    df_ml_bool["is_synthetic"] = True
    df_ml_bool["tempo_bpm"] = pd.Series(pd.array([True, False] * 6, dtype="boolean"))
    with pytest.raises(TypeError, match="Boolean|numeric"):
        train_and_evaluate_multilabel_suite(df_ml_bool, base_cols, allow_synthetic=True)

    # Valid int64, float64, nullable Int64, and nullable Float64 MUST work and coerce pd.NA -> float64 NaN
    df_nullable = df_valid[base_cols].copy()
    df_nullable["tempo_bpm"] = pd.array([100 + i for i in range(12)], dtype=np.int64)
    df_nullable["rms_mean"] = pd.array([0.1 * i if i % 4 != 0 else pd.NA for i in range(12)], dtype="Float64")
    df_nullable["zcr_mean"] = pd.array([i if i % 5 != 0 else pd.NA for i in range(12)], dtype="Int64")

    X_nullable = select_model_features(df_nullable, base_cols)
    assert list(X_nullable.columns) == base_cols
    assert all(np.issubdtype(dt, np.integer) or np.issubdtype(dt, np.floating) for dt in X_nullable.dtypes)
    assert X_nullable["rms_mean"].dtype == np.float64
    assert X_nullable["zcr_mean"].dtype == np.float64
    assert X_nullable["rms_mean"].isna().sum() == 3
    assert X_nullable["zcr_mean"].isna().sum() == 3

    km_res = fit_kmeans_clustering(df_nullable, n_clusters=2)
    assert km_res["n_clusters"] == 2
    assert len(km_res["labels"]) == 12
    pca_res = fit_pca_analysis(df_nullable)
    assert pca_res["Z_train"].shape[0] == 12
    assert not np.isnan(pca_res["Z_train"]).any()

    df_ml_valid = _sample_canonical_feature_frame(n_rows=24)
    df_ml_valid["split"] = ["train"] * 8 + ["validation"] * 8 + ["test"] * 8
    df_ml_valid["genre_tags"] = ["rock|pop", "rock", "jazz|pop", "jazz"] * 6
    df_ml_valid["is_synthetic"] = True
    df_ml_valid["rms_mean"] = pd.array([0.1 * i if i % 4 != 0 else pd.NA for i in range(24)], dtype="Float64")
    df_ml_valid["zcr_mean"] = pd.array([i if i % 5 != 0 else pd.NA for i in range(24)], dtype="Int64")
    ml_res = train_and_evaluate_multilabel_suite(
        df_ml_valid,
        base_cols,
        min_train_support=2,
        allow_synthetic=True,
    )
    assert ml_res["feature_columns"] == base_cols
    assert len(ml_res["models"]) >= 1


def test_column_normalization_whitespace_case_duplicates_and_missing() -> None:
    df = _sample_canonical_feature_frame(n_rows=8)

    # Whitespace and case differences resolve unambiguously to canonical names without crashing
    df_cased = df[["rms_mean", "zcr_mean"]].copy()
    df_cased[" Tempo_BPM "] = df["tempo_bpm"]
    X_resolved = select_model_features(df_cased, ["tempo_bpm", " RMS_MEAN ", "Zcr_Mean"])
    assert len(X_resolved.columns) == 3
    assert [c.strip().lower() for c in X_resolved.columns] == ["tempo_bpm", "rms_mean", "zcr_mean"]

    # Implicit selection also preserves non-colliding canonical features when renamed cleanly
    X_implicit = select_model_features(df_cased, None)
    assert {c.strip().lower() for c in X_implicit.columns} == {"rms_mean", "zcr_mean", "tempo_bpm"}

    # Duplicate columns colliding under case/whitespace normalization MUST be rejected explicitly
    df_dup_cols = pd.DataFrame(
        [[120.0, 121.0, 0.2]] * 6,
        columns=["tempo_bpm", " Tempo_BPM ", "rms_mean"],
    )
    with pytest.raises(ValueError, match="(?i)duplicate"):
        assert_no_leakage_columns(df_dup_cols)
    with pytest.raises(ValueError, match="(?i)duplicate"):
        select_model_features(df_dup_cols, None)
    with pytest.raises(ValueError, match="(?i)duplicate"):
        select_model_features(df_dup_cols, ["tempo_bpm", "rms_mean"])

    # Duplicate normalized entries in explicit feature_cols MUST be rejected explicitly
    with pytest.raises(ValueError, match="(?i)duplicate"):
        select_model_features(df[["tempo_bpm", "rms_mean"]], ["tempo_bpm", " Tempo_BPM "])

    # Missing requested feature MUST fail explicitly with ValueError
    with pytest.raises(ValueError, match="Missing requested"):
        select_model_features(df[["tempo_bpm", "rms_mean"]], ["tempo_bpm", "spectral_centroid_mean"])
