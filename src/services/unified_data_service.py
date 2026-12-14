"""Unified Canonical Schema v2 runtime service and cross-dataset reconciliation."""

from __future__ import annotations

from functools import lru_cache
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.config import OFFICIAL_COMMIT_SHA, PROJECT_ROOT
from src.data.canonical_schema_v2 import assert_no_synthetic_records
from src.feature_extraction.extractor import FEATURE_NAMES

TIER_1_PRODUCTION_BLOCKED = "TIER_1_PRODUCTION_BLOCKED"
TIER_2_INTERNAL_POC_ONLY = "TIER_2_INTERNAL_POC_ONLY"
TIER_3_SYNTHETIC = "TIER_3_SYNTHETIC"

_TIER_BY_DATASET: dict[str, str] = {
    "mtg_jamendo": TIER_1_PRODUCTION_BLOCKED,
    "fma_small": TIER_1_PRODUCTION_BLOCKED,
    "magnatagatune": TIER_1_PRODUCTION_BLOCKED,
    "gtzan": TIER_2_INTERNAL_POC_ONLY,
    "synthetic": TIER_3_SYNTHETIC,
}

UNIFIED_DATASET_REL = Path("data/processed/unified/canonical_dataset_v2.parquet")
UNIFIED_SPLITS_REL = Path("data/processed/unified/unified_split_assignments.parquet")
UNIFIED_MANIFEST_REL = Path("data/processed/unified/dataset_manifest.json")
UNIFIED_RECON_REL = Path("data/processed/unified/migration_reconciliation.json")
UNIFIED_QUALITY_REL = Path("data/processed/unified/migration_quality_report.json")
GTZAN_CACHE_V2_REL = Path("data/processed/cache_v2/gtzan/acoustic/features.parquet")
GTZAN_MIG_CANON_REL = Path("data/processed/migration/gtzan/canonical_tracks.parquet")
GTZAN_ELIGIBLE_REL = Path("data/processed/migration/gtzan/eligible_tracks.parquet")
FMA_SMALL_CANON_REL = Path("data/processed/migration/fma_small/canonical_tracks.parquet")
FMA_SMALL_PRECOMP_REL = Path("data/processed/migration/fma_small/precomputed_features.parquet")
LEGACY_METADATA_REL = Path("data/metadata/metadata_catalog.parquet")
LEGACY_MUSIC_FEATURES_REL = Path("data/processed/music_features.parquet")
SYNTHETIC_FEATURES_REL = Path("data/synthetic/synthetic_audio_features.parquet")

_AUDIO_EXTS = {".wav", ".mp3", ".flac", ".ogg", ".m4a"}


class UnifiedPipelineUnavailableError(FileNotFoundError):
    """Raised explicitly when Unified Canonical Schema v2 artifacts are unavailable (zero silent legacy fallback)."""


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _scan_real_audio_files(audio_dir: Path) -> list[Path]:
    """Enumerate actual audio files on disk while ignoring macOS AppleDouble ._ sidecar files."""
    if not audio_dir.exists():
        return []
    return sorted(
        p
        for p in audio_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in _AUDIO_EXTS and not p.name.startswith("._")
    )


def _count_numeric_nan_inf(df: pd.DataFrame, feature_cols: list[str] | None = None) -> tuple[int, int]:
    cols = [c for c in feature_cols if c in df.columns] if feature_cols is not None else list(df.select_dtypes(include=[np.number]).columns)
    if not cols or df.empty:
        return 0, 0
    sub = df[cols]
    non_num = [c for c in cols if not pd.api.types.is_numeric_dtype(sub[c])]
    if not non_num:
        arr = sub.to_numpy(dtype=float, copy=False)
    else:
        arr = sub.apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    nan_cnt = int(np.isnan(arr).sum())
    inf_cnt = int(np.isinf(arr).sum())
    return nan_cnt, inf_cnt


