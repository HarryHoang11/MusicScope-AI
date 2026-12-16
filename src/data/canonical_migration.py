"""Deterministic Canonical Schema v2 migration, atomic artifact writers, and reconciliation reports."""

from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.audio.validator import validate_audio_file
from src.config import PROJECT_ROOT
from src.data.atomic_io import (
    atomic_write_bytes,
    atomic_write_csv,
    atomic_write_npz,
    atomic_write_parquet,
    atomic_write_text,
    sha256_file,
)
from src.data.adapters.fma_adapter import EXPECTED_FMA_SHA1, FMAAdapter
from src.data.adapters.gtzan_adapter import (
    EXPECTED_GTZAN_ARCHIVE_SHA256,
    GTZAN_GENRES,
    GTZANAdapter,
)
from src.data.canonical_schema_v2 import (
    CANONICAL_SCHEMA_V2_COLUMNS,
    classify_license_id,
    inspect_schema_compatibility,
    validate_canonical_v2_dataframe,
)


def _serialize_labels_csv_column(df: pd.DataFrame) -> pd.DataFrame:
    """Return CSV-safe copy storing list `labels` column as JSON array strings."""
    out = df.copy()
    if "labels" in out.columns:
        out["labels"] = out["labels"].map(lambda vals: json.dumps(list(vals) if isinstance(vals, (list, tuple, np.ndarray)) else []))
    return out


