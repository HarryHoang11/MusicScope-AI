"""Backend services bridging primary/backup dataset adapters, feature caches, and real ML benchmarks."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.classification.benchmark import check_optional_backends, load_saved_evaluation_report
from src.data.adapters import (
    build_cross_dataset_summary_df,
    get_adapter,
    inspect_all_datasets,
    list_dataset_ids,
)
from src.feature_extraction.pipeline import get_dataset_cache_dir, inspect_feature_cache_status


def get_dataset_status_bundle() -> dict[str, Any]:
    """Return descriptors, manifests, and non-equated comparison DataFrame across all datasets."""
    manifests = inspect_all_datasets(verify_audio=False)
    descriptors = {ds_id: get_adapter(ds_id).get_descriptor() for ds_id in list_dataset_ids()}
    summary_df = build_cross_dataset_summary_df(manifests)
    return {
        "dataset_ids": list_dataset_ids(),
        "descriptors": descriptors,
        "manifests": manifests,
        "summary_df": summary_df,
    }


def get_backup_feature_status_map(cache_root: Path | None = None) -> dict[str, dict[str, Any]]:
    """Inspect real extracted feature cache status for each dataset."""
    return {
        ds_id: inspect_feature_cache_status(ds_id, cache_root=cache_root)
        for ds_id in list_dataset_ids()
    }


def load_real_cached_features(dataset_id: str, cache_root: Path | None = None) -> pd.DataFrame | None:
    """Load real verified cached features Parquet if present, else None (never fabricates synthetic data)."""
    cache_dir = get_dataset_cache_dir(dataset_id, cache_root=cache_root)
    feat_path = cache_dir / "features.parquet"
    status = inspect_feature_cache_status(dataset_id, cache_root=cache_root)
    if not status.get("cache_available") or not feat_path.is_file():
        return None
    return pd.read_parquet(feat_path)


def load_failed_tracks_log(dataset_id: str, cache_root: Path | None = None) -> pd.DataFrame:
    """Load failed/corrupted track log CSV generated during real feature extraction."""
    failed_csv = get_dataset_cache_dir(dataset_id, cache_root=cache_root) / "failed_tracks.csv"
    if not failed_csv.is_file():
        return pd.DataFrame(columns=["track_id", "dataset_id", "audio_path", "status", "error"])
    return pd.read_csv(failed_csv)


def get_backup_benchmark_report(dataset_id: str, experiments_root: Path | None = None) -> dict[str, Any] | None:
    """Load real saved ML evaluation report for dataset_id, or None when unverified/untrained."""
    return load_saved_evaluation_report(dataset_id, experiments_root=experiments_root)


def get_ml_backend_availability() -> dict[str, dict[str, Any]]:
    """Return actual installation availability of scikit-learn, xgboost, and torch."""
    return check_optional_backends()
