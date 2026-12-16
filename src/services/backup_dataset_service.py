"""Backend services bridging primary/backup dataset adapters, feature caches, and real ML benchmarks."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd
import sklearn

from src.classification.benchmark import check_optional_backends, load_saved_evaluation_report
from src.config import PROJECT_ROOT
from src.data.adapters import (
    DatasetVerificationManifest,
    build_cross_dataset_summary_df,
    get_adapter,
    inspect_all_datasets,
    list_dataset_ids,
)
from src.feature_extraction.pipeline import get_dataset_cache_dir, inspect_feature_cache_status

CANONICAL_GTZAN_POC_MODEL = "HybridSoftVoting_257d"
_WIN_PREFIX_RE = re.compile(r"[A-Za-z]:\\[^'\"]*?MusicScope AI\\", re.IGNORECASE)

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


def _safe_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _sanitize_manifest_text(text: str) -> str:
    # Remove Windows drive letter prefix (e.g., D:\...)
    # Then replace all backslashes with forward slashes for POSIX compatibility
    text = re.sub(r"^[A-Za-z]:\\\\", "", text)
    text = text.replace("\\", "/")
    return text


def _sklearn_minor_tuple(ver: str | None) -> tuple[int, int] | None:
    if not ver:
        return None
    parts = [int(p) for p in re.findall(r"\d+", str(ver))[:2]]
    return (parts[0], parts[1]) if len(parts) >= 2 else None


def get_canonical_poc_model_status(
    dataset_id: str = "gtzan",
    experiments_root: Path | None = None,
) -> dict[str, Any]:
    """Return canonical GTZAN Schema v2 POC model identity and availability without legacy fallback."""
    v2_dir = (
        Path(experiments_root) / f"{dataset_id}_v2"
        if experiments_root is not None
        else (PROJECT_ROOT / "models" / "experiments" / f"{dataset_id}_v2")
    )
    rep_path = v2_dir / "evaluation_report.json"
    bundle_path = v2_dir / "model_bundle.joblib"
    prov_path = v2_dir / "model_provenance.json"

    rep_present = rep_path.is_file()
    bundle_present = bundle_path.is_file()
    prov = _safe_json(prov_path) or {}
    trained_sk = (prov.get("software_versions") or {}).get("scikit_learn")
    runtime_sk = sklearn.__version__
    trained_mm = _sklearn_minor_tuple(trained_sk)
    runtime_mm = _sklearn_minor_tuple(runtime_sk)
    sklearn_compatible = (trained_mm == runtime_mm) if (trained_mm and runtime_mm) else True

    files_present = bool(rep_present and bundle_present)
    available = bool(files_present and sklearn_compatible)
    if not bundle_present:
        model_status_code = "MODEL_NOT_PACKAGED"
        reason = (
            f"MODEL_NOT_PACKAGED: Mô hình chuẩn {CANONICAL_GTZAN_POC_MODEL} ({dataset_id}_v2, INTERNAL_POC_ONLY) hiện KHÔNG khả dụng "
            "trên môi trường triển khai (trọng số model_bundle.joblib bị loại trừ khỏi Git công khai theo phạm vi "
            "RESEARCH_ONLY_UNCLEAR_COPYRIGHT; hệ thống không fallback về mô hình cũ LinearSVC_Calibrated)."
        )
    elif not rep_present or not sklearn_compatible:
        model_status_code = "MODEL_NOT_AVAILABLE"
        if not rep_present:
            reason = (
                f"MODEL_NOT_AVAILABLE: Thiếu tệp đánh giá chuẩn của {CANONICAL_GTZAN_POC_MODEL} ({dataset_id}_v2, INTERNAL_POC_ONLY); "
                "hệ thống giữ trạng thái không khả dụng và không fallback về mô hình cũ LinearSVC_Calibrated."
            )
        else:
            reason = (
                f"MODEL_NOT_AVAILABLE: Phát hiện lệch phiên bản scikit-learn khi nạp {CANONICAL_GTZAN_POC_MODEL}: "
                f"model được lưu với {trained_sk}, môi trường hiện chạy {runtime_sk} (rủi ro lỗi unpickle Tree.__cinit__)."
            )
    else:
        model_status_code = "AVAILABLE"
        reason = "Khả dụng đầy đủ cho thử nghiệm nội bộ (INTERNAL_POC_ONLY — KHÔNG PHẢI mô hình production)."

    return {
        "dataset_id": dataset_id,
        "canonical_model_id": CANONICAL_GTZAN_POC_MODEL if dataset_id == "gtzan" else f"{dataset_id}_v2",
        "policy_disposition": "INTERNAL_POC_ONLY",
        "model_status_code": model_status_code,
        "promoted_to_production": False,
        "report_available": rep_present,
        "bundle_available": bundle_present,
        "available": available,
        "sklearn_compatible": sklearn_compatible,
        "trained_scikit_learn": trained_sk,
        "runtime_scikit_learn": runtime_sk,
        "reason": reason,
    }


def _augment_manifest_from_committed_metadata(
    ds_id: str,
    manifest: DatasetVerificationManifest,
) -> DatasetVerificationManifest:
    """Populate verified metadata-only counts when offline data/backup/ archives are omitted from Cloud."""
    if manifest.overall_status != "NOT_DOWNLOADED" or ds_id == "mtg_jamendo":
        return manifest

    mig = _safe_json(PROJECT_ROOT / "data" / "processed" / "migration" / ds_id / "migration_manifest.json") or {}
    saved_man = _safe_json(PROJECT_ROOT / "data" / "manifests" / f"{ds_id}_manifest.json") or {}
    rec = mig.get("reconciliation") or {}
    if not mig and not saved_man:
        return manifest

    if ds_id == "gtzan":
        discovered = int(rec.get("discovered", saved_man.get("track_count_metadata", 1000)))
        eligible = int(rec.get("eligible", 984))
        corrupt_cnt = int(rec.get("corrupt_failed", saved_man.get("audio_files_corrupted", 1)))
        dup_cnt = int(saved_man.get("duplicate_files_count", 14))
        tag_cnt = int(len(mig.get("eligible_class_distribution") or {}) or saved_man.get("tag_count", 10))
        sanitized_corrupt = []
        for item in saved_man.get("corrupted_files", []):
            if isinstance(item, dict):
                sanitized_corrupt.append(
                    {
                        "path": _sanitize_manifest_text(item.get("path", "")).split("data/backup/gtzan/")[-1],
                        "status": str(item.get("status", "FAIL_SOUNDFILE_DECODE")),
                        "error": _sanitize_manifest_text(item.get("error", "")),
                    }
                )
            else:
                sanitized_corrupt.append(
                    {
                        "path": _sanitize_manifest_text(str(item)).split("data/backup/gtzan/")[-1],
                        "status": "FAIL_SOUNDFILE_DECODE",
                        "error": "",
                    }
                )
        notes = [
            "Siêu dữ liệu & đối soát Schema v2 xác minh 984/1,000 bản ghi sạch đã di trú (35.03 MiB model/WAV thô ngoại tuyến; 0 tệp WAV trên Cloud).",
        ]
        return DatasetVerificationManifest(
            dataset_id="gtzan",
            verified_at_utc=str(mig.get("migrated_at_utc") or saved_man.get("verified_at_utc") or manifest.verified_at_utc),
            overall_status="METADATA_VERIFIED_AUDIO_MISSING",
            metadata_available=True,
            metadata_files=[],
            audio_available=False,
            audio_files_total=0,
            audio_files_valid=0,
            audio_files_corrupted=corrupt_cnt,
            duplicate_files_count=dup_cnt,
            track_count_metadata=discovered,
            track_count_usable=eligible,
            artist_count=None,
            tag_count=tag_cnt,
            sample_rate_distribution={},
            corrupted_files=sanitized_corrupt,
            duplicate_groups=[],
            leakage_warnings=list(mig.get("caveats") or saved_man.get("leakage_warnings") or []),
            notes=notes,
        )

    if ds_id == "fma_small":
        sub_cnt = int(
            rec.get(
                "discovered",
                (rec.get("subset_counts") or {}).get("small", saved_man.get("track_count_metadata", 8000)),
            )
        )
        return DatasetVerificationManifest(
            dataset_id="fma_small",
            verified_at_utc=str(mig.get("migrated_at_utc") or saved_man.get("verified_at_utc") or manifest.verified_at_utc),
            overall_status="METADATA_VERIFIED_AUDIO_MISSING",
            metadata_available=True,
            metadata_files=[],
            audio_available=False,
            audio_files_total=0,
            audio_files_valid=0,
            audio_files_corrupted=0,
            duplicate_files_count=0,
            track_count_metadata=sub_cnt,
            track_count_usable=int(saved_man.get("track_count_usable", sub_cnt)),
            artist_count=int(saved_man.get("artist_count", 2309)),
            tag_count=int(saved_man.get("tag_count", 8)),
            sample_rate_distribution={},
            corrupted_files=[],
            duplicate_groups=[],
            leakage_warnings=list(saved_man.get("leakage_warnings") or []),
            notes=["Siêu dữ liệu FMA Small (8,000 tracks) đã xác minh trong Git; 0 tệp MP3 cục bộ trên Cloud."],
        )

    if ds_id == "magnatagatune":
        discovered = int(rec.get("discovered", saved_man.get("track_count_metadata", 25863)))
        tagged = int(rec.get("tagged_clips", saved_man.get("track_count_usable", 21642)))
        return DatasetVerificationManifest(
            dataset_id="magnatagatune",
            verified_at_utc=str(mig.get("migrated_at_utc") or saved_man.get("verified_at_utc") or manifest.verified_at_utc),
            overall_status="METADATA_VERIFIED_AUDIO_MISSING",
            metadata_available=True,
            metadata_files=[],
            audio_available=False,
            audio_files_total=0,
            audio_files_valid=0,
            audio_files_corrupted=0,
            duplicate_files_count=0,
            track_count_metadata=discovered,
            track_count_usable=tagged,
            artist_count=int(saved_man.get("artist_count", 230)),
            tag_count=int(saved_man.get("tag_count", 188)),
            sample_rate_distribution={},
            corrupted_files=[],
            duplicate_groups=[],
            leakage_warnings=list(saved_man.get("leakage_warnings") or []),
            notes=["Siêu dữ liệu MagnaTagATune đã xác minh trong Git (HOLD pending audio & rights review; 0 MP3 cục bộ)."],
        )

    return manifest


def get_dataset_status_bundle() -> dict[str, Any]:
    """Return descriptors, manifests, capability matrix, and non-equated comparison DataFrame across all datasets."""
    raw_manifests = inspect_all_datasets(verify_audio=False)
    manifests = {
        ds_id: _augment_manifest_from_committed_metadata(ds_id, man)
        for ds_id, man in raw_manifests.items()
    }
    descriptors = {ds_id: get_adapter(ds_id).get_descriptor() for ds_id in list_dataset_ids()}
    summary_df = build_cross_dataset_summary_df(manifests)
    feature_status_map = get_backup_feature_status_map()
    gtzan_model_st = get_canonical_poc_model_status("gtzan")

    capabilities: dict[str, dict[str, Any]] = {}
    for ds_id in list_dataset_ids():
        man = manifests[ds_id]
        f_st = feature_status_map.get(ds_id, {})
        feat_avail = bool(f_st.get("cache_available"))
        model_avail = bool(gtzan_model_st["available"]) if ds_id == "gtzan" else False
        capabilities[ds_id] = {
            "metadata_available": bool(man.metadata_available),
            "audio_available": bool(man.audio_available and man.audio_files_valid > 0),
            "features_available": feat_avail,
            "model_available": model_avail,
            "synthetic_records": 0,
            "provenance_label": (
                "REAL DATA — INTERNAL_POC_ONLY"
                if (ds_id == "gtzan" and (feat_avail or man.audio_available))
                else ("METADATA_ONLY" if man.metadata_available else "UNAVAILABLE")
            ),
        }

    return {
        "dataset_ids": list_dataset_ids(),
        "descriptors": descriptors,
        "manifests": manifests,
        "summary_df": summary_df,
        "capabilities": capabilities,
        "poc_model_status": gtzan_model_st,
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
    """Load real saved ML evaluation report for dataset_id (canonical Schema v2 only; never silent legacy fallback)."""
    if experiments_root is None:
        v2_dir = PROJECT_ROOT / "models" / "experiments" / f"{dataset_id}_v2"
        v2_rep = v2_dir / "evaluation_report.json"
        if dataset_id == "gtzan":
            status = get_canonical_poc_model_status("gtzan")
            if not status["available"]:
                return None
            report = _safe_json(v2_rep)
            if report is None:
                return None
            report.setdefault("cross_taxonomy_caveat", _GTZAN_CROSS_TAXONOMY_CAVEAT_DEFAULT)
            report.setdefault(
                "deduplication_audit",
                {"unique_tracks_evaluated": int(report.get("total_clean_tracks", sum(report.get("split_sizes", {}).values())))},
            )
            prov_v2 = _safe_json(v2_dir / "model_provenance.json")
            err_v2 = _safe_json(v2_dir / "error_analysis.json")
            if prov_v2 is not None:
                report["provenance_v2"] = prov_v2
            if err_v2 is not None:
                report["error_analysis_v2"] = err_v2
            report["poc_model_status"] = status
            return report
        if v2_rep.is_file():
            report = _safe_json(v2_rep)
            if report is not None:
                return report
        # Never return legacy unversioned models/experiments/gtzan/ when experiments_root is None
        return None
    return load_saved_evaluation_report(dataset_id, experiments_root=experiments_root)


def get_ml_backend_availability() -> dict[str, dict[str, Any]]:
    """Return actual installation availability of scikit-learn, xgboost, and torch."""
    return check_optional_backends()


def get_unified_canonical_governance_summary(
    unified_dir: Path | None = None,
    fma_full_dir: Path | None = None,
) -> dict[str, Any] | None:
    """Load read-only Canonical Schema v2 unified manifest, reconciliation, quality, and FMA full metadata audit."""
    uni_root = Path(unified_dir) if unified_dir is not None else (PROJECT_ROOT / "data" / "processed" / "unified")
    fma_root = Path(fma_full_dir) if fma_full_dir is not None else (PROJECT_ROOT / "data" / "processed" / "migration" / "fma")

    manifest = _safe_json(uni_root / "dataset_manifest.json")
    if manifest is None:
        return None
    return {
        "dataset_manifest": manifest,
        "reconciliation": _safe_json(uni_root / "migration_reconciliation.json"),
        "quality_report": _safe_json(uni_root / "migration_quality_report.json"),
        "fma_full_manifest": _safe_json(fma_root / "migration_manifest.json"),
    }