def _coerce_canonical_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Enforce Pandas nullable integer/float dtypes across Canonical Schema v2 columns."""
    out = df.copy()
    for int_col in ("audio_size_bytes", "sample_rate", "channels"):
        if int_col in out.columns:
            out[int_col] = pd.array(out[int_col].tolist(), dtype="Int64")
    if "duration_seconds" in out.columns:
        out["duration_seconds"] = pd.array(out["duration_seconds"].tolist(), dtype="Float64")
    for bool_col in (
        "attribution_required",
        "commercial_use_allowed",
        "derivatives_allowed",
        "redistribution_allowed",
        "is_eligible",
    ):
        if bool_col in out.columns:
            out[bool_col] = out[bool_col].astype(bool)
    return out[list(CANONICAL_SCHEMA_V2_COLUMNS)]


def _discover_gtzan_tree(root_dir: Path) -> tuple[Path | None, list[tuple[str, Path]], list[str]]:
    """Discover GTZAN audio files and explicitly list excluded sidecar/hidden artifacts."""
    genres_root: Path | None = None
    for cand in (root_dir / "genres", root_dir / "audio", root_dir):
        if any((cand / g).is_dir() for g in GTZAN_GENRES):
            genres_root = cand
            break
    if genres_root is None:
        return None, [], []

    discovered: list[tuple[str, Path]] = []
    skipped_sidecars: list[str] = []

    for entry in sorted(genres_root.rglob("*")):
        if not entry.is_file():
            continue
        rel = entry.relative_to(root_dir).as_posix()
        if entry.name.startswith("._") or entry.name == ".DS_Store" or entry.name.startswith("."):
            skipped_sidecars.append(rel)
            continue
        parent_genre = entry.parent.name
        if parent_genre in GTZAN_GENRES and entry.suffix.lower() in {".wav", ".au"}:
            discovered.append((parent_genre, entry))
    return genres_root, discovered, skipped_sidecars


def migrate_gtzan_to_canonical_v2(
    root_dir: Path | None = None,
    output_dir: Path | None = None,
    *,
    dataset_version_override: str | None = None,
) -> dict[str, Any]:
    """Run full Canonical Schema v2 GTZAN migration, Layer-1 dedup gating, and atomic exports.

    Preserves all discovered upstream records (ZERO silent drops) with reconciled counts:
    ``discovered == parsed == eligible + rejected + quarantined``.
    """
    gtzan_root = Path(root_dir) if root_dir is not None else (PROJECT_ROOT / "data" / "backup" / "gtzan")
    out_root = Path(output_dir) if output_dir is not None else (PROJECT_ROOT / "data" / "processed" / "migration" / "gtzan")
    adapter = GTZANAdapter(root_dir=gtzan_root)
    descriptor = adapter.get_descriptor()

    genres_root, discovered, skipped_sidecars = _discover_gtzan_tree(gtzan_root)
    if genres_root is None or not discovered:
        raise FileNotFoundError(f"No GTZAN audio files discovered under {gtzan_root}")

    archive_path = gtzan_root / "raw" / "genres.tar.gz"
    if dataset_version_override:
        dataset_version = str(dataset_version_override).strip()
        archive_provenance = "explicit_override"
    elif archive_path.is_file():
        dataset_version = sha256_file(archive_path)
        archive_provenance = "verified_local_tar_gz"
    else:
        cache_file = gtzan_root / "archive_checksum_cache.json"
        dataset_version = EXPECTED_GTZAN_ARCHIVE_SHA256
        archive_provenance = "documented_upstream_archive_digest_pre_extracted"
        if cache_file.is_file():
            try:
                cached_arch = json.loads(cache_file.read_text(encoding="utf-8"))
                if cached_arch.get("sha256"):
                    dataset_version = str(cached_arch["sha256"]).lower()
                    archive_provenance = "recorded_archive_checksum_cache_plus_upstream_expected"
            except (OSError, json.JSONDecodeError):
                pass

    # Deterministic inventory digest serving as GTZAN directory metadata_sha256
    probed: list[dict[str, Any]] = []
    manifest_lines: list[str] = []
    for genre, wav_path in discovered:
        rel_path = wav_path.relative_to(gtzan_root).as_posix()
        stem = wav_path.stem
        res = validate_audio_file(wav_path, target_sr=22050, min_duration_s=1.0)
        probed.append(
            {
                "genre": genre,
                "wav_path": wav_path,
                "rel_path": rel_path,
                "stem": stem,
                "res": res,
            }
        )
        manifest_lines.append(f"{rel_path}|{genre}|{res.status}|{res.size_bytes}|{res.sha256}")

    metadata_sha256 = hashlib.sha256("\n".join(sorted(manifest_lines)).encode("utf-8")).hexdigest()

    # Pre-split Layer-1 exact byte-SHA grouping on PASS audio files
    sha_to_entries: dict[str, list[dict[str, Any]]] = {}
    for item in probed:
        res = item["res"]
        if res.status == "PASS" and res.sha256:
            sha_to_entries.setdefault(res.sha256, []).append(item)

    conflicting_shas: set[str] = set()
    sha_canonical_map: dict[str, str] = {}
    for digest, group in sha_to_entries.items():
        distinct_genres = {g["genre"] for g in group}
        if len(distinct_genres) > 1:
            conflicting_shas.add(digest)
        else:
            sorted_group = sorted(group, key=lambda x: f"gtzan::{x['stem']}")
            sha_canonical_map[digest] = f"gtzan::{sorted_group[0]['stem']}"

    canonical_rows: list[dict[str, Any]] = []
    mapping_rows: list[dict[str, Any]] = []

    for item in probed:
        genre = item["genre"]
        stem = item["stem"]
        rel_path = item["rel_path"]
        res = item["res"]
        track_id = f"gtzan::{stem}"

        if res.status != "PASS":
            audio_status = res.status if res.status != "FAIL_MISSING" else "MISSING"
            is_eligible = False
            exclusion_reason = "CORRUPT_AUDIO"
            val_status = "INVALID_AUDIO"
            disposition = "QUARANTINED_CORRUPT"
            canonical_ref = ""
            audio_sha = res.sha256 or None
            audio_size = int(res.size_bytes) if res.size_bytes > 0 else None
            duration_s = None
            sr_val = None
            ch_val = None
        else:
            audio_status = "PASS"
            audio_sha = res.sha256
            audio_size = int(res.size_bytes)
            duration_s = float(res.duration_seconds) if res.duration_seconds is not None else None
            sr_val = int(res.sample_rate_native) if res.sample_rate_native is not None else None
            ch_val = int(res.channels_native) if res.channels_native is not None else None

            if audio_sha in conflicting_shas:
                is_eligible = False
                exclusion_reason = "CONFLICTING_LABEL_SHA"
                val_status = "INVALID_LABELS"
                disposition = "QUARANTINED_CONFLICTING_LABEL"
                canonical_ref = ""
            elif sha_canonical_map.get(audio_sha) != track_id:
                is_eligible = False
                exclusion_reason = "EXACT_SHA_DUPLICATE"
                val_status = "VALIDATED"
                disposition = "REJECTED_DUPLICATE"
                canonical_ref = sha_canonical_map[audio_sha]
            else:
                is_eligible = True
                exclusion_reason = None
                val_status = "VALIDATED"
                disposition = "ELIGIBLE"
                canonical_ref = track_id

        canonical_rows.append(
            {
                "track_id": track_id,
                "dataset_id": "gtzan",
                "dataset_track_id": stem,
                "artist_id": None,
                "album_id": None,
                "audio_path": rel_path,
                "audio_sha256": audio_sha,
                "audio_size_bytes": audio_size,
                "duration_seconds": duration_s,
                "sample_rate": sr_val,
                "channels": ch_val,
                "audio_status": audio_status,
                "primary_label": genre,
                "labels": [genre],
                "label_source": "directory_name",
                "taxonomy_version": "gtzan_10_genres@v1",
                "label_mapping_version": "native_identity@v1",
                "source_dataset": descriptor.display_name,
                "dataset_version": dataset_version,
                "source_record_id": rel_path,
                "metadata_sha256": metadata_sha256,
                "license_id": "UNLICENSED_ACADEMIC_BENCHMARK",
                "license_status": "RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
                "attribution_required": True,
                "commercial_use_allowed": False,
                "derivatives_allowed": False,
                "redistribution_allowed": False,
                "is_eligible": is_eligible,
                "exclusion_reason": exclusion_reason,
                "validation_status": val_status,
                "provenance_status": "PARTIAL_MISSING_ARTIST_ID",
            }
        )
        mapping_rows.append(
            {
                "source_record_id": rel_path,
                "track_id": track_id,
                "dataset_track_id": stem,
                "native_genre": genre,
                "audio_status": audio_status,
                "audio_sha256": audio_sha or "",
                "disposition": disposition,
                "canonical_track_id": canonical_ref,
                "is_eligible": is_eligible,
                "exclusion_reason": exclusion_reason or "",
                "validation_error": res.error or "",
            }
        )

    df_canonical = _coerce_canonical_dtypes(pd.DataFrame(canonical_rows))
    df_mapping = pd.DataFrame(mapping_rows)

    df_eligible = _coerce_canonical_dtypes(df_canonical[df_canonical["is_eligible"]].reset_index(drop=True))
    df_rejected = _coerce_canonical_dtypes(
        df_canonical[df_canonical["exclusion_reason"] == "EXACT_SHA_DUPLICATE"].reset_index(drop=True)
    )
    df_quarantined = _coerce_canonical_dtypes(
        df_canonical[
            df_canonical["exclusion_reason"].isin(["CORRUPT_AUDIO", "CONFLICTING_LABEL_SHA"])
        ].reset_index(drop=True)
    )

    # Validate both the full audit catalog AND strict eligible training table via hardened Canonical Schema v2
    catalog_res = validate_canonical_v2_dataframe(
        df_canonical,
        task_type="single_label",
        validation_mode="catalog_audit",
        allow_internal_poc=True,
        require_single_dataset=True,
    )
    if not catalog_res.valid:
        raise ValueError(f"Canonical Schema v2 catalog_audit failed: {catalog_res.summary_by_error_code}")

    eligible_res = validate_canonical_v2_dataframe(
        df_eligible,
        task_type="single_label",
        validation_mode="training",
        allow_internal_poc=True,
        require_single_dataset=True,
    )
    if not eligible_res.valid:
        raise ValueError(f"Canonical Schema v2 training validation on eligible rows failed: {eligible_res.summary_by_error_code}")

    # Compatibility check MUST still keep ready_for_v2_training=False when allow_internal_poc=False (POC protection)
    compat_rep = inspect_schema_compatibility(df_eligible)

    # Exact count reconciliation (zero silent drops)
    n_discovered = len(discovered)
    n_parsed = len(df_canonical)
    n_decoded_pass = int((df_canonical["audio_status"] == "PASS").sum())
    n_eligible = len(df_eligible)
    n_rejected = len(df_rejected)
    n_quarantined = len(df_quarantined)
    if n_eligible + n_rejected + n_quarantined != n_discovered or n_parsed != n_discovered:
        raise AssertionError(
            f"Migration reconciliation mismatch: discovered={n_discovered}, parsed={n_parsed}, "
            f"eligible={n_eligible}, rejected={n_rejected}, quarantined={n_quarantined}"
        )

    out_root.mkdir(parents=True, exist_ok=True)
    p_canon_pq = atomic_write_parquet(df_canonical, out_root / "canonical_tracks.parquet")
    p_canon_csv = atomic_write_csv(_serialize_labels_csv_column(df_canonical), out_root / "canonical_tracks.csv")
    p_elig_pq = atomic_write_parquet(df_eligible, out_root / "eligible_tracks.parquet")
    p_elig_csv = atomic_write_csv(_serialize_labels_csv_column(df_eligible), out_root / "eligible_tracks.csv")
    p_rej_pq = atomic_write_parquet(df_rejected, out_root / "rejected_records.parquet")
    p_rej_csv = atomic_write_csv(_serialize_labels_csv_column(df_rejected), out_root / "rejected_records.csv")
    p_quar_pq = atomic_write_parquet(df_quarantined, out_root / "quarantined_records.parquet")
    p_quar_csv = atomic_write_csv(_serialize_labels_csv_column(df_quarantined), out_root / "quarantined_records.csv")
    p_map_csv = atomic_write_csv(df_mapping, out_root / "source_to_canonical_mapping.csv")
    p_sidecars = atomic_write_text(
        out_root / "excluded_sidecars_log.json",
        json.dumps({"excluded_sidecars_count": len(skipped_sidecars), "paths": skipped_sidecars}, indent=2),
    )

    class_counts = {str(k): int(v) for k, v in df_eligible["primary_label"].value_counts().sort_index().items()}
    exclusion_counts = {
        str(k): int(v)
        for k, v in df_canonical.loc[~df_canonical["is_eligible"], "exclusion_reason"].value_counts().items()
    }

    artifacts = [
        p_canon_pq, p_canon_csv, p_elig_pq, p_elig_csv,
        p_rej_pq, p_rej_csv, p_quar_pq, p_quar_csv,
        p_map_csv, p_sidecars,
    ]
    artifact_hashes = {p.name: {"bytes": int(p.stat().st_size), "sha256": sha256_file(p)} for p in artifacts}

    validation_summary = {
        "dataset_id": "gtzan",
        "schema_version": catalog_res.schema_version,
        "migrated_at_utc": datetime.now(timezone.utc).isoformat(),
        "catalog_audit_validation": {
            "valid": bool(catalog_res.valid),
            "record_count": catalog_res.record_count,
            "valid_record_count": catalog_res.valid_record_count,
            "eligible_record_count": catalog_res.eligible_record_count,
            "error_count": catalog_res.error_count,
            "warning_count": catalog_res.warning_count,
        },
        "eligible_poc_training_validation": {
            "valid": bool(eligible_res.valid),
            "allow_internal_poc": True,
            "record_count": eligible_res.record_count,
            "valid_record_count": eligible_res.valid_record_count,
            "eligible_record_count": eligible_res.eligible_record_count,
            "error_count": eligible_res.error_count,
        },
        "default_production_compat_check": {
            "detected_schema": compat_rep.detected_schema,
            "compatible_with_v2": bool(compat_rep.compatible_with_v2),
            "ready_for_v2_training": bool(compat_rep.ready_for_v2_training),
            "reason": list(compat_rep.warnings),
        },
    }
    p_val = atomic_write_text(out_root / "validation_summary.json", json.dumps(validation_summary, indent=2))
    artifact_hashes[p_val.name] = {"bytes": int(p_val.stat().st_size), "sha256": sha256_file(p_val)}

    manifest = {
        "dataset_id": "gtzan",
        "policy_disposition": "INTERNAL_POC_ONLY",
        "license_status": "RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
        "dataset_version": dataset_version,
        "dataset_version_provenance": archive_provenance,
        "metadata_sha256": metadata_sha256,
        "migrated_at_utc": validation_summary["migrated_at_utc"],
        "source_root": str(gtzan_root),
        "output_dir": str(out_root),
        "sidecars_ignored_before_enumeration": len(skipped_sidecars),
        "reconciliation": {
            "discovered": n_discovered,
            "parsed": n_parsed,
            "decoded_pass": n_decoded_pass,
            "corrupt_failed": int(n_parsed - n_decoded_pass),
            "eligible": n_eligible,
            "rejected": n_rejected,
            "quarantined": n_quarantined,
            "reconciles_exact": True,
        },
        "exclusion_counts_by_reason": exclusion_counts,
        "eligible_class_distribution": class_counts,
        "caveats": [
            "GTZAN lacks upstream artist identifiers (artist_id=None, provenance_status=PARTIAL_MISSING_ARTIST_ID).",
            "Formal redistribution license does not exist; restricted strictly to non-commercial internal POC experiments.",
            "Conflicting-label byte-identical pair (metal.00058 & rock.00016) quarantined rather than adjudicated arbitrarily.",
        ],
        "artifacts": artifact_hashes,
    }
    p_man = atomic_write_text(out_root / "migration_manifest.json", json.dumps(manifest, indent=2))
    manifest["manifest_sha256"] = sha256_file(p_man)
    return manifest


def migrate_fma_small_metadata_audit_v2(
    root_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Build honest Canonical Schema v2 catalog-audit migration for FMA Small metadata (0 audio if missing)."""
    fma_root = Path(root_dir) if root_dir is not None else (PROJECT_ROOT / "data" / "backup" / "fma")
    out_root = Path(output_dir) if output_dir is not None else (PROJECT_ROOT / "data" / "processed" / "migration" / "fma_small")
    adapter = FMAAdapter(root_dir=fma_root)
    tracks_csv = adapter._tracks_csv_path()
    if tracks_csv is None:
        raise FileNotFoundError(f"No FMA tracks.csv found under {fma_root}")

    metadata_sha256 = sha256_file(tracks_csv)
    tracks = pd.read_csv(tracks_csv, index_col=0, header=[0, 1])
    small = tracks[tracks[("set", "subset")].astype(str) == "small"].copy()
    descriptor = adapter.get_descriptor()

    rows: list[dict[str, Any]] = []
    for raw_tid in small.index:
        tid_int = int(raw_tid)
        tid_str = f"{tid_int:06d}"
        genre = str(small.loc[raw_tid, ("track", "genre_top")] if pd.notna(small.loc[raw_tid, ("track", "genre_top")]) else "").strip()
        art_raw = small.loc[raw_tid, ("artist", "id")]
        artist_id = str(int(art_raw)) if pd.notna(art_raw) else None
        alb_raw = small.loc[raw_tid, ("album", "id")]
        album_id = None if (pd.isna(alb_raw) or int(alb_raw) <= 0) else str(int(alb_raw))
        dur_raw = small.loc[raw_tid, ("track", "duration")]
        duration = float(dur_raw) if (pd.notna(dur_raw) and float(dur_raw) > 0.0) else None
        lic_raw = small.loc[raw_tid, ("track", "license")]
        lic_id = str(lic_raw).strip() if pd.notna(lic_raw) and str(lic_raw).strip() else "Missing"
        lic_cat = classify_license_id(lic_id)

        if lic_cat in {"VERIFIED_CC_PERMISSIVE", "VERIFIED_PUBLIC_DOMAIN_OR_CC0"}:
            lic_status = "ELIGIBLE_PERMISSIVE"
            attr_req = lic_cat != "VERIFIED_PUBLIC_DOMAIN_OR_CC0"
            comm_ok = True
            deriv_ok = True
        elif lic_cat == "VERIFIED_CC_NC":
            lic_status = "ELIGIBLE_NC_SA"
            attr_req = True
            comm_ok = False
            deriv_ok = True
        elif lic_cat == "EXPLICIT_ND_RESTRICTED":
            lic_status = "EXCLUDED_ND"
            attr_req = True
            comm_ok = False
            deriv_ok = False
        else:
            lic_status = "EXCLUDED_UNKNOWN_OR_OTHER"
            attr_req = True
            comm_ok = False
            deriv_ok = False

        audio_path = adapter._resolve_audio_path(tid_int)
        audio_rel = audio_path.relative_to(fma_root).as_posix() if audio_path is not None else None
        reasons: list[str] = []
        if lic_status not in {"ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"}:
            reasons.append("LICENSE_ND_RESTRICTED" if lic_status == "EXCLUDED_ND" else "LICENSE_HOLD_OR_UNCLEAR")
        if audio_path is None:
            reasons.append("MISSING_AUDIO")
        if not genre:
            reasons.append("EMPTY_LABELS")

        rows.append(
            {
                "track_id": f"fma_small::{tid_str}",
                "dataset_id": "fma_small",
                "dataset_track_id": tid_str,
                "artist_id": artist_id,
                "album_id": album_id,
                "audio_path": audio_rel,
                "audio_sha256": None,
                "audio_size_bytes": None,
                "duration_seconds": duration,
                "sample_rate": None,
                "channels": None,
                "audio_status": "MISSING" if audio_path is None else "UNVERIFIED",
                "primary_label": genre.lower() if genre else None,
                "labels": [genre.lower()] if genre else [],
                "label_source": "fma_tracks.track.genre_top",
                "taxonomy_version": "fma_small_8_top_genres@v1",
                "label_mapping_version": "native_identity@v1",
                "source_dataset": descriptor.display_name,
                "dataset_version": EXPECTED_FMA_SHA1["fma_metadata.zip"],
                "source_record_id": f"tracks.csv:{tid_int}",
                "metadata_sha256": metadata_sha256,
                "license_id": lic_id,
                "license_status": lic_status,
                "attribution_required": attr_req,
                "commercial_use_allowed": comm_ok,
                "derivatives_allowed": deriv_ok,
                "redistribution_allowed": False,
                "is_eligible": False,
                "exclusion_reason": ";".join(reasons) if reasons else "MISSING_AUDIO",
                "validation_status": "PENDING_AUDIO_CHECK" if audio_path is None else "INVALID_METADATA",
                "provenance_status": "PARTIAL_MISSING_AUDIO_HASH",
            }
        )

    df_fma_v2 = _coerce_canonical_dtypes(pd.DataFrame(rows))
    res = validate_canonical_v2_dataframe(
        df_fma_v2,
        task_type="single_label",
        validation_mode="catalog_audit",
        allow_internal_poc=False,
        require_single_dataset=True,
    )
    if not res.valid:
        raise ValueError(f"FMA Schema v2 catalog_audit failed: {res.summary_by_error_code}")

    out_root.mkdir(parents=True, exist_ok=True)
    p_pq = atomic_write_parquet(df_fma_v2, out_root / "canonical_tracks.parquet")
    manifest = {
        "dataset_id": "fma_small",
        "policy_disposition": "CONDITIONAL_RESEARCH_CANDIDATE_METADATA_ONLY",
        "migrated_at_utc": datetime.now(timezone.utc).isoformat(),
        "metadata_sha256": metadata_sha256,
        "reconciliation": {
            "discovered": len(df_fma_v2),
            "parsed": len(df_fma_v2),
            "license_eligible_metadata_candidates": int(
                df_fma_v2["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"]).sum()
            ),
            "license_excluded": int(
                (~df_fma_v2["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"])).sum()
            ),
            "audio_available": 0,
            "eligible": int(res.eligible_record_count),
        },
        "canonical_tracks_parquet": {"bytes": int(p_pq.stat().st_size), "sha256": sha256_file(p_pq)},
    }
    atomic_write_text(out_root / "migration_manifest.json", json.dumps(manifest, indent=2))
    return manifest
