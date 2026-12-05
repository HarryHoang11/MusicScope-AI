"""Deterministic, provenance-aware join for verified acoustic features and metadata.

This module builds a research feature table only. It never decodes audio, downloads
assets, creates splits, fits transforms, or trains estimators.
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

from src.feature_extraction.extractor import FEATURE_NAMES

_SHA256_RE = re.compile(r"^[a-fA-F0-9]{64}$")
_REQUIRED_METADATA = ("track_id", "artist_id", "split", "genre_tags")
_REQUIRED_FEATURE_PROVENANCE = (
    "track_id", "artist_id", "audio_checksum_sha256",
    "feature_config_id", "extractor_version", "extraction_status",
)


def build_feature_dataset(
    metadata: pd.DataFrame,
    extracted_features: pd.DataFrame,
    *,
    expected_feature_config_id: str = "librosa_v1_65f",
    require_complete: bool = False,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Validate and one-to-one join feature rows to metadata by track ID.

    Missing feature rows are reported and excluded by default because a verified
    local-audio pilot may be a strict subset of metadata. Set require_complete
    only when the caller expects every metadata row to have extracted features.
    """
    if not isinstance(metadata, pd.DataFrame) or not isinstance(extracted_features, pd.DataFrame):
        raise TypeError("metadata and extracted_features must be pandas DataFrames")
    if not isinstance(require_complete, bool):
        raise ValueError("require_complete must be boolean")
    if not isinstance(expected_feature_config_id, str) or not expected_feature_config_id.strip():
        raise ValueError("expected_feature_config_id must be a non-empty string")

    missing_meta_cols = sorted(set(_REQUIRED_METADATA) - set(metadata.columns))
    missing_feature_cols = sorted(
        (set(_REQUIRED_FEATURE_PROVENANCE) | set(FEATURE_NAMES)) - set(extracted_features.columns)
    )
    if missing_meta_cols or missing_feature_cols:
        raise ValueError(
            f"Missing required columns: metadata={missing_meta_cols}; features={missing_feature_cols}"
        )

    meta = metadata.copy()
    feats = extracted_features.copy()
    for frame, label in ((meta, "metadata"), (feats, "features")):
        frame["track_id"] = frame["track_id"].astype("string").str.strip()
        if frame["track_id"].isna().any() or (frame["track_id"] == "").any():
            raise ValueError(f"{label} contains empty track_id values")
        if frame["track_id"].duplicated().any():
            raise ValueError(f"{label} contains duplicate track_id values")

    if meta["artist_id"].isna().any() or (meta["artist_id"].astype("string").str.strip() == "").any():
        raise ValueError("metadata contains missing artist_id values")
    if feats["artist_id"].isna().any() or (feats["artist_id"].astype("string").str.strip() == "").any():
        raise ValueError("features contain missing artist_id values")
    if not meta["split"].astype("string").str.lower().isin({"train", "validation", "test"}).all():
        raise ValueError("metadata contains invalid or unassigned split values")
    if meta["genre_tags"].isna().any() or (meta["genre_tags"].astype("string").str.strip() == "").any():
        raise ValueError("metadata contains empty genre_tags targets")

    unknown = set(feats["track_id"]) - set(meta["track_id"])
    if unknown:
        raise ValueError("features contain track IDs absent from metadata")

    if not feats["feature_config_id"].eq(expected_feature_config_id).all():
        raise ValueError("features contain unexpected feature_config_id values")
    if not feats["extraction_status"].eq("OK").all():
        raise ValueError("features contain non-OK extraction_status values")
    if not feats["audio_checksum_sha256"].astype("string").str.fullmatch(_SHA256_RE).all():
        raise ValueError("features contain invalid audio SHA-256 checksums")
    if feats["extractor_version"].isna().any() or (
        feats["extractor_version"].astype("string").str.strip() == ""
    ).any():
        raise ValueError("features contain missing extractor_version values")

    for column in FEATURE_NAMES:
        numeric = pd.to_numeric(feats[column], errors="coerce")
        if numeric.isna().any() or not np.isfinite(numeric.to_numpy(dtype=float)).all():
            raise ValueError(f"feature column {column} contains missing or non-finite values")
        feats[column] = numeric.astype(float)

    artist_map = meta.set_index("track_id")["artist_id"].astype("string")
    feature_artists = feats.set_index("track_id")["artist_id"].astype("string")
    aligned_artists = feature_artists.reindex(feats["track_id"]).to_numpy()
    canonical_artists = artist_map.reindex(feats["track_id"]).to_numpy()
    if not np.array_equal(aligned_artists, canonical_artists):
        raise ValueError("feature artist_id does not match canonical metadata")

    missing_features = len(set(meta["track_id"]) - set(feats["track_id"]))
    if require_complete and missing_features:
        raise ValueError("feature table is incomplete for metadata")
    if feats.empty:
        raise ValueError("no verified feature rows are available to join")

    metadata_columns = [
        column for column in meta.columns
        if column not in set(FEATURE_NAMES)
    ]
    joined = meta[metadata_columns].merge(
        feats[list(_REQUIRED_FEATURE_PROVENANCE) + list(FEATURE_NAMES)],
        on="track_id",
        how="inner",
        validate="one_to_one",
        suffixes=("_metadata", "_features"),
        sort=True,
    )
    if len(joined) != len(feats):
        raise ValueError("feature join did not preserve every validated feature row")

    report = {
        "schema_version": 1,
        "status": "PASS",
        "metadata_rows": int(len(meta)),
        "feature_rows": int(len(feats)),
        "joined_rows": int(len(joined)),
        "metadata_without_features": int(missing_features),
        "feature_config_id": expected_feature_config_id,
        "feature_count": int(len(FEATURE_NAMES)),
        "join_cardinality": "one_to_one",
        "training_performed": False,
    }
    return joined, report


def select_model_feature_matrix(dataset: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Return X and multilabel target strings without identifiers or metadata in X."""
    required = set(FEATURE_NAMES) | {"genre_tags"}
    missing = sorted(required - set(dataset.columns))
    if missing:
        raise ValueError(f"dataset is missing model inputs or target: {missing}")
    x = dataset.loc[:, list(FEATURE_NAMES)].copy()
    y = dataset.loc[:, "genre_tags"].astype("string").copy()
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in x.dtypes):
        raise ValueError("model feature matrix must contain numeric columns only")
    if not np.isfinite(x.to_numpy(dtype=float)).all():
        raise ValueError("model feature matrix contains non-finite values")
    if x.columns.intersection({"track_id", "artist_id", "split", "genre_tags"}).size:
        raise ValueError("identifier, split, or target leakage detected in X")
    return x, y