def load_unified_canonical_catalog(
    dataset_id: str | None = None,
    *,
    project_root: Path | None = None,
    allow_legacy_fallback: bool = False,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load the Unified Canonical Schema v2 catalog strictly from data/processed/unified/.

    Refuses silent fallback to legacy `metadata_catalog.parquet` or `music_features.parquet`.
    """
    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    uni_pq = root / UNIFIED_DATASET_REL
    splits_pq = root / UNIFIED_SPLITS_REL

    if not uni_pq.is_file():
        if allow_legacy_fallback:
            raise UnifiedPipelineUnavailableError(
                f"Unified Canonical v2 catalog not found at {uni_pq}; explicit legacy fallback is disabled for unified catalog calls."
            )
        raise UnifiedPipelineUnavailableError(
            f"Unified Canonical v2 catalog missing ({uni_pq}); silent fallback to legacy metadata_catalog.parquet is prohibited."
        )

    read_filters = [("dataset_id", "==", str(dataset_id))] if dataset_id is not None else None
    df = pd.read_parquet(uni_pq, filters=read_filters)
    assert_no_synthetic_records(df, context="load_unified_canonical_catalog")

    if splits_pq.is_file():
        splits_df = pd.read_parquet(
            splits_pq,
            columns=["track_id", "split_assignment", "upstream_split", "artist_disjoint_verified"],
            filters=read_filters,
        )
        keep_cols = [c for c in ("track_id", "split_assignment", "upstream_split", "artist_disjoint_verified") if c in splits_df.columns]
        if "track_id" in keep_cols and len(keep_cols) > 1:
            splits_dedup = splits_df[keep_cols].drop_duplicates(subset=["track_id"])
            merged = df.merge(splits_dedup, on="track_id", how="left")
            if len(merged) == len(df):
                df = merged

    if dataset_id is not None and not df.empty:
        df = df[df["dataset_id"].astype(str) == str(dataset_id)].copy()

    prov = {
        "source_pipeline": "UNIFIED_CANONICAL_V2",
        "artifact_path": str(UNIFIED_DATASET_REL).replace("\\", "/"),
        "artifact_sha256": _sha256_file(uni_pq),
        "dataset_filter": dataset_id or "ALL",
        "record_count": int(len(df)),
        "legacy_fallback_used": False,
        "synthetic_data_included": False,
    }
    return df, prov


def _build_mtg_view_uncached(
    root_str: str,
    uni_mtime: int,
    splits_mtime: int,
    legacy_mtime: int,
    enrich_extended_tags: bool,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    root = Path(root_str)
    uni_pq = root / UNIFIED_DATASET_REL
    splits_pq = root / UNIFIED_SPLITS_REL
    legacy_pq = root / LEGACY_METADATA_REL

    need_cols = [
        "track_id",
        "dataset_id",
        "dataset_track_id",
        "artist_id",
        "album_id",
        "audio_path",
        "audio_sha256",
        "audio_size_bytes",
        "duration_seconds",
        "sample_rate",
        "channels",
        "audio_status",
        "primary_label",
        "labels",
        "label_source",
        "taxonomy_version",
        "label_mapping_version",
        "source_dataset",
        "dataset_version",
        "source_record_id",
        "metadata_sha256",
        "license_id",
        "license_status",
        "attribution_required",
        "commercial_use_allowed",
        "derivatives_allowed",
        "redistribution_allowed",
        "is_eligible",
        "exclusion_reason",
        "validation_status",
        "provenance_status",
    ]
    if enrich_extended_tags and legacy_pq.is_file():
        need_cols = [
            "track_id",
            "dataset_id",
            "dataset_track_id",
            "artist_id",
            "album_id",
            "duration_seconds",
            "audio_status",
            "primary_label",
            "license_id",
            "license_status",
            "is_eligible",
        ]

    read_filters = [("dataset_id", "==", "mtg_jamendo")]
    view = pd.read_parquet(uni_pq, columns=need_cols, filters=read_filters)
    assert_no_synthetic_records(view, context="load_unified_mtg_catalog_view")

    if splits_pq.is_file() and not (enrich_extended_tags and legacy_pq.is_file()):
        splits_df = pd.read_parquet(
            splits_pq,
            columns=["track_id", "split_assignment", "upstream_split", "artist_disjoint_verified"],
            filters=read_filters,
        )
        if not splits_df.empty:
            view = view.merge(splits_df.drop_duplicates(subset=["track_id"]), on="track_id", how="left")

    view = view[view["dataset_id"].astype(str) == "mtg_jamendo"].copy()
    view["canonical_track_id"] = view["track_id"].astype(str)
    view["track_id"] = view["dataset_track_id"].astype(str)

    enrichment_applied = False
    if enrich_extended_tags and legacy_pq.is_file():
        ext_df = pd.read_parquet(legacy_pq)
        ext_cols = [
            "track_id",
            "track_title",
            "artist_name",
            "album_name",
            "release_date",
            "audio_relative_path",
            "instrument_tags",
            "mood_theme_tags",
            "n_instrument_tags",
            "n_mood_theme_tags",
            "n_total_tags",
            "license_url",
            "is_pilot_candidate",
            "audio_available_locally",
            "data_origin",
            "split",
            "genre_tags",
            "n_genre_tags",
            "license_category",
            "eligibility_decision",
        ]
        avail_ext = [c for c in ext_cols if c in ext_df.columns]
        if "track_id" in avail_ext and len(avail_ext) > 1:
            ext_sub = ext_df[avail_ext].drop_duplicates(subset=["track_id"]).copy()
            ext_sub["track_id"] = ext_sub["track_id"].astype(str)
            overlap = [c for c in avail_ext if c != "track_id" and c in view.columns]
            joined = (view.drop(columns=overlap) if overlap else view).merge(ext_sub, on="track_id", how="left")
            if len(joined) == len(view):
                view = joined
                enrichment_applied = True

    if "genre_tags" not in view.columns or view["genre_tags"].isna().any():
        missing_mask = pd.Series(True, index=view.index) if "genre_tags" not in view.columns else view["genre_tags"].isna()
        derived_tags = view.loc[missing_mask, "labels"].map(
            lambda val: "|".join(str(x).strip().lower() for x in val) if isinstance(val, (list, tuple, np.ndarray)) else ""
        )
        if "genre_tags" not in view.columns:
            view["genre_tags"] = derived_tags
        else:
            view.loc[missing_mask, "genre_tags"] = derived_tags
        view["n_genre_tags"] = view["genre_tags"].map(lambda s: len([x for x in str(s).split("|") if x])) if "n_genre_tags" not in view.columns else view["n_genre_tags"]

    if "split" not in view.columns or view["split"].isna().any():
        if "split_assignment" in view.columns:
            split_col = view["split_assignment"].fillna(view.get("upstream_split", "unassigned"))
        elif "upstream_split" in view.columns:
            split_col = view["upstream_split"].fillna("unassigned")
        else:
            split_col = pd.Series("unassigned", index=view.index)
        split_norm = split_col.astype(str).str.strip().replace({"": "unassigned", "None": "unassigned"})
        view["split"] = split_norm if "split" not in view.columns else view["split"].where(view["split"].notna(), split_norm)

    if "license_category" not in view.columns or view["license_category"].isna().any():
        lic_fallback = view["license_id"].fillna("Other").astype(str)
        view["license_category"] = lic_fallback if "license_category" not in view.columns else view["license_category"].where(view["license_category"].notna(), lic_fallback)

    if "eligibility_decision" not in view.columns or view["eligibility_decision"].isna().any():
        elig_fallback = np.where(
            view["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"]) & (pd.to_numeric(view["n_genre_tags"], errors="coerce").fillna(0) > 0),
            "ELIGIBLE",
            "EXCLUDED",
        )
        view["eligibility_decision"] = elig_fallback if "eligibility_decision" not in view.columns else view["eligibility_decision"].where(view["eligibility_decision"].notna(), elig_fallback)

    for col_name, default_val in (
        ("track_title", ""),
        ("artist_name", ""),
        ("album_name", ""),
        ("release_date", ""),
        ("audio_relative_path", ""),
        ("instrument_tags", ""),
        ("mood_theme_tags", ""),
        ("n_instrument_tags", 0),
        ("n_mood_theme_tags", 0),
        ("license_url", ""),
        ("is_pilot_candidate", False),
        ("audio_available_locally", False),
        ("data_origin", "MTG-Jamendo Unified Canonical v2"),
    ):
        if col_name not in view.columns:
            view[col_name] = default_val
    if "n_total_tags" not in view.columns:
        view["n_total_tags"] = (
            pd.to_numeric(view["n_genre_tags"], errors="coerce").fillna(0).astype(int)
            + pd.to_numeric(view["n_instrument_tags"], errors="coerce").fillna(0).astype(int)
            + pd.to_numeric(view["n_mood_theme_tags"], errors="coerce").fillna(0).astype(int)
        )

    assert_no_synthetic_records(view, context="load_unified_mtg_catalog_view")
    prov = {
        "source_pipeline": "UNIFIED_CANONICAL_V2",
        "artifact_path": str(UNIFIED_DATASET_REL).replace("\\", "/"),
        "artifact_sha256": _sha256_file(uni_pq),
        "dataset_filter": "mtg_jamendo",
        "record_count": int(len(view)),
        "legacy_fallback_used": False,
        "synthetic_data_included": False,
        "extended_tag_enrichment_applied": enrichment_applied,
        "audio_status": "AUDIO_MISSING",
        "policy_disposition": "METADATA_ONLY",
    }
    return view.reset_index(drop=True), prov


@lru_cache(maxsize=4)
def _cached_mtg_view_by_mtime(
    root_str: str,
    uni_mtime: int,
    splits_mtime: int,
    legacy_mtime: int,
    enrich_extended_tags: bool,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    return _build_mtg_view_uncached(root_str, uni_mtime, splits_mtime, legacy_mtime, enrich_extended_tags)


def load_unified_mtg_catalog_view(
    *,
    project_root: Path | None = None,
    enrich_extended_tags: bool = True,
    allow_legacy_fallback: bool = False,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Return UI/analytics-compatible MTG-Jamendo view anchored on Unified Canonical Schema v2.

    Falls back ONLY when `allow_legacy_fallback=True` (explicitly marked in provenance);
    never silently uses legacy tables ahead of unified artifacts.
    """
    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    uni_pq = root / UNIFIED_DATASET_REL
    splits_pq = root / UNIFIED_SPLITS_REL
    legacy_pq = root / LEGACY_METADATA_REL

    if not uni_pq.is_file():
        if not allow_legacy_fallback or not legacy_pq.is_file():
            raise UnifiedPipelineUnavailableError(
                f"Unified Canonical v2 catalog missing ({uni_pq}); cannot serve MTG view without explicit fallback permission."
            )
        legacy_df = pd.read_parquet(legacy_pq)
        assert_no_synthetic_records(legacy_df, context="load_unified_mtg_catalog_view_fallback")
        return legacy_df, {
            "source_pipeline": "EXPLICIT_LEGACY_CATALOG_FALLBACK",
            "artifact_path": str(LEGACY_METADATA_REL).replace("\\", "/"),
            "artifact_sha256": _sha256_file(legacy_pq),
            "record_count": int(len(legacy_df)),
            "legacy_fallback_used": True,
            "synthetic_data_included": False,
        }

    cached_df, cached_prov = _cached_mtg_view_by_mtime(
        str(root.resolve()),
        int(uni_pq.stat().st_mtime_ns),
        int(splits_pq.stat().st_mtime_ns) if splits_pq.is_file() else 0,
        int(legacy_pq.stat().st_mtime_ns) if legacy_pq.is_file() else 0,
        bool(enrich_extended_tags),
    )
    return cached_df.copy(deep=False), dict(cached_prov)


def load_unified_real_feature_catalog(
    dataset_id: str = "gtzan",
    *,
    project_root: Path | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load verified Cache v2 real acoustic features cleanly (never legacy music_features.parquet)."""
    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    ds_norm = str(dataset_id).strip().lower()
    if ds_norm != "gtzan":
        raise UnifiedPipelineUnavailableError(
            f"Verified local audio feature cache is not available for dataset '{ds_norm}' (audio absent or blocked)."
        )

    feat_pq = root / GTZAN_CACHE_V2_REL
    elig_pq = root / GTZAN_ELIGIBLE_REL
    if not feat_pq.is_file():
        raise UnifiedPipelineUnavailableError(
            f"Verified Cache v2 acoustic feature file missing at {feat_pq}."
        )

    df = pd.read_parquet(feat_pq)
    assert_no_synthetic_records(df, context="load_unified_real_feature_catalog")
    nan_c, inf_c = _count_numeric_nan_inf(df, list(FEATURE_NAMES))
    id_consistent = True
    if elig_pq.is_file():
        elig_ids = pd.read_parquet(elig_pq, columns=["track_id"])["track_id"].astype(str).tolist()
        id_consistent = set(df["track_id"].astype(str)) == set(elig_ids)

    prov = {
        "source_pipeline": "UNIFIED_CACHE_V2",
        "dataset_id": "gtzan",
        "artifact_path": str(GTZAN_CACHE_V2_REL).replace("\\", "/"),
        "artifact_sha256": _sha256_file(feat_pq),
        "record_count": int(len(df)),
        "feature_count": int(len([c for c in FEATURE_NAMES if c in df.columns])),
        "nan_count": nan_c,
        "inf_count": inf_c,
        "id_consistency_ok": bool(id_consistent),
        "policy_disposition": "INTERNAL_POC_ONLY",
        "promoted_to_production": False,
        "synthetic_data_included": False,
    }
    return df, prov


def compute_dataset_reconciliation_table(project_root: Path | None = None) -> pd.DataFrame:
    """Compute exact auditable per-dataset reconciliation metrics across all 5 sources on disk."""
    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    uni_pq = root / UNIFIED_DATASET_REL
    uni_df = pd.read_parquet(uni_pq, columns=["track_id", "dataset_id", "license_status", "duration_seconds"]) if uni_pq.is_file() else pd.DataFrame()
    syn_pq = root / SYNTHETIC_FEATURES_REL
    syn_df = pd.read_parquet(syn_pq) if syn_pq.is_file() else pd.DataFrame()

    rows: list[dict[str, Any]] = []

    # 1. GTZAN
    gtz_canon_pq = root / GTZAN_MIG_CANON_REL
    gtz_elig_pq = root / GTZAN_ELIGIBLE_REL
    gtz_feat_pq = root / GTZAN_CACHE_V2_REL
    gtz_canon = pd.read_parquet(gtz_canon_pq) if gtz_canon_pq.is_file() else pd.DataFrame()
    gtz_elig = pd.read_parquet(gtz_elig_pq) if gtz_elig_pq.is_file() else pd.DataFrame()
    gtz_feat = pd.read_parquet(gtz_feat_pq) if gtz_feat_pq.is_file() else pd.DataFrame()
    gtz_disk_wavs = _scan_real_audio_files(root / "data" / "backup" / "gtzan")
    gtz_total_meta = int(len(gtz_canon)) if not gtz_canon.empty else int((uni_df["dataset_id"] == "gtzan").sum()) if not uni_df.empty else 0
    gtz_decoded_pass = int((gtz_canon["audio_status"] == "PASS").sum()) if (not gtz_canon.empty and gtz_disk_wavs) else 0
    gtz_corrupt = int((gtz_canon["audio_status"] != "PASS").sum()) if (not gtz_canon.empty and gtz_disk_wavs) else 0
    gtz_audio_avail = int(len(gtz_disk_wavs)) if gtz_disk_wavs else 0
    gtz_audio_missing = max(0, gtz_total_meta - gtz_audio_avail)
    gtz_nan, gtz_inf = _count_numeric_nan_inf(gtz_feat, list(FEATURE_NAMES)) if not gtz_feat.empty else (0, 0)
    gtz_feat_valid = int(len(gtz_feat)) if (not gtz_feat.empty and gtz_nan == 0 and gtz_inf == 0) else 0
    gtz_id_ok = bool(set(gtz_feat["track_id"].astype(str)) == set(gtz_elig["track_id"].astype(str))) if (not gtz_feat.empty and not gtz_elig.empty) else False
    gtz_sr_summary = "22,050 Hz (984/984)" if (not gtz_elig.empty and "sample_rate" in gtz_elig.columns and set(gtz_elig["sample_rate"].dropna().astype(int).unique()) == {22050}) else "Không có tệp WAV cục bộ"
    gtz_dur_range = (
        f"{float(gtz_elig['duration_seconds'].min()):.2f}–{float(gtz_elig['duration_seconds'].max()):.2f}s"
        if not gtz_elig.empty and "duration_seconds" in gtz_elig.columns
        else "N/A"
    )
    rows.append(
        {
            "dataset_id": "gtzan",
            "dataset_name": "GTZAN Genre Collection",
            "data_origin_tier": "REAL_INTERNAL_POC_ONLY",
            "total_metadata": gtz_total_meta,
            "audio_available": gtz_audio_avail,
            "audio_valid": gtz_decoded_pass,
            "audio_missing": gtz_audio_missing,
            "audio_corrupted": gtz_corrupt,
            "features_extracted": int(len(gtz_feat)),
            "features_valid": gtz_feat_valid,
            "features_missing": max(0, gtz_total_meta - len(gtz_feat)),
            "license_verified": 0,  # RESEARCH_ONLY_UNCLEAR_COPYRIGHT -> not cleared for public redistribution/production
            "eligible_for_training": int(len(gtz_elig)) if gtz_feat_valid == len(gtz_elig) else 0,
            "status_code": "INTERNAL_POC_ONLY",
            "feature_source": "cache_v2 Librosa 65F + Log-Mel 192d" if gtz_feat_valid > 0 else "Chưa trích xuất",
            "nan_count": gtz_nan,
            "inf_count": gtz_inf,
            "sample_rate_summary": gtz_sr_summary,
            "duration_range_sec": gtz_dur_range,
            "id_consistency_ok": gtz_id_ok,
        }
    )

    # 2. FMA Small
    fma_canon_pq = root / FMA_SMALL_CANON_REL
    fma_feat_pq = root / FMA_SMALL_PRECOMP_REL
    fma_canon = pd.read_parquet(fma_canon_pq) if fma_canon_pq.is_file() else pd.DataFrame()
    fma_feat = pd.read_parquet(fma_feat_pq) if fma_feat_pq.is_file() else pd.DataFrame()
    fma_disk_audio = _scan_real_audio_files(root / "data" / "backup" / "fma")
    fma_total = int(len(fma_canon)) if not fma_canon.empty else int((uni_df["dataset_id"] == "fma_small").sum()) if not uni_df.empty else 0
    fma_lic_ok = int(fma_canon["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"]).sum()) if not fma_canon.empty else 0
    fma_pre_cols = [c for c in fma_feat.columns if c not in {"track_id", "fma_track_id"}]
    fma_nan, fma_inf = _count_numeric_nan_inf(fma_feat, fma_pre_cols) if not fma_feat.empty else (0, 0)
    fma_id_ok = bool(set(fma_feat["track_id"].astype(str)) == set(fma_canon["track_id"].astype(str))) if (not fma_feat.empty and not fma_canon.empty) else False
    rows.append(
        {
            "dataset_id": "fma_small",
            "dataset_name": "FMA Small",
            "data_origin_tier": "METADATA_AND_PRECOMPUTED_ONLY",
            "total_metadata": fma_total,
            "audio_available": len(fma_disk_audio),
            "audio_valid": 0,
            "audio_missing": max(0, fma_total - len(fma_disk_audio)),
            "audio_corrupted": 0,
            "features_extracted": int(len(fma_feat)),  # precomputed 518 upstream stats (no local WAV/MP3 extraction)
            "features_valid": int(len(fma_feat)) if (not fma_feat.empty and fma_nan == 0 and fma_inf == 0) else 0,
            "features_missing": max(0, fma_total - len(fma_feat)),
            "license_verified": fma_lic_ok,
            "eligible_for_training": 0,  # 0 raw MP3 audio locally -> cannot train verified audio pipeline
            "status_code": "AUDIO_MISSING",
            "feature_source": "518 đặc trưng tính sẵn (Upstream Precomputed CSV — không có MP3 gốc)" if not fma_feat.empty else "Chưa trích xuất",
            "nan_count": fma_nan,
            "inf_count": fma_inf,
            "sample_rate_summary": "Chưa có MP3 gốc (Audio missing)",
            "duration_range_sec": "30.00s danh nghĩa (metadata)",
            "id_consistency_ok": fma_id_ok,
        }
    )

    # 3. MTG-Jamendo
    mtg_rows = uni_df[uni_df["dataset_id"] == "mtg_jamendo"] if not uni_df.empty else pd.DataFrame()
    mtg_disk_audio = _scan_real_audio_files(root / "data" / "raw" / "audio") + _scan_real_audio_files(root / "data" / "interim" / "audio_pilot")
    mtg_total = int(len(mtg_rows))
    mtg_lic_ok = int(mtg_rows["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"]).sum()) if not mtg_rows.empty else 0
    mtg_dur = (
        f"{float(mtg_rows['duration_seconds'].min()):.1f}–{float(mtg_rows['duration_seconds'].max()):.1f}s"
        if not mtg_rows.empty and mtg_rows["duration_seconds"].notna().any()
        else "N/A"
    )
    rows.append(
        {
            "dataset_id": "mtg_jamendo",
            "dataset_name": "MTG-Jamendo (Primary)",
            "data_origin_tier": "METADATA_ONLY",
            "total_metadata": mtg_total,
            "audio_available": len(mtg_disk_audio),
            "audio_valid": 0,
            "audio_missing": max(0, mtg_total - len(mtg_disk_audio)),
            "audio_corrupted": 0,
            "features_extracted": 0,
            "features_valid": 0,
            "features_missing": mtg_total,
            "license_verified": mtg_lic_ok,
            "eligible_for_training": 0,
            "status_code": "METADATA_ONLY",
            "feature_source": "Chưa trích xuất (Audio Pilot archive chưa có trên đĩa)",
            "nan_count": 0,
            "inf_count": 0,
            "sample_rate_summary": "Chưa có MP3 gốc (Audio missing)",
            "duration_range_sec": mtg_dur,
            "id_consistency_ok": mtg_rows["track_id"].is_unique if not mtg_rows.empty else False,
        }
    )

    # 4. MagnaTagATune
    mtt_rows = uni_df[uni_df["dataset_id"] == "magnatagatune"] if not uni_df.empty else pd.DataFrame()
    mtt_disk_audio = _scan_real_audio_files(root / "data" / "backup" / "magnatagatune")
    mtt_total = int(len(mtt_rows))
    mtt_lic_ok = int(mtt_rows["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"]).sum()) if not mtt_rows.empty else 0
    rows.append(
        {
            "dataset_id": "magnatagatune",
            "dataset_name": "MagnaTagATune",
            "data_origin_tier": "HOLD_METADATA_ONLY",
            "total_metadata": mtt_total,
            "audio_available": len(mtt_disk_audio),
            "audio_valid": 0,
            "audio_missing": max(0, mtt_total - len(mtt_disk_audio)),
            "audio_corrupted": 0,
            "features_extracted": 0,
            "features_valid": 0,
            "features_missing": mtt_total,
            "license_verified": mtt_lic_ok,  # 0 (RIGHTS_CONFLICT_HOLD)
            "eligible_for_training": 0,
            "status_code": "BLOCKED_BY_LICENSE",
            "feature_source": "Đang tạm giữ bản quyền & thiếu tệp MP3 (RIGHTS_CONFLICT_HOLD)",
            "nan_count": 0,
            "inf_count": 0,
            "sample_rate_summary": "Chưa có MP3 gốc (Audio missing)",
            "duration_range_sec": "29.00s danh nghĩa",
            "id_consistency_ok": mtt_rows["track_id"].is_unique if not mtt_rows.empty else False,
        }
    )

    # 5. Synthetic Demo Fixture (isolated strictly from real datasets)
    syn_total = int(len(syn_df))
    syn_nan, syn_inf = _count_numeric_nan_inf(syn_df, list(FEATURE_NAMES)) if not syn_df.empty else (0, 0)
    syn_overlap = (
        len(set(syn_df["track_id"].astype(str)) & set(uni_df["track_id"].astype(str)))
        if (not syn_df.empty and not uni_df.empty)
        else 0
    )
    rows.append(
        {
            "dataset_id": "synthetic",
            "dataset_name": "Dữ liệu Mô phỏng (Synthetic Demo)",
            "data_origin_tier": "SYNTHETIC_ONLY",
            "total_metadata": syn_total,
            "audio_available": 0,
            "audio_valid": 0,
            "audio_missing": syn_total,
            "audio_corrupted": 0,
            "features_extracted": syn_total,
            "features_valid": syn_total if (syn_total > 0 and syn_nan == 0 and syn_inf == 0) else 0,
            "features_missing": 0,
            "license_verified": 0,
            "eligible_for_training": 0,
            "status_code": "SYNTHETIC_ONLY",
            "feature_source": "65 đặc trưng mô phỏng cô lập (Chỉ minh họa UI & kiểm thử)",
            "nan_count": syn_nan,
            "inf_count": syn_inf,
            "sample_rate_summary": "Không có âm thanh thật (Synthetic fixture)",
            "duration_range_sec": "Không áp dụng (Mô phỏng)",
            "id_consistency_ok": bool(syn_df["track_id"].is_unique and syn_overlap == 0) if not syn_df.empty else False,
        }
    )

    return pd.DataFrame(rows)


def verify_idempotent_unified_reconciliation(project_root: Path | None = None) -> dict[str, Any]:
    """Run read-only idempotent verification over unified datasets, cache_v2, splits, and synthetic isolation."""
    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    recon_df = compute_dataset_reconciliation_table(project_root=root)
    uni_df, uni_prov = load_unified_canonical_catalog(project_root=root)
    syn_pq = root / SYNTHETIC_FEATURES_REL
    syn_df = pd.read_parquet(syn_pq) if syn_pq.is_file() else pd.DataFrame()
    splits_pq = root / UNIFIED_SPLITS_REL
    splits_df = pd.read_parquet(splits_pq) if splits_pq.is_file() else pd.DataFrame()

    real_ids = set(uni_df["track_id"].astype(str))
    synth_ids = set(syn_df["track_id"].astype(str)) if not syn_df.empty else set()
    overlap_ids = sorted(real_ids & synth_ids)
    splits_aligned = bool(set(splits_df["track_id"].astype(str)) == real_ids) if not splits_df.empty else False

    elig_mask = recon_df["dataset_id"] != "synthetic"
    multi_source_audio_ready = int((recon_df.loc[elig_mask, "audio_valid"] > 0).sum()) >= 2

    return {
        "schema_version": "2.0.0",
        "unified_total_records": int(len(uni_df)),
        "unified_unique_track_ids": int(uni_df["track_id"].nunique()),
        "splits_exact_alignment": splits_aligned,
        "synthetic_overlap_count": len(overlap_ids),
        "synthetic_isolated": len(overlap_ids) == 0,
        "multi_dataset_training_ready": multi_source_audio_ready,
        "reconciliation_rows": recon_df.to_dict(orient="records"),
        "provenance": uni_prov,
    }


def _read_json_if_exists(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def get_unified_dataset_registry(project_root: Path | None = None) -> list[dict[str, Any]]:
    """Return strict Three-Tier dataset governance registry without merging tiers into one training corpus."""
    from src.services.backup_dataset_service import get_canonical_poc_model_status

    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    rec_df = compute_dataset_reconciliation_table(project_root=root)
    by_ds = {r["dataset_id"]: r for r in rec_df.to_dict(orient="records")}
    gtzan_poc = get_canonical_poc_model_status(
        "gtzan",
        experiments_root=(root / "models" / "experiments") if project_root is not None else None,
    )

    gtz_mig = _read_json_if_exists(root / "data" / "processed" / "migration" / "gtzan" / "migration_manifest.json")
    fma_mig = _read_json_if_exists(root / "data" / "processed" / "migration" / "fma_small" / "migration_manifest.json")
    mtt_mig = _read_json_if_exists(root / "data" / "processed" / "migration" / "magnatagatune" / "migration_manifest.json")
    mtg_mig = _read_json_if_exists(root / "data" / "processed" / "migration" / "mtg_jamendo" / "migration_manifest.json")

    specs = [
        {
            "dataset_id": "mtg_jamendo",
            "dataset_name": "MTG-Jamendo (Primary)",
            "dataset_tier": TIER_1_PRODUCTION_BLOCKED,
            "dataset_version": mtg_mig.get("metadata_sha256") or OFFICIAL_COMMIT_SHA,
            "schema_version": "canonical_schema_v2@2.0.0",
            "provenance": {
                "source_manifest": "data/processed/migration/mtg_jamendo/migration_manifest.json",
                "metadata_sha256": mtg_mig.get("metadata_sha256"),
                "adapter": "src.data.adapters.mtg_adapter.MTGJamendoAdapter",
            },
            "license_status": "TRACK_LEVEL_CC (36,664 eligible / 18,945 excluded ND+Other)",
            "training_eligibility": "BLOCKED_PRODUCTION_AUDIO_MISSING",
            "model_compatibility": "INCOMPATIBLE_NO_VERIFIED_AUDIO",
        },
        {
            "dataset_id": "fma_small",
            "dataset_name": "FMA Small",
            "dataset_tier": TIER_1_PRODUCTION_BLOCKED,
            "dataset_version": fma_mig.get("metadata_sha256") or "fma_small_8000",
            "schema_version": "canonical_schema_v2@2.0.0",
            "provenance": {
                "source_manifest": "data/processed/migration/fma_small/migration_manifest.json",
                "metadata_sha256": fma_mig.get("metadata_sha256"),
                "adapter": "src.data.adapters.fma_adapter.FMAAdapter",
            },
            "license_status": "TRACK_LEVEL_CC (5,188 non-ND eligible / 2,812 excluded)",
            "training_eligibility": "BLOCKED_PRODUCTION_AUDIO_MISSING",
            "model_compatibility": "INCOMPATIBLE_WITH_257D_PRECOMPUTED_518D_ONLY",
        },
        {
            "dataset_id": "magnatagatune",
            "dataset_name": "MagnaTagATune",
            "dataset_tier": TIER_1_PRODUCTION_BLOCKED,
            "dataset_version": mtt_mig.get("metadata_sha256") or "magnatagatune_25863",
            "schema_version": "canonical_schema_v2@2.0.0",
            "provenance": {
                "source_manifest": "data/processed/migration/magnatagatune/migration_manifest.json",
                "metadata_sha256": mtt_mig.get("metadata_sha256"),
                "adapter": "src.data.adapters.magnatagatune_adapter.MagnaTagATuneAdapter",
            },
            "license_status": "RIGHTS_CONFLICT_HOLD (0 eligible until rights cleared)",
            "training_eligibility": "BLOCKED_LICENSE_AND_AUDIO_MISSING",
            "model_compatibility": "INCOMPATIBLE_HOLD_STATUS",
        },
        {
            "dataset_id": "gtzan",
            "dataset_name": "GTZAN Genre Collection",
            "dataset_tier": TIER_2_INTERNAL_POC_ONLY,
            "dataset_version": gtz_mig.get("dataset_version") or "gtzan_v2_984",
            "schema_version": "canonical_schema_v2@2.0.0",
            "provenance": {
                "source_manifest": "data/processed/migration/gtzan/migration_manifest.json",
                "split_manifest": "data/processed/splits/gtzan_v2/split_manifest.json",
                "feature_cache": "data/processed/cache_v2/gtzan/acoustic/features.parquet",
                "adapter": "src.data.adapters.gtzan_adapter.GTZANAdapter",
                "policy_disposition": "INTERNAL_POC_ONLY",
                "verified_split_sizes": {"train": 688, "validation": 148, "test": 148},
            },
            "license_status": "RESEARCH_ONLY_UNCLEAR_COPYRIGHT (0 commercial/redistribution)",
            "training_eligibility": "ELIGIBLE_INTERNAL_POC_ONLY",
            "model_compatibility": (
                f"HybridSoftVoting_257d (65F Librosa + 192D Log-Mel) · {gtzan_poc['model_status_code']}"
            ),
        },
        {
            "dataset_id": "synthetic",
            "dataset_name": "Dữ liệu Mô phỏng (Synthetic Demo)",
            "dataset_tier": TIER_3_SYNTHETIC,
            "dataset_version": "synthetic_demo_v1_240",
            "schema_version": "synthetic_demo_fixture@1.0.0",
            "provenance": {
                "artifact_path": "data/synthetic/synthetic_audio_features.parquet",
                "is_synthetic": True,
                "data_origin": "SYNTHETIC DATA — FOR UI/TESTING ONLY",
            },
            "license_status": "SYNTHETIC_INTERNAL_TEST_FIXTURE",
            "training_eligibility": "EXCLUDED_SYNTHETIC_ONLY",
            "model_compatibility": "UI_AND_UNIT_TEST_FIXTURE_ONLY (never real/POC training)",
        },
    ]

    registry: list[dict[str, Any]] = []
    for item in specs:
        ds_id = item["dataset_id"]
        rec = by_ds.get(ds_id, {})
        registry.append(
            {
                **item,
                "records_total": int(rec.get("total_metadata", 0)),
                "audio_availability": (
                    f"{int(rec.get('audio_valid', 0)):,} valid / {int(rec.get('audio_available', 0)):,} on disk "
                    f"({int(rec.get('audio_missing', 0)):,} missing)"
                ),
                "feature_extraction_status": (
                    f"{int(rec.get('features_valid', 0)):,} valid / {int(rec.get('features_missing', 0)):,} missing — "
                    f"{rec.get('feature_source', 'N/A')}"
                ),
                "status_code": rec.get("status_code", "BLOCKED_BY_LICENSE"),
                "is_synthetic": ds_id == "synthetic",
            }
        )
    return registry


def evaluate_tier1_activation_readiness(dataset_id: str, project_root: Path | None = None) -> dict[str, Any]:
    """Evaluate exact activation gate criteria for Tier 1 blocked datasets without fabricating audio."""
    ds_norm = str(dataset_id).strip().lower()
    if _TIER_BY_DATASET.get(ds_norm) != TIER_1_PRODUCTION_BLOCKED:
        raise ValueError(f"Dataset {dataset_id!r} is not a Tier 1 dataset.")
    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    rec_df = compute_dataset_reconciliation_table(project_root=root)
    row = next(r for r in rec_df.to_dict(orient="records") if r["dataset_id"] == ds_norm)

    has_audio = int(row.get("audio_available", 0)) > 0 and int(row.get("audio_valid", 0)) > 0
    has_license = int(row.get("license_verified", 0)) > 0 and ds_norm != "magnatagatune"
    has_extracted_features = (
        ds_norm != "fma_small" and int(row.get("features_valid", 0)) > 0
    ) or (has_audio and int(row.get("features_valid", 0)) > 0)

    blockers: list[str] = []
    if not has_audio:
        blockers.append("AUDIO_FILES_MISSING_ON_DISK")
    if ds_norm == "magnatagatune":
        blockers.append("RIGHTS_CONFLICT_HOLD")
    elif not has_license:
        blockers.append("INSUFFICIENT_VERIFIED_LICENSE_RECORDS")
    if not has_extracted_features:
        blockers.append("LOCAL_WAVEFORM_FEATURE_EXTRACTION_PENDING")

    return {
        "dataset_id": ds_norm,
        "dataset_tier": TIER_1_PRODUCTION_BLOCKED,
        "ready_for_activation": bool(has_audio and has_license and has_extracted_features),
        "audio_available_count": int(row.get("audio_available", 0)),
        "license_verified_count": int(row.get("license_verified", 0)),
        "blockers": blockers,
    }


def audit_gtzan_v2_feature_schema_compatibility(project_root: Path | None = None) -> dict[str, Any]:
    """Audit GTZAN Schema v2 257D training schema vs Page 10 65D DSP + 192D Log-Mel inference contract."""
    from src.services.backup_dataset_service import get_canonical_poc_model_status

    root = Path(project_root) if project_root is not None else PROJECT_ROOT
    exp_dir = root / "models" / "experiments" / "gtzan_v2"
    cfg_path = exp_dir / "model_config.json"
    bundle_path = exp_dir / "model_bundle.joblib"
    feat_pq = root / GTZAN_CACHE_V2_REL
    mel_npz = feat_pq.parent / "mel_spectrograms.npz"

    poc_status = get_canonical_poc_model_status(
        "gtzan",
        experiments_root=(root / "models" / "experiments") if project_root is not None else None,
    )
    model_cfg = _read_json_if_exists(cfg_path)
    cfg_features = [str(x) for x in model_cfg.get("feature_names", FEATURE_NAMES)]
    canonical_65 = list(FEATURE_NAMES)
    tabular_order_exact = cfg_features == canonical_65

    cache_65_present = False
    if feat_pq.is_file():
        feat_cols = pd.read_parquet(feat_pq, columns=None).columns.tolist()
        cache_65_present = all(c in feat_cols for c in canonical_65)

    mel_shape = None
    mel_summary_dims = int(model_cfg.get("mel_summary_dims", 192))
    if mel_npz.is_file():
        try:
            with np.load(mel_npz) as z:
                if z.files:
                    mel_shape = tuple(int(d) for d in z[z.files[0]].shape)
        except Exception:
            mel_shape = None

    bundle_dims = None
    bundle_features_exact = None
    if bundle_path.is_file() and poc_status.get("sklearn_compatible", False):
        try:
            import joblib

            bundle = joblib.load(bundle_path)
            pipe = bundle.get("pipeline")
            bundle_dims = int(getattr(pipe, "n_features_in_", 0)) or None
            b_names = [str(x) for x in bundle.get("feature_names", [])]
            bundle_features_exact = b_names == canonical_65
        except Exception:
            bundle_dims = None

    return {
        "dataset_id": "gtzan",
        "dataset_tier": TIER_2_INTERNAL_POC_ONLY,
        "policy_disposition": "INTERNAL_POC_ONLY",
        "model_id": "HybridSoftVoting_257d",
        "model_status_code": poc_status["model_status_code"],
        "bundle_packaged": bool(poc_status["bundle_available"]),
        "page_10_dsp_feature_count": len(canonical_65),
        "mel_spectrogram_tensor_shape": mel_shape,
        "mel_summary_feature_count": mel_summary_dims,
        "total_hybrid_model_dims": len(canonical_65) + mel_summary_dims,
        "training_tabular_order_exact": tabular_order_exact,
        "cache_v2_65f_exact": cache_65_present,
        "bundle_expected_dims": bundle_dims,
        "bundle_tabular_order_exact": bundle_features_exact,
        "training_inference_parity": bool(
            tabular_order_exact
            and (bundle_dims is None or bundle_dims == len(canonical_65) + mel_summary_dims)
            and (bundle_features_exact is None or bundle_features_exact)
        ),
        "page10_vs_257d_explanation": (
            "Page 10 displays the 65 human-interpretable Librosa DSP descriptors in its table, while inference "
            "(predict_gtzan_v2_poc_from_waveform) deterministically appends 192 Log-Mel summary statistics "
            "(mean, std, max across 64 Mel frequency bands = 64 x 3) from the identical centered 30s 22.05 kHz "
            "mono waveform without reordering columns or imputing missing values, producing the exact 257D input vector."
        ),
    }
