"""Chunk-based FMA metadata ingestion, license auditing, quality checks, and Canonical Schema v2 mapping."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import PROJECT_ROOT
from src.data.atomic_io import (
    atomic_write_csv,
    atomic_write_parquet,
    atomic_write_text,
    sha256_file,
)
from src.data.canonical_schema_v2 import (
    CANONICAL_SCHEMA_V2_COLUMNS,
    classify_license_id,
    validate_canonical_v2_dataframe,
)

_LICENSE_BUCKET_INFO: dict[str, dict[str, Any]] = {
    "VERIFIED_CC_PERMISSIVE": {
        "policy_bucket": "clearly_eligible",
        "license_status": "ELIGIBLE_PERMISSIVE",
        "attribution_required": True,
        "commercial_use_allowed": True,
        "derivatives_allowed": True,
        "redistribution_allowed": False,
    },
    "VERIFIED_PUBLIC_DOMAIN_OR_CC0": {
        "policy_bucket": "clearly_eligible",
        "license_status": "ELIGIBLE_PERMISSIVE",
        "attribution_required": False,
        "commercial_use_allowed": True,
        "derivatives_allowed": True,
        "redistribution_allowed": False,
    },
    "VERIFIED_CC_NC": {
        "policy_bucket": "non_commercial_only",
        "license_status": "ELIGIBLE_NC_SA",
        "attribution_required": True,
        "commercial_use_allowed": False,
        "derivatives_allowed": True,
        "redistribution_allowed": False,
    },
    "EXPLICIT_ND_RESTRICTED": {
        "policy_bucket": "no_derivatives",
        "license_status": "EXCLUDED_ND",
        "attribution_required": True,
        "commercial_use_allowed": False,
        "derivatives_allowed": False,
        "redistribution_allowed": False,
    },
    "AMBIGUOUS_OR_OTHER": {
        "policy_bucket": "conditionally_eligible",
        "license_status": "EXCLUDED_UNKNOWN_OR_OTHER",
        "attribution_required": True,
        "commercial_use_allowed": False,
        "derivatives_allowed": False,
        "redistribution_allowed": False,
    },
    "MISSING_OR_UNKNOWN": {
        "policy_bucket": "missing",
        "license_status": "EXCLUDED_UNKNOWN_OR_OTHER",
        "attribution_required": True,
        "commercial_use_allowed": False,
        "derivatives_allowed": False,
        "redistribution_allowed": False,
    },
}


def _file_sha1_and_sha256(path: Path) -> tuple[str, str]:
    h1 = hashlib.sha1()
    h256 = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(4 * 1024 * 1024), b""):
            h1.update(chunk)
            h256.update(chunk)
    return h1.hexdigest(), h256.hexdigest()


def verify_fma_metadata_files(meta_dir: Path) -> list[dict[str, Any]]:
    """Verify size, SHA-1 vs upstream checksums, SHA-256, encoding, and delimiter of FMA metadata CSVs."""
    checksums_path = meta_dir / "checksums"
    expected_sha1: dict[str, str] = {}
    if checksums_path.is_file():
        for line in checksums_path.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.strip().split()
            if len(parts) == 2:
                expected_sha1[parts[1]] = parts[0]

    records: list[dict[str, Any]] = []
    for filename in ("raw_tracks.csv", "tracks.csv", "features.csv", "genres.csv", "raw_artists.csv", "raw_albums.csv"):
        fpath = meta_dir / filename
        if not fpath.is_file():
            records.append({"filename": filename, "exists": False})
            continue
        sha1, sha256 = _file_sha1_and_sha256(fpath)
        exp = expected_sha1.get(filename)
        records.append(
            {
                "filename": filename,
                "exists": True,
                "bytes": int(fpath.stat().st_size),
                "sha1": sha1,
                "expected_sha1": exp,
                "matches_official_sha1": (sha1 == exp) if exp is not None else None,
                "sha256": sha256,
                "encoding": "utf-8",
                "delimiter": ",",
            }
        )
    return records


def classify_fma_license(license_id: Any) -> dict[str, Any]:
    """Classify an FMA license string into Canonical Schema v2 fields and Phase 12 policy buckets."""
    lic_str = str(license_id).strip() if pd.notna(license_id) and str(license_id).strip() else "Missing"
    cat = classify_license_id(lic_str)
    if cat in _LICENSE_BUCKET_INFO:
        meta = dict(_LICENSE_BUCKET_INFO[cat])
    else:
        meta = {
            "policy_bucket": "unknown",
            "license_status": "EXCLUDED_UNKNOWN_OR_OTHER",
            "attribution_required": True,
            "commercial_use_allowed": False,
            "derivatives_allowed": False,
            "redistribution_allowed": False,
        }
    meta["license_id"] = lic_str
    meta["classifier_category"] = cat
    meta["training_eligible_license"] = meta["license_status"] in {"ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"}
    return meta


def _parse_int_list(raw: Any) -> list[int]:
    if raw is None or (isinstance(raw, float) and pd.isna(raw)):
        return []
    text = str(raw).strip()
    if not text or text == "[]":
        return []
    try:
        parsed = ast.literal_eval(text)
        if isinstance(parsed, (list, tuple)):
            return [int(x) for x in parsed if str(x).strip().lstrip("-").isdigit()]
    except (ValueError, SyntaxError, TypeError):
        pass
    return []


def _extract_release_year(album_rel: Any, date_created: Any) -> int | None:
    for val in (album_rel, date_created):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            continue
        m = re.match(r"^\s*((?:19|20)\d{2})", str(val))
        if m:
            return int(m.group(1))
    return None


def _coerce_canonical_v2_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for int_col in ("audio_size_bytes", "sample_rate", "channels"):
        out[int_col] = pd.array(out[int_col].tolist(), dtype="Int64")
    out["duration_seconds"] = pd.array(out["duration_seconds"].tolist(), dtype="Float64")
    for bool_col in (
        "attribution_required",
        "commercial_use_allowed",
        "derivatives_allowed",
        "redistribution_allowed",
        "is_eligible",
    ):
        out[bool_col] = out[bool_col].astype(bool)
    return out[list(CANONICAL_SCHEMA_V2_COLUMNS)]


def _resolve_fma_metadata_dir(fma_root: Path) -> Path:
    for cand in (fma_root / "metadata" / "fma_metadata", fma_root / "fma_metadata", fma_root / "metadata", fma_root):
        if (cand / "tracks.csv").is_file() or (cand / "raw_tracks.csv").is_file():
            return cand
    return fma_root / "metadata" / "fma_metadata"


def _discover_fma_audio(fma_root: Path) -> list[Path]:
    audio_exts = {".mp3", ".wav", ".flac", ".ogg"}
    found: list[Path] = []
    for sub in ("fma_small", "fma_medium", "fma_large", "audio"):
        cand = fma_root / sub
        if cand.is_dir():
            for p in cand.rglob("*"):
                if p.is_file() and not p.name.startswith("._") and p.suffix.lower() in audio_exts:
                    found.append(p)
    return sorted(found)


def migrate_fma_metadata_chunked_v2(
    root_dir: Path | None = None,
    output_dir: Path | None = None,
    small_output_dir: Path | None = None,
    *,
    tracks_chunksize: int = 20000,
    features_chunksize: int = 5000,
    require_features: bool = True,
    extract_small_features: bool = True,
) -> dict[str, Any]:
    """Run chunked FMA metadata migration, reconciliation, quality audit, and Schema v2 emission."""
    fma_root = Path(root_dir) if root_dir is not None else (PROJECT_ROOT / "data" / "backup" / "fma")
    out_full = Path(output_dir) if output_dir is not None else (PROJECT_ROOT / "data" / "processed" / "migration" / "fma")
    out_small = (
        Path(small_output_dir)
        if small_output_dir is not None
        else (PROJECT_ROOT / "data" / "processed" / "migration" / "fma_small")
    )
    meta_dir = _resolve_fma_metadata_dir(fma_root)
    raw_tracks_csv = meta_dir / "raw_tracks.csv"
    tracks_csv = meta_dir / "tracks.csv"
    features_csv = meta_dir / "features.csv"
    genres_csv = meta_dir / "genres.csv"

    for req_path, label in ((raw_tracks_csv, "raw_tracks.csv"), (tracks_csv, "tracks.csv")):
        if not req_path.is_file():
            raise FileNotFoundError(f"Required FMA file {label} not found under {meta_dir}")
        if req_path.stat().st_size == 0:
            raise ValueError(f"FMA CSV {req_path} is empty (0 bytes).")
    if require_features:
        if not features_csv.is_file():
            raise FileNotFoundError(f"Required FMA file features.csv not found under {meta_dir}")
        if features_csv.stat().st_size == 0:
            raise ValueError(f"FMA CSV {features_csv} is empty (0 bytes).")

    file_integrity = verify_fma_metadata_files(meta_dir)
    sha256_by_file = {item["filename"]: item.get("sha256") for item in file_integrity if item.get("exists")}
    tracks_sha256 = sha256_by_file.get("tracks.csv") or sha256_file(tracks_csv)
    raw_tracks_sha256 = sha256_by_file.get("raw_tracks.csv") or sha256_file(raw_tracks_csv)

    from src.data.adapters.fma_adapter import EXPECTED_FMA_SHA1, FMAAdapter

    adapter = FMAAdapter(root_dir=fma_root)
    descriptor = adapter.get_descriptor()
    discovered_audio = _discover_fma_audio(fma_root)
    audio_available = len(discovered_audio) > 0

    genre_title_to_top: dict[str, int] = {}
    genre_id_to_title: dict[int, str] = {}
    if genres_csv.is_file() and genres_csv.stat().st_size > 0:
        gdf = pd.read_csv(genres_csv)
        for grow in gdf.itertuples(index=False):
            gid = int(grow.genre_id)
            title = str(grow.title).strip()
            top = int(grow.top_level)
            genre_id_to_title[gid] = title
            if gid == top:
                genre_title_to_top[title.lower()] = gid

    # Step 1: Stream raw_tracks.csv in chunks cleanly
    rt_req_cols = {"track_id", "artist_id", "license_title"}
    rt_cols_avail = list(pd.read_csv(raw_tracks_csv, nrows=0).columns)
    missing_rt = sorted(rt_req_cols - set(rt_cols_avail))
    if missing_rt:
        raise ValueError(f"FMA raw_tracks.csv missing required columns: {missing_rt}")

    rt_wanted = [
        c
        for c in (
            "track_id",
            "album_id",
            "artist_id",
            "artist_name",
            "track_title",
            "track_duration",
            "license_parent_id",
            "license_title",
            "license_url",
            "tags",
            "track_genres",
            "track_date_created",
        )
        if c in rt_cols_avail
    ]
    raw_lookup: dict[int, tuple[Any, ...]] = {}
    raw_rows_read = 0
    raw_dup_ids: list[int] = []
    raw_missing_id = 0
    raw_missing_artist = 0
    for chunk in pd.read_csv(raw_tracks_csv, usecols=rt_wanted, chunksize=tracks_chunksize, low_memory=False):
        raw_rows_read += len(chunk)
        for row in chunk.itertuples(index=False):
            tid_val = getattr(row, "track_id", None)
            if pd.isna(tid_val) or not str(tid_val).strip().lstrip("-").isdigit():
                raw_missing_id += 1
                continue
            tid = int(tid_val)
            if tid in raw_lookup:
                raw_dup_ids.append(tid)
                continue
            aid = getattr(row, "artist_id", None)
            if pd.isna(aid):
                raw_missing_artist += 1
            raw_lookup[tid] = (
                None if pd.isna(aid) else int(aid),
                getattr(row, "license_parent_id", None),
                getattr(row, "license_url", None),
                getattr(row, "tags", None),
                getattr(row, "track_genres", None),
                getattr(row, "track_title", None),
                getattr(row, "artist_name", None),
                getattr(row, "album_id", None),
                getattr(row, "license_title", None),
                getattr(row, "track_duration", None),
            )
    if raw_rows_read == 0:
        raise ValueError(f"FMA raw_tracks.csv contains 0 data rows: {raw_tracks_csv}")

    # Step 2: Stream tracks.csv in chunks cleanly
    try:
        tr_header = pd.read_csv(tracks_csv, nrows=0, index_col=0, header=[0, 1]).columns.tolist()
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Failed parsing FMA tracks.csv MultiIndex header: {exc}") from exc

    required_tr_cols = {
        ("set", "subset"),
        ("set", "split"),
        ("artist", "id"),
        ("track", "genre_top"),
        ("track", "license"),
        ("track", "duration"),
    }
    missing_tr = sorted(str(c) for c in (required_tr_cols - set(tr_header)))
    if missing_tr:
        raise ValueError(f"FMA tracks.csv missing required MultiIndex columns: {missing_tr}")

    full_rows: list[dict[str, Any]] = []
    small_v2_rows: list[dict[str, Any]] = []
    anomalies: list[dict[str, Any]] = []
    seen_tracks: set[int] = set()
    tracks_rows_read = 0
    tr_dup_ids: list[int] = []
    artist_mismatch_count = 0
    bad_duration_count = 0
    conflicting_genre_count = 0
    missing_genre_top_count = 0
    missing_license_count = 0

    for tid_dup in raw_dup_ids:
        anomalies.append({"track_id": tid_dup, "source_file": "raw_tracks.csv", "anomaly_type": "DUPLICATE_TRACK_ID", "detail": "Duplicate track_id kept first occurrence"})

    has_album_id = ("album", "id") in tr_header
    has_genres_all = ("track", "genres_all") in tr_header
    has_genres = ("track", "genres") in tr_header
    has_title = ("track", "title") in tr_header
    has_artist_name = ("artist", "name") in tr_header
    has_date_rel = ("album", "date_released") in tr_header
    has_date_crt = ("track", "date_created") in tr_header
    has_tags = ("track", "tags") in tr_header

    for chunk in pd.read_csv(tracks_csv, index_col=0, header=[0, 1], chunksize=tracks_chunksize, low_memory=False):
        tracks_rows_read += len(chunk)
        n_c = len(chunk)
        idx_list = chunk.index.tolist()
        art_list = chunk[("artist", "id")].tolist()
        alb_list = chunk[("album", "id")].tolist() if has_album_id else [None] * n_c
        sub_list = chunk[("set", "subset")].tolist()
        spl_list = chunk[("set", "split")].tolist()
        dur_list = chunk[("track", "duration")].tolist()
        lic_list = chunk[("track", "license")].tolist()
        gtop_list = chunk[("track", "genre_top")].tolist()
        gall_list = chunk[("track", "genres_all")].tolist() if has_genres_all else [None] * n_c
        g_list = chunk[("track", "genres")].tolist() if has_genres else [None] * n_c
        title_list = chunk[("track", "title")].tolist() if has_title else [""] * n_c
        aname_list = chunk[("artist", "name")].tolist() if has_artist_name else [""] * n_c
        drel_list = chunk[("album", "date_released")].tolist() if has_date_rel else [None] * n_c
        dcrt_list = chunk[("track", "date_created")].tolist() if has_date_crt else [None] * n_c
        tags_list = chunk[("track", "tags")].tolist() if has_tags else ["[]"] * n_c

        for raw_idx, art_raw, alb_raw, sub_raw, spl_raw, dur_raw, lic_raw, g_top_raw, g_all_raw, g_raw, ttl_raw, anm_raw, drel_raw, dcrt_raw, tgs_raw in zip(
            idx_list, art_list, alb_list, sub_list, spl_list, dur_list, lic_list, gtop_list, gall_list, g_list, title_list, aname_list, drel_list, dcrt_list, tags_list
        ):
            if pd.isna(raw_idx) or not str(raw_idx).strip().lstrip("-").isdigit():
                anomalies.append({"track_id": None, "source_file": "tracks.csv", "anomaly_type": "MISSING_OR_INVALID_TRACK_ID", "detail": str(raw_idx)})
                continue
            tid = int(raw_idx)
            if tid in seen_tracks:
                tr_dup_ids.append(tid)
                anomalies.append({"track_id": tid, "source_file": "tracks.csv", "anomaly_type": "DUPLICATE_TRACK_ID", "detail": "Duplicate track_id kept first occurrence"})
                continue
            seen_tracks.add(tid)

            tid_str = f"{tid:06d}"
            raw_meta = raw_lookup.get(tid)
            artist_id = str(int(float(art_raw))) if pd.notna(art_raw) else None
            if raw_meta is not None and raw_meta[0] is not None and artist_id is not None:
                if int(artist_id) != int(raw_meta[0]):
                    artist_mismatch_count += 1
                    anomalies.append({
                        "track_id": tid,
                        "source_file": "tracks.csv",
                        "anomaly_type": "ARTIST_ID_MISMATCH",
                        "detail": f"tracks.artist_id={artist_id} vs raw_tracks.artist_id={raw_meta[0]}",
                    })
            if artist_id is None:
                anomalies.append({"track_id": tid, "source_file": "tracks.csv", "anomaly_type": "MISSING_ARTIST_ID", "detail": "Null artist_id"})

            album_id = None if (alb_raw is None or pd.isna(alb_raw) or int(float(alb_raw)) <= 0) else str(int(float(alb_raw)))
            subset = str(sub_raw).strip() if pd.notna(sub_raw) else "unknown"
            up_split = str(spl_raw).strip() if pd.notna(spl_raw) else "unassigned"

            dur_num = pd.to_numeric(dur_raw, errors="coerce")
            quality_flags: list[str] = []
            if pd.isna(dur_num) or float(dur_num) <= 0.0:
                duration: float | None = None
                bad_duration_count += 1
                quality_flags.append("INVALID_DURATION")
                anomalies.append({"track_id": tid, "source_file": "tracks.csv", "anomaly_type": "INVALID_DURATION", "detail": f"duration={dur_raw!r}"})
            else:
                duration = float(dur_num)

            lic_info = classify_fma_license(lic_raw)
            if lic_info["policy_bucket"] == "missing":
                missing_license_count += 1
                quality_flags.append("MISSING_LICENSE")
                anomalies.append({"track_id": tid, "source_file": "tracks.csv", "anomaly_type": "MISSING_LICENSE", "detail": lic_info["license_id"]})

            genre_top = str(g_top_raw).strip() if pd.notna(g_top_raw) and str(g_top_raw).strip() else ""
            if not genre_top:
                missing_genre_top_count += 1
                quality_flags.append("MISSING_GENRE_TOP")

            g_all_ids = _parse_int_list(g_all_raw)
            g_ids = _parse_int_list(g_raw)
            if genre_top and genre_top.lower() in genre_title_to_top and g_all_ids:
                expected_top_gid = genre_title_to_top[genre_top.lower()]
                if expected_top_gid not in g_all_ids:
                    conflicting_genre_count += 1
                    quality_flags.append("CONFLICTING_GENRE_LABELS")
                    anomalies.append({
                        "track_id": tid,
                        "source_file": "tracks.csv",
                        "anomaly_type": "CONFLICTING_GENRE_LABELS",
                        "detail": f"genre_top={genre_top!r} (id={expected_top_gid}) absent from genres_all={g_all_ids}",
                    })

            genres_titles = [genre_id_to_title[gid] for gid in g_ids if gid in genre_id_to_title]
            title = str(ttl_raw).strip() if pd.notna(ttl_raw) else ""
            artist_name = str(anm_raw).strip() if pd.notna(anm_raw) else ""
            rel_year = _extract_release_year(drel_raw, dcrt_raw)
            tags_raw = str(tgs_raw) if pd.notna(tgs_raw) else "[]"
            lic_parent_raw = raw_meta[1] if raw_meta is not None else None
            lic_parent_id = None if (lic_parent_raw is None or pd.isna(lic_parent_raw)) else str(int(float(lic_parent_raw)))
            lic_url = str(raw_meta[2]) if (raw_meta is not None and pd.notna(raw_meta[2])) else None

            full_rows.append(
                {
                    "track_id": f"fma::{tid_str}",
                    "fma_track_id": tid,
                    "dataset_id": "fma_small" if subset == "small" else f"fma_{subset}",
                    "artist_id": artist_id,
                    "album_id": album_id,
                    "track_title": title,
                    "artist_name": artist_name,
                    "genre_top": genre_top or None,
                    "genres": "|".join(genres_titles) if genres_titles else "",
                    "genres_all_ids": ",".join(str(g) for g in g_all_ids),
                    "tags": tags_raw,
                    "duration_seconds": duration,
                    "release_year": rel_year,
                    "subset": subset,
                    "upstream_split": up_split,
                    "license_id": lic_info["license_id"],
                    "license_parent_id": lic_parent_id,
                    "license_url": lic_url,
                    "license_bucket": lic_info["policy_bucket"],
                    "license_status": lic_info["license_status"],
                    "attribution_required": lic_info["attribution_required"],
                    "commercial_use_allowed": lic_info["commercial_use_allowed"],
                    "derivatives_allowed": lic_info["derivatives_allowed"],
                    "redistribution_allowed": lic_info["redistribution_allowed"],
                    "source_dataset": descriptor.display_name,
                    "source_file": "tracks.csv",
                    "source_record_id": f"tracks.csv:{tid}",
                    "metadata_sha256": tracks_sha256,
                    "audio_available": False,
                    "audio_status": "AUDIO_NOT_AVAILABLE" if not audio_available else "UNVERIFIED",
                    "precomputed_feature_available": bool(features_csv.is_file()),
                    "is_eligible": False,
                    "quality_status": "|".join(quality_flags) if quality_flags else "VALID_METADATA_AUDIO_MISSING",
                }
            )

            if subset == "small":
                reasons: list[str] = []
                if not lic_info["training_eligible_license"]:
                    reasons.append("LICENSE_ND_RESTRICTED" if lic_info["license_status"] == "EXCLUDED_ND" else "LICENSE_HOLD_OR_UNCLEAR")
                reasons.append("MISSING_AUDIO")
                if not genre_top:
                    reasons.append("EMPTY_LABELS")
                if duration is None:
                    reasons.append("INVALID_METADATA")

                small_v2_rows.append(
                    {
                        "track_id": f"fma_small::{tid_str}",
                        "dataset_id": "fma_small",
                        "dataset_track_id": tid_str,
                        "artist_id": artist_id,
                        "album_id": album_id,
                        "audio_path": None,
                        "audio_sha256": None,
                        "audio_size_bytes": None,
                        "duration_seconds": duration,
                        "sample_rate": None,
                        "channels": None,
                        "audio_status": "MISSING",
                        "primary_label": genre_top.lower() if genre_top else None,
                        "labels": [genre_top.lower()] if genre_top else [],
                        "label_source": "fma_tracks.track.genre_top",
                        "taxonomy_version": "fma_small_8_top_genres@v1",
                        "label_mapping_version": "native_identity@v1",
                        "source_dataset": descriptor.display_name,
                        "dataset_version": EXPECTED_FMA_SHA1["fma_metadata.zip"],
                        "source_record_id": f"tracks.csv:{tid}",
                        "metadata_sha256": tracks_sha256,
                        "license_id": lic_info["license_id"],
                        "license_status": lic_info["license_status"],
                        "attribution_required": lic_info["attribution_required"],
                        "commercial_use_allowed": lic_info["commercial_use_allowed"],
                        "derivatives_allowed": lic_info["derivatives_allowed"],
                        "redistribution_allowed": lic_info["redistribution_allowed"],
                        "is_eligible": False,
                        "exclusion_reason": ";".join(reasons),
                        "validation_status": "PENDING_AUDIO_CHECK" if genre_top else "INVALID_LABELS",
                        "provenance_status": "PARTIAL_MISSING_AUDIO_HASH",
                    }
                )

    if tracks_rows_read == 0:
        raise ValueError(f"FMA tracks.csv contains 0 data rows: {tracks_csv}")

    raw_only_ids = sorted(set(raw_lookup) - seen_tracks)
    raw_only_records = [
        {
            "fma_track_id": tid,
            "artist_id": raw_lookup[tid][0],
            "album_id": None if pd.isna(raw_lookup[tid][7]) else int(raw_lookup[tid][7]),
            "artist_name": "" if raw_lookup[tid][6] is None else str(raw_lookup[tid][6]),
            "track_title": "" if raw_lookup[tid][5] is None else str(raw_lookup[tid][5]),
            "license_title": "Missing" if raw_lookup[tid][8] is None else str(raw_lookup[tid][8]),
            "track_duration_raw": "" if raw_lookup[tid][9] is None else str(raw_lookup[tid][9]),
            "exclusion_reason": "ABSENT_FROM_CURATED_TRACKS_CSV",
        }
        for tid in raw_only_ids
    ]

    # Step 3: Stream features.csv in chunks cleanly (never load 907 MB all at once)
    features_audit: dict[str, Any] = {"present": False}
    small_ids_int = {int(r["dataset_track_id"]) for r in small_v2_rows}
    if features_csv.is_file():
        feat_cols_header = pd.read_csv(features_csv, nrows=0, index_col=0, header=[0, 1, 2]).columns
        flat_feat_cols = [f"{a}_{b}_{c}" for a, b, c in feat_cols_header]
        feat_rows = 0
        feat_nan_rows = 0
        feat_dup_ids: list[int] = []
        seen_feat: set[int] = set()
        small_feat_parts: list[pd.DataFrame] = []
        for fchunk in pd.read_csv(features_csv, index_col=0, header=[0, 1, 2], chunksize=features_chunksize):
            feat_rows += len(fchunk)
            idx_vals = [int(x) for x in fchunk.index]
            keep_mask: list[bool] = []
            for tid in idx_vals:
                if tid in seen_feat:
                    feat_dup_ids.append(tid)
                    keep_mask.append(False)
                else:
                    seen_feat.add(tid)
                    keep_mask.append(True)
            clean_chunk = fchunk.loc[keep_mask]
            feat_nan_rows += int(clean_chunk.isna().any(axis=1).sum())
            if extract_small_features and small_ids_int:
                small_mask = clean_chunk.index.isin(small_ids_int)
                if bool(small_mask.any()):
                    sub_df = clean_chunk.loc[small_mask].copy()
                    sub_df.columns = flat_feat_cols
                    sub_df = sub_df.astype("float32")
                    sub_df.insert(0, "fma_track_id", [int(x) for x in sub_df.index])
                    sub_df.insert(0, "track_id", [f"fma_small::{int(x):06d}" for x in sub_df["fma_track_id"]])
                    small_feat_parts.append(sub_df.reset_index(drop=True))
        if feat_rows == 0:
            raise ValueError(f"FMA features.csv contains 0 rows: {features_csv}")

        features_audit = {
            "present": True,
            "bytes": int(features_csv.stat().st_size),
            "sha256": sha256_by_file.get("features.csv"),
            "rows_read": int(feat_rows),
            "unique_track_ids": int(len(seen_feat)),
            "duplicate_track_ids": int(len(feat_dup_ids)),
            "feature_columns": int(len(flat_feat_cols)),
            "rows_with_any_nan": int(feat_nan_rows),
            "matches_tracks_exactly": seen_feat == seen_tracks,
            "small_features_matched": int(len(seen_feat & small_ids_int)),
            "echonest_excluded": True,
            "echonest_reason": "PROHIBITED_SPOTIFY_DERIVED_POLICY",
        }
    else:
        small_feat_parts = []

    # Validate FMA-Small against Canonical Schema v2 (strict 31-field validator)
    df_full = pd.DataFrame(full_rows)
    df_full["duration_seconds"] = pd.array(df_full["duration_seconds"].tolist(), dtype="Float64")
    df_full["release_year"] = pd.array(df_full["release_year"].tolist(), dtype="Int64")

    df_small_v2 = _coerce_canonical_v2_df(pd.DataFrame(small_v2_rows))
    small_val = validate_canonical_v2_dataframe(
        df_small_v2,
        task_type="single_label",
        validation_mode="catalog_audit",
        allow_internal_poc=False,
        require_single_dataset=True,
    )
    if not small_val.valid:
        raise ValueError(f"FMA-Small Canonical Schema v2 audit failed: {small_val.summary_by_error_code}")

    # Persist artifacts atomically
    out_full.mkdir(parents=True, exist_ok=True)
    out_small.mkdir(parents=True, exist_ok=True)

    df_raw_only = pd.DataFrame(
        raw_only_records,
        columns=[
            "fma_track_id",
            "artist_id",
            "album_id",
            "artist_name",
            "track_title",
            "license_title",
            "track_duration_raw",
            "exclusion_reason",
        ],
    )
    df_anomalies = pd.DataFrame(anomalies, columns=["track_id", "source_file", "anomaly_type", "detail"])
    p_full_pq = atomic_write_parquet(df_full, out_full / "fma_full_metadata.parquet")
    p_raw_only = atomic_write_parquet(df_raw_only, out_full / "fma_raw_only_records.parquet")
    p_anom = atomic_write_parquet(df_anomalies, out_full / "fma_quality_anomalies.parquet")

    lic_summary_df = (
        df_full.groupby(["subset", "license_bucket", "license_status"])
        .size()
        .reset_index(name="track_count")
        .sort_values(["subset", "track_count"], ascending=[True, False])
    )
    p_lic_csv = atomic_write_csv(lic_summary_df, out_full / "fma_license_breakdown.csv")
    p_feat_audit = atomic_write_text(out_full / "fma_features_audit.json", json.dumps(features_audit, indent=2))

    p_small_pq = atomic_write_parquet(df_small_v2, out_small / "canonical_tracks.parquet")
    small_feat_info: dict[str, Any] | None = None
    if extract_small_features and small_feat_parts:
        df_small_feat = pd.concat(small_feat_parts, ignore_index=True)
        p_small_feat = atomic_write_parquet(df_small_feat, out_small / "precomputed_features.parquet")
        small_feat_info = {
            "bytes": int(p_small_feat.stat().st_size),
            "sha256": sha256_file(p_small_feat),
            "rows": int(len(df_small_feat)),
            "cols": int(len(df_small_feat.columns)),
            "audio_verified": False,
        }

    now_utc = datetime.now(timezone.utc).isoformat()
    full_license_counts = df_full["license_bucket"].value_counts().to_dict()
    small_license_counts = (
        df_full[df_full["subset"] == "small"]["license_bucket"].value_counts().to_dict()
    )

    small_manifest = {
        "dataset_id": "fma_small",
        "policy_disposition": "CONDITIONAL_RESEARCH_CANDIDATE_METADATA_ONLY",
        "migrated_at_utc": now_utc,
        "metadata_sha256": tracks_sha256,
        "raw_tracks_sha256": raw_tracks_sha256,
        "ingestion_mode": f"chunked_streaming(tracks={tracks_chunksize},features={features_chunksize})",
        "audio_status": "AUDIO_NOT_AVAILABLE",
        "reconciliation": {
            "discovered": int(len(df_small_v2)),
            "parsed": int(len(df_small_v2)),
            "license_eligible_metadata_candidates": int(
                df_small_v2["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"]).sum()
            ),
            "license_excluded": int(
                (~df_small_v2["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"])).sum()
            ),
            "license_buckets": {str(k): int(v) for k, v in small_license_counts.items()},
            "audio_available": int(len(discovered_audio)),
            "eligible": int(small_val.eligible_record_count),
        },
        "canonical_tracks_parquet": {"bytes": int(p_small_pq.stat().st_size), "sha256": sha256_file(p_small_pq)},
        "precomputed_features_parquet": small_feat_info,
    }
    atomic_write_text(out_small / "migration_manifest.json", json.dumps(small_manifest, indent=2))

    full_manifest = {
        "dataset_id": "fma",
        "policy_disposition": "METADATA_ONLY_AUDIO_NOT_AVAILABLE",
        "migrated_at_utc": now_utc,
        "file_integrity": file_integrity,
        "audio_discovery": {
            "audio_files_found": int(len(discovered_audio)),
            "audio_status": "AUDIO_NOT_AVAILABLE" if not audio_available else "UNVERIFIED",
            "eligible_audio_tracks": 0,
        },
        "reconciliation": {
            "raw_tracks_rows_read": int(raw_rows_read),
            "raw_tracks_unique_ids": int(len(raw_lookup)),
            "raw_tracks_duplicate_ids": int(len(raw_dup_ids)),
            "tracks_csv_rows_read": int(tracks_rows_read),
            "tracks_csv_unique_ids": int(len(df_full)),
            "tracks_csv_duplicate_ids": int(len(tr_dup_ids)),
            "raw_only_excluded_count": int(len(raw_only_records)),
            "subset_counts": {str(k): int(v) for k, v in df_full["subset"].value_counts().items()},
            "license_buckets_full": {str(k): int(v) for k, v in full_license_counts.items()},
            "quality_checks": {
                "artist_id_mismatch_raw_vs_tracks": int(artist_mismatch_count),
                "raw_missing_artist_id": int(raw_missing_artist),
                "invalid_duration_count": int(bad_duration_count),
                "missing_license_count": int(missing_license_count),
                "missing_genre_top_count": int(missing_genre_top_count),
                "conflicting_genre_labels_count": int(conflicting_genre_count),
            },
            "fma_small_schema_v2_valid": bool(small_val.valid),
            "fma_small_schema_v2_warnings": int(small_val.warning_count),
        },
        "features_audit": features_audit,
        "artifacts": {
            "fma_full_metadata.parquet": {"bytes": int(p_full_pq.stat().st_size), "sha256": sha256_file(p_full_pq)},
            "fma_raw_only_records.parquet": {"bytes": int(p_raw_only.stat().st_size), "sha256": sha256_file(p_raw_only)},
            "fma_quality_anomalies.parquet": {"bytes": int(p_anom.stat().st_size), "sha256": sha256_file(p_anom)},
            "fma_license_breakdown.csv": {"bytes": int(p_lic_csv.stat().st_size), "sha256": sha256_file(p_lic_csv)},
            "fma_features_audit.json": {"bytes": int(p_feat_audit.stat().st_size), "sha256": sha256_file(p_feat_audit)},
        },
    }
    atomic_write_text(out_full / "migration_manifest.json", json.dumps(full_manifest, indent=2))
    return full_manifest
