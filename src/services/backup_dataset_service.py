"""Backend services bridging primary/backup dataset adapters, feature caches, and real ML benchmarks."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.classification.benchmark import check_optional_backends, load_saved_evaluation_report
from src.config import PROJECT_ROOT
from src.data.adapters import (
    build_cross_dataset_summary_df,
    get_adapter,
    inspect_all_datasets,
    list_dataset_ids,
)
from src.feature_extraction.pipeline import get_dataset_cache_dir, inspect_feature_cache_status

_GTZAN_CROSS_TAXONOMY_CAVEAT_DEFAULT = (
    "Phạm vi GTZAN (gtzan_10_genres, 10 lớp đơn nhãn) hoàn toàn độc lập với hệ đa nhãn MTG-Jamendo; "
    "tài sản mang nhãn RESEARCH_ONLY_UNCLEAR_COPYRIGHT (INTERNAL_POC_ONLY), thiếu artist_id thượng nguồn "
    "và không được tái phân phối hay gộp chéo chỉ số."
)


def _resolve_v2_acoustic_cache_dir(dataset_id: str) -> Path | None:
    candidate = PROJECT_ROOT / "data" / "processed" / "cache_v2" / dataset_id / "acoustic"
    if (candidate / "extraction_status.json").is_file() and (candidate / "features.parquet").is_file():
        return candidate
    return None


def _inspect_effective_feature_cache_status(dataset_id: str, cache_root: Path | None = None) -> dict[str, Any]:
    if cache_root is None:
        v2_dir = _resolve_v2_acoustic_cache_dir(dataset_id)
        if v2_dir is not None:
            payload = json.loads((v2_dir / "extraction_status.json").read_text(encoding="utf-8"))
            payload["dataset_id"] = dataset_id
            payload["cache_available"] = True
            payload["mel_cached"] = (v2_dir / "mel_spectrograms.npz").is_file()
            payload["schema_v2_acoustic_cache"] = True
            return payload
    return inspect_feature_cache_status(dataset_id, cache_root=cache_root)


def get_v2_pipeline_governance_summary(dataset_id: str = "gtzan") -> dict[str, Any]:
    """Read Schema v2 migration, split, cache_v2, and model_provenance manifests cleanly when present."""
    mig_man = PROJECT_ROOT / "data" / "processed" / "migration" / dataset_id / "migration_manifest.json"
    spl_man = PROJECT_ROOT / "data" / "processed" / "splits" / f"{dataset_id}_v2" / "split_manifest.json"
    cac_man = PROJECT_ROOT / "data" / "processed" / "cache_v2" / dataset_id / "acoustic" / "extraction_status.json"
    mdl_prov = PROJECT_ROOT / "models" / "experiments" / f"{dataset_id}_v2" / "model_provenance.json"

    def _safe_read_json(path: Path) -> dict[str, Any] | None:
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    return {
        "dataset_id": dataset_id,
        "migration_manifest": _safe_read_json(mig_man),
        "split_manifest": _safe_read_json(spl_man),
        "cache_v2_status": _safe_read_json(cac_man),
        "model_provenance": _safe_read_json(mdl_prov),
    }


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
    """Inspect real extracted feature cache status for each dataset (preferring Schema v2 cache_v2 when default)."""
    return {
        ds_id: _inspect_effective_feature_cache_status(ds_id, cache_root=cache_root)
        for ds_id in list_dataset_ids()
    }


def load_real_cached_features(dataset_id: str, cache_root: Path | None = None) -> pd.DataFrame | None:
    """Load real verified cached features Parquet if present, else None (never fabricates synthetic data)."""
    if cache_root is None:
        v2_dir = _resolve_v2_acoustic_cache_dir(dataset_id)
        if v2_dir is not None:
            df_feat = pd.read_parquet(v2_dir / "features.parquet")
            # Attach read-only labels/splits in memory for UI visualization without mutating decoupled cache_v2 Parquet
            mig_elig = PROJECT_ROOT / "data" / "processed" / "migration" / dataset_id / "eligible_tracks.parquet"
            if "primary_label" not in df_feat.columns and mig_elig.is_file():
                df_elig = pd.read_parquet(mig_elig)[["track_id", "audio_sha256", "primary_label"]]
                df_feat = df_feat.merge(df_elig, on=["track_id", "audio_sha256"], how="left")
            spl_pq = PROJECT_ROOT / "data" / "processed" / "splits" / f"{dataset_id}_v2" / "split_assignments.parquet"
            if "split" not in df_feat.columns and spl_pq.is_file():
                df_spl = pd.read_parquet(spl_pq)[["track_id", "audio_sha256", "split"]]
                df_feat = df_feat.merge(df_spl, on=["track_id", "audio_sha256"], how="left")
            return df_feat

    cache_dir = get_dataset_cache_dir(dataset_id, cache_root=cache_root)
    feat_path = cache_dir / "features.parquet"
    status = inspect_feature_cache_status(dataset_id, cache_root=cache_root)
    if not status.get("cache_available") or not feat_path.is_file():
        return None
    return pd.read_parquet(feat_path)


def load_failed_tracks_log(dataset_id: str, cache_root: Path | None = None) -> pd.DataFrame:
    """Load failed/corrupted track log CSV generated during real feature extraction."""
    if cache_root is None:
        v2_dir = _resolve_v2_acoustic_cache_dir(dataset_id)
        if v2_dir is not None and (v2_dir / "failed_tracks.csv").is_file():
            df_fail = pd.read_csv(v2_dir / "failed_tracks.csv")
            if not df_fail.empty:
                return df_fail
            # Surface Schema v2 quarantined audio/conflict defects transparently when acoustic cache received only clean rows
            quar_csv = PROJECT_ROOT / "data" / "processed" / "migration" / dataset_id / "quarantined_records.csv"
            if quar_csv.is_file():
                df_q = pd.read_csv(quar_csv)
                if not df_q.empty:
                    rename_map = {"audio_status": "status", "exclusion_reason": "error"}
                    out_q = df_q.rename(columns=rename_map)
                    cols = [c for c in ("track_id", "dataset_id", "audio_path", "status", "error") if c in out_q.columns]
                    return out_q[cols].copy()
            return df_fail

    failed_csv = get_dataset_cache_dir(dataset_id, cache_root=cache_root) / "failed_tracks.csv"
    if not failed_csv.is_file():
        return pd.DataFrame(columns=["track_id", "dataset_id", "audio_path", "status", "error"])
    return pd.read_csv(failed_csv)


def get_backup_benchmark_report(dataset_id: str, experiments_root: Path | None = None) -> dict[str, Any] | None:
    """Load real saved ML evaluation report for dataset_id (preferring Schema v2 `<ds>_v2` when default)."""
    if experiments_root is None:
        v2_dir = PROJECT_ROOT / "models" / "experiments" / f"{dataset_id}_v2"
        v2_rep = v2_dir / "evaluation_report.json"
        if v2_rep.is_file():
            report = json.loads(v2_rep.read_text(encoding="utf-8"))
            report.setdefault("cross_taxonomy_caveat", _GTZAN_CROSS_TAXONOMY_CAVEAT_DEFAULT)
            report.setdefault(
                "deduplication_audit",
                {"unique_tracks_evaluated": int(report.get("total_clean_tracks", sum(report.get("split_sizes", {}).values())))},
            )
            prov_path = v2_dir / "model_provenance.json"
            err_path = v2_dir / "error_analysis.json"
            if prov_path.is_file():
                report["provenance_v2"] = json.loads(prov_path.read_text(encoding="utf-8"))
            if err_path.is_file():
                report["error_analysis_v2"] = json.loads(err_path.read_text(encoding="utf-8"))
            return report
    return load_saved_evaluation_report(dataset_id, experiments_root=experiments_root)


def get_ml_backend_availability() -> dict[str, dict[str, Any]]:
    """Return actual installation availability of scikit-learn, xgboost, and torch."""
    return check_optional_backends()
