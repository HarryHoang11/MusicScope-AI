"""Tests for provenance-aware feature dataset assembly."""
from __future__ import annotations

import pandas as pd
import pytest

from src.feature_extraction.extractor import FEATURE_NAMES
from src.preprocessing.feature_dataset import (
    build_feature_dataset,
    select_model_feature_matrix,
)

def _inputs():
    metadata = pd.DataFrame([
        {"track_id": "t1", "artist_id": "a1", "split": "train", "genre_tags": "rock|pop", "data_origin": "MTG_JAMENDO_OFFICIAL_METADATA"},
        {"track_id": "t2", "artist_id": "a2", "split": "test", "genre_tags": "jazz", "data_origin": "MTG_JAMENDO_OFFICIAL_METADATA"},
    ])
    rows = []
    for track, artist in (("t1", "a1"), ("t2", "a2")):
        row = {
            "track_id": track, "artist_id": artist,
            "audio_checksum_sha256": "a" * 64,
            "feature_config_id": "librosa_v1_65f",
            "extractor_version": "librosa==0.11.0",
            "extraction_status": "OK",
        }
        row.update({name: float(i + 1) for i, name in enumerate(FEATURE_NAMES)})
        rows.append(row)
    return metadata, pd.DataFrame(rows)


def test_builds_deterministic_one_to_one_feature_join():
    metadata, features = _inputs()
    first, report = build_feature_dataset(metadata, features)
    second, _ = build_feature_dataset(metadata, features.sample(frac=1, random_state=3))
    assert first["track_id"].tolist() == ["t1", "t2"]
    assert first.equals(second)
    assert report["join_cardinality"] == "one_to_one"
    assert report["feature_count"] == 65
    assert report["training_performed"] is False


def test_reports_missing_features_for_verified_audio_subset():
    metadata, features = _inputs()
    joined, report = build_feature_dataset(metadata, features.iloc[:1])
    assert len(joined) == 1
    assert report["metadata_without_features"] == 1


def test_strict_mode_blocks_missing_feature_rows():
    metadata, features = _inputs()
    with pytest.raises(ValueError, match="incomplete"):
        build_feature_dataset(metadata, features.iloc[:1], require_complete=True)


@pytest.mark.parametrize("which", ["metadata", "features"])
def test_duplicate_track_ids_are_rejected(which):
    metadata, features = _inputs()
    if which == "metadata":
        metadata = pd.concat([metadata, metadata.iloc[[0]]], ignore_index=True)
    else:
        features = pd.concat([features, features.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="duplicate track_id"):
        build_feature_dataset(metadata, features)


def test_unknown_feature_track_is_rejected():
    metadata, features = _inputs()
    features.loc[0, "track_id"] = "unknown"
    with pytest.raises(ValueError, match="absent from metadata"):
        build_feature_dataset(metadata, features)


def test_artist_mismatch_is_rejected():
    metadata, features = _inputs()
    features.loc[0, "artist_id"] = "wrong_artist"
    with pytest.raises(ValueError, match="canonical metadata"):
        build_feature_dataset(metadata, features)


@pytest.mark.parametrize("column,value", [
    ("audio_checksum_sha256", "bad"),
    ("feature_config_id", "other_config"),
    ("extraction_status", "FAILED"),
    ("extractor_version", ""),
])
def test_invalid_feature_provenance_is_rejected(column, value):
    metadata, features = _inputs()
    features.loc[0, column] = value
    with pytest.raises(ValueError):
        build_feature_dataset(metadata, features)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), "not-a-number"])
def test_missing_or_nonfinite_features_are_rejected(value):
    metadata, features = _inputs()
    if isinstance(value, str):
        features[FEATURE_NAMES[0]] = features[FEATURE_NAMES[0]].astype(object)
    features.loc[0, FEATURE_NAMES[0]] = value
    with pytest.raises(ValueError, match="feature column"):
        build_feature_dataset(metadata, features)


def test_invalid_split_or_empty_target_is_rejected():
    metadata, features = _inputs()
    metadata.loc[0, "split"] = "unassigned"
    with pytest.raises(ValueError, match="split"):
        build_feature_dataset(metadata, features)
    metadata, features = _inputs()
    metadata.loc[0, "genre_tags"] = ""
    with pytest.raises(ValueError, match="genre_tags"):
        build_feature_dataset(metadata, features)


def test_no_feature_rows_is_rejected():
    metadata, features = _inputs()
    with pytest.raises(ValueError, match="no verified feature rows"):
        build_feature_dataset(metadata, features.iloc[:0])


def test_model_matrix_contains_only_numeric_features_and_target_separately():
    metadata, features = _inputs()
    dataset, _ = build_feature_dataset(metadata, features)
    x, y = select_model_feature_matrix(dataset)
    assert list(x.columns) == list(FEATURE_NAMES)
    assert x.shape == (2, 65)
    assert y.tolist() == ["rock|pop", "jazz"]
    assert "track_id" not in x.columns
    assert "artist_id" not in x.columns


def test_model_matrix_rejects_nonfinite_values():
    metadata, features = _inputs()
    dataset, _ = build_feature_dataset(metadata, features)
    dataset.loc[0, FEATURE_NAMES[0]] = float("nan")
    with pytest.raises(ValueError, match="non-finite"):
        select_model_feature_matrix(dataset)
