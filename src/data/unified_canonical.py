"""Multi-source Canonical Schema v2 migration (MagnaTagATune, MTG-Jamendo) and Unified Dataset builder."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import METADATA_CACHE_DIR, PROJECT_ROOT
from src.data.atomic_io import atomic_write_parquet, atomic_write_text, sha256_file
from src.data.canonical_schema_v2 import (
    CANONICAL_SCHEMA_V2_COLUMNS,
    MTG_OFFICIAL_COMMIT_SHA,
    assert_no_synthetic_records,
    classify_license_id,
    validate_canonical_v2_dataframe,
)


def _coerce_v2(df: pd.DataFrame) -> pd.DataFrame:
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


def _norm_text(val: Any) -> str:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    return re.sub(r"\s+", " ", str(val).strip().lower())


def migrate_magnatagatune_catalog_v2(
    root_dir: Path | None = None,
    output_dir: Path | None = None,
    *,
    chunksize: int = 5000,
) -> dict[str, Any]:
    """Migrate MagnaTagATune metadata into Canonical Schema v2 (strictly 0 fabricated artist IDs/audio)."""
    mtt_root = Path(root_dir) if root_dir is not None else (PROJECT_ROOT / "data" / "backup" / "magnatagatune")
    out_root = (
        Path(output_dir)
        if output_dir is not None
        else (PROJECT_ROOT / "data" / "processed" / "migration" / "magnatagatune")
    )
    from src.data.adapters.magnatagatune_adapter import EXPECTED_MTT_HASHES, MagnaTagATuneAdapter

    adapter = MagnaTagATuneAdapter(root_dir=mtt_root)
    ann_path, clip_path = adapter._metadata_paths()
    if not ann_path.is_file():
        raise FileNotFoundError(f"MagnaTagATune annotations_final.csv not found under {mtt_root}")
    if ann_path.stat().st_size == 0:
        raise ValueError(f"MagnaTagATune annotations file is empty: {ann_path}")

    ann_sha256 = sha256_file(ann_path)
    descriptor = adapter.get_descriptor()

    # Load clip_info metadata cleanly without inventing numeric artist IDs from names
    clip_lookup: dict[int, tuple[str, str, float | None, str]] = {}
    clip_rows_raw = 0
    if clip_path.is_file() and clip_path.stat().st_size > 0:
        for cchunk in pd.read_csv(clip_path, sep="\t", chunksize=chunksize):
            clip_rows_raw += len(cchunk)
            for crow in cchunk.itertuples(index=False):
                cid = int(crow.clip_id)
                if cid in clip_lookup:
                    continue
                seg_start = pd.to_numeric(getattr(crow, "segmentStart", None), errors="coerce")
                seg_end = pd.to_numeric(getattr(crow, "segmentEnd", None), errors="coerce")
                dur = float(seg_end - seg_start) if (pd.notna(seg_start) and pd.notna(seg_end) and seg_end > seg_start) else None
                clip_lookup[cid] = (
                    "" if pd.isna(getattr(crow, "artist", None)) else str(crow.artist).strip(),
                    "" if pd.isna(getattr(crow, "title", None)) else str(crow.title).strip(),
                    dur,
                    "" if pd.isna(getattr(crow, "mp3_path", None)) else str(crow.mp3_path).strip(),
                )

    audio_files = [
        p
        for base in (mtt_root / "audio", mtt_root / "mp3", mtt_root)
        if base.is_dir()
        for p in base.rglob("*.mp3")
        if p.is_file() and not p.name.startswith("._")
    ]
    audio_available = len(audio_files) > 0

    rows: list[dict[str, Any]] = []
    audit_meta_rows: list[dict[str, Any]] = []
    seen_clip_ids: set[int] = set()
    dup_clips: list[int] = []
    untagged_count = 0

    for achunk in pd.read_csv(ann_path, sep="\t", chunksize=chunksize):
        tag_cols = [c for c in achunk.columns if c not in ("clip_id", "mp3_path")]
        if not tag_cols:
            raise ValueError(f"MagnaTagATune annotations missing tag columns: {ann_path}")
        norm_tags = [str(c).strip().lower() for c in tag_cols]
        tag_matrix = achunk[tag_cols].to_numpy(dtype=int)

        clip_ids_col = achunk["clip_id"].tolist()
        for row_idx, raw_cid in enumerate(clip_ids_col):
            cid = int(raw_cid)
            if cid in seen_clip_ids:
                dup_clips.append(cid)
                continue
            seen_clip_ids.add(cid)

            pos_labels = [norm_tags[j] for j, flag in enumerate(tag_matrix[row_idx]) if int(flag) > 0]
            if not pos_labels:
                untagged_count += 1
            cinfo = clip_lookup.get(cid, ("", "", None, ""))
            artist_name, title, dur_s, _mp3_rel = cinfo
            reasons = ["MISSING_AUDIO", "LICENSE_HOLD_OR_UNCLEAR", "MISSING_ARTIST_ID"]
            if not pos_labels:
                reasons.append("EMPTY_LABELS")

            tid_str = str(cid)
            rows.append(
                {
                    "track_id": f"magnatagatune::{tid_str}",
                    "dataset_id": "magnatagatune",
                    "dataset_track_id": tid_str,
                    "artist_id": None,  # Never fabricate artist_id from free-text artist name
                    "album_id": None,
                    "audio_path": None,
                    "audio_sha256": None,
                    "audio_size_bytes": None,
                    "duration_seconds": dur_s,
                    "sample_rate": None,
                    "channels": None,
                    "audio_status": "MISSING",
                    "primary_label": pos_labels[0] if pos_labels else None,
                    "labels": pos_labels,
                    "label_source": "magnatagatune.annotations_final",
                    "taxonomy_version": "magnatagatune_188_tags@v1",
                    "label_mapping_version": "native_identity@v1",
                    "source_dataset": descriptor.display_name,
                    "dataset_version": EXPECTED_MTT_HASHES["annotations_final.csv"],
                    "source_record_id": f"annotations_final.csv:{cid}",
                    "metadata_sha256": ann_sha256,
                    "license_id": descriptor.license_name,
                    "license_status": "RIGHTS_CONFLICT_HOLD",
                    "attribution_required": True,
                    "commercial_use_allowed": False,
                    "derivatives_allowed": False,
                    "redistribution_allowed": False,
                    "is_eligible": False,
                    "exclusion_reason": ";".join(reasons),
                    "validation_status": "PENDING_AUDIO_CHECK" if pos_labels else "INVALID_LABELS",
                    "provenance_status": "HOLD_UNVERIFIED",
                }
            )
            audit_meta_rows.append(
                {
                    "track_id": f"magnatagatune::{tid_str}",
                    "artist_name": artist_name,
                    "track_title": title,
                    "tag_count": len(pos_labels),
                }
            )

    if not rows:
        raise ValueError(f"No MagnaTagATune records discovered in {ann_path}")

    df_v2 = _coerce_v2(pd.DataFrame(rows))
    val_res = validate_canonical_v2_dataframe(
        df_v2,
        task_type="multi_label",
        validation_mode="catalog_audit",
        allow_internal_poc=False,
        allow_held_datasets=False,
        require_single_dataset=True,
    )
    if not val_res.valid:
        raise ValueError(f"MagnaTagATune Canonical Schema v2 failed: {val_res.summary_by_error_code}")

    out_root.mkdir(parents=True, exist_ok=True)
    p_pq = atomic_write_parquet(df_v2, out_root / "canonical_tracks.parquet")
    p_audit = atomic_write_parquet(pd.DataFrame(audit_meta_rows), out_root / "clip_metadata_audit.parquet")

    manifest = {
        "dataset_id": "magnatagatune",
        "policy_disposition": "HOLD_PENDING_AUDIO_AND_RIGHTS_REVIEW",
        "migrated_at_utc": datetime.now(timezone.utc).isoformat(),
        "metadata_sha256": ann_sha256,
        "reconciliation": {
            "discovered": int(len(df_v2)),
            "parsed": int(len(df_v2)),
            "duplicate_clip_ids": int(len(dup_clips)),
            "tagged_clips": int(len(df_v2) - untagged_count),
            "empty_label_clips": int(untagged_count),
            "audio_available": int(len(audio_files)) if audio_available else 0,
            "eligible": int(val_res.eligible_record_count),
            "clip_info_rows_read": int(clip_rows_raw),
        },
        "caveats": [
            "Audio files (mp3.zip.001..003) are not present on disk (AUDIO_NOT_AVAILABLE).",
            "clip_info_final.csv carries artist display names without upstream numeric artist_id; artist_id kept None cleanly.",
        ],
        "artifacts": {
            "canonical_tracks.parquet": {"bytes": int(p_pq.stat().st_size), "sha256": sha256_file(p_pq)},
            "clip_metadata_audit.parquet": {"bytes": int(p_audit.stat().st_size), "sha256": sha256_file(p_audit)},
        },
    }
    atomic_write_text(out_root / "migration_manifest.json", json.dumps(manifest, indent=2))
    return manifest


def migrate_mtg_jamendo_catalog_v2(
    catalog_path: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Migrate verified MTG-Jamendo metadata catalog into Canonical Schema v2 (0 audio BLOCKED)."""
    cat_pq = Path(catalog_path) if catalog_path is not None else (METADATA_CACHE_DIR / "metadata_catalog.parquet")
    out_root = (
        Path(output_dir)
        if output_dir is not None
        else (PROJECT_ROOT / "data" / "processed" / "migration" / "mtg_jamendo")
    )
    if not cat_pq.is_file():
        raise FileNotFoundError(f"MTG metadata_catalog.parquet not found: {cat_pq}")

    meta_sha256 = sha256_file(cat_pq)
    df_src = pd.read_parquet(cat_pq)
    if df_src.empty:
        raise ValueError(f"MTG metadata_catalog.parquet is empty: {cat_pq}")

    from src.data.adapters.mtg_adapter import MTGJamendoAdapter

    descriptor = MTGJamendoAdapter().get_descriptor()
    rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    dup_count = 0
    empty_genre_count = 0

    for row in df_src.itertuples(index=False):
        raw_tid = str(row.track_id).strip()
        if raw_tid in seen_ids:
            dup_count += 1
            continue
        seen_ids.add(raw_tid)

        art_raw = getattr(row, "artist_id", None)
        artist_id = str(art_raw).strip() if (pd.notna(art_raw) and str(art_raw).strip()) else None
        alb_raw = getattr(row, "album_id", None)
        album_id = str(alb_raw).strip() if (pd.notna(alb_raw) and str(alb_raw).strip()) else None
        dur_val = pd.to_numeric(getattr(row, "duration_seconds", None), errors="coerce")
        duration = float(dur_val) if (pd.notna(dur_val) and float(dur_val) > 0.0) else None

        genres_raw = "" if pd.isna(getattr(row, "genre_tags", None)) else str(row.genre_tags)
        labels = list(dict.fromkeys(tok.strip().lower() for tok in genres_raw.split("|") if tok.strip()))
        if not labels:
            empty_genre_count += 1

        lic_id = str(getattr(row, "license_category", "Other")).strip() or "Other"
        lic_cat = classify_license_id(lic_id)
        if lic_cat == "VERIFIED_CC_PERMISSIVE":
            lic_status = "ELIGIBLE_PERMISSIVE"
            attr_req, comm_ok, deriv_ok = True, True, True
        elif lic_cat == "VERIFIED_CC_NC":
            lic_status = "ELIGIBLE_NC_SA"
            attr_req, comm_ok, deriv_ok = True, False, True
        elif lic_cat == "EXPLICIT_ND_RESTRICTED":
            lic_status = "EXCLUDED_ND"
            attr_req, comm_ok, deriv_ok = True, False, False
        else:
            lic_status = "EXCLUDED_UNKNOWN_OR_OTHER"
            attr_req, comm_ok, deriv_ok = True, False, False

        reasons = ["MISSING_AUDIO"]
        if lic_status == "EXCLUDED_ND":
            reasons.append("LICENSE_ND_RESTRICTED")
        elif lic_status not in {"ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"}:
            reasons.append("LICENSE_HOLD_OR_UNCLEAR")
        if not labels:
            reasons.append("EMPTY_LABELS")

        rows.append(
            {
                "track_id": f"mtg_jamendo::{raw_tid}",
                "dataset_id": "mtg_jamendo",
                "dataset_track_id": raw_tid,
                "artist_id": artist_id,
                "album_id": album_id,
                "audio_path": None,
                "audio_sha256": None,
                "audio_size_bytes": None,
                "duration_seconds": duration,
                "sample_rate": None,
                "channels": None,
                "audio_status": "MISSING",
                "primary_label": labels[0] if labels else None,
                "labels": labels,
                "label_source": "mtg_metadata_catalog.genre_tags",
                "taxonomy_version": "mtg_jamendo_95_genres@cafd8e20c2",
                "label_mapping_version": "native_identity@v1",
                "source_dataset": descriptor.display_name,
                "dataset_version": MTG_OFFICIAL_COMMIT_SHA,
                "source_record_id": f"metadata_catalog.parquet:{raw_tid}",
                "metadata_sha256": meta_sha256,
                "license_id": lic_id,
                "license_status": lic_status,
                "attribution_required": attr_req,
                "commercial_use_allowed": comm_ok,
                "derivatives_allowed": deriv_ok,
                "redistribution_allowed": False,
                "is_eligible": False,
                "exclusion_reason": ";".join(reasons),
                "validation_status": "PENDING_AUDIO_CHECK" if labels else "INVALID_LABELS",
                "provenance_status": "PARTIAL_MISSING_AUDIO_HASH",
            }
        )

    df_v2 = _coerce_v2(pd.DataFrame(rows))
    val_res = validate_canonical_v2_dataframe(
        df_v2,
        task_type="multi_label",
        validation_mode="catalog_audit",
        allow_internal_poc=False,
        require_single_dataset=True,
    )
    if not val_res.valid:
        raise ValueError(f"MTG-Jamendo Canonical Schema v2 failed: {val_res.summary_by_error_code}")

    out_root.mkdir(parents=True, exist_ok=True)
    p_pq = atomic_write_parquet(df_v2, out_root / "canonical_tracks.parquet")
    manifest = {
        "dataset_id": "mtg_jamendo",
        "policy_disposition": "METADATA_VERIFIED_AUDIO_BLOCKED",
        "migrated_at_utc": datetime.now(timezone.utc).isoformat(),
        "metadata_sha256": meta_sha256,
        "reconciliation": {
            "discovered": int(len(df_v2)),
            "parsed": int(len(df_v2)),
            "duplicate_track_ids": int(dup_count),
            "empty_genre_tracks": int(empty_genre_count),
            "license_eligible_metadata_candidates": int(df_v2["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"]).sum()),
            "license_excluded": int((~df_v2["license_status"].isin(["ELIGIBLE_PERMISSIVE", "ELIGIBLE_NC_SA"])).sum()),
            "audio_available": 0,
            "eligible": int(val_res.eligible_record_count),
        },
        "artifacts": {
            "canonical_tracks.parquet": {"bytes": int(p_pq.stat().st_size), "sha256": sha256_file(p_pq)},
        },
    }
    atomic_write_text(out_root / "migration_manifest.json", json.dumps(manifest, indent=2))
    return manifest


def build_unified_canonical_dataset_v2(
    migration_root: Path | None = None,
    splits_root: Path | None = None,
    mtg_catalog_path: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Assemble verified Schema v2 sources into canonical_dataset_v2.parquet and unified reconciliation/quality manifests."""
    mig_root = Path(migration_root) if migration_root is not None else (PROJECT_ROOT / "data" / "processed" / "migration")
    spl_root = Path(splits_root) if splits_root is not None else (PROJECT_ROOT / "data" / "processed" / "splits")
    cat_pq = Path(mtg_catalog_path) if mtg_catalog_path is not None else (METADATA_CACHE_DIR / "metadata_catalog.parquet")
    out_root = Path(output_dir) if output_dir is not None else (PROJECT_ROOT / "data" / "processed" / "unified")

    sources: dict[str, Path] = {
        "gtzan": mig_root / "gtzan" / "canonical_tracks.parquet",
        "fma_small": mig_root / "fma_small" / "canonical_tracks.parquet",
        "magnatagatune": mig_root / "magnatagatune" / "canonical_tracks.parquet",
        "mtg_jamendo": mig_root / "mtg_jamendo" / "canonical_tracks.parquet",
    }
    frames: list[pd.DataFrame] = []
    source_reconciliation: dict[str, dict[str, Any]] = {}
    for ds_id, pq_path in sources.items():
        if not pq_path.is_file():
            raise FileNotFoundError(f"Required Schema v2 source parquet missing for {ds_id}: {pq_path}")
        df_ds = pd.read_parquet(pq_path)
        assert_no_synthetic_records(df_ds, context=f"unified_source:{ds_id}")
        frames.append(_coerce_v2(df_ds))
        man_path = pq_path.parent / "migration_manifest.json"
        man_json = json.loads(man_path.read_text(encoding="utf-8")) if man_path.is_file() else {}
        source_reconciliation[ds_id] = {
            "canonical_rows": int(len(df_ds)),
            "eligible_rows": int(df_ds["is_eligible"].astype(bool).sum()),
            "audio_pass_rows": int((df_ds["audio_status"] == "PASS").sum()),
            "audio_missing_rows": int((df_ds["audio_status"] == "MISSING").sum()),
            "manifest": man_json,
        }

    df_unified = _coerce_v2(pd.concat(frames, ignore_index=True))
    assert_no_synthetic_records(df_unified, context="unified_canonical_v2")
    if df_unified["track_id"].duplicated().any():
        dups = df_unified.loc[df_unified["track_id"].duplicated(), "track_id"].head(5).tolist()
        raise ValueError(f"Unified Canonical Dataset v2 contains duplicate track_id(s): {dups}")

    unified_val = validate_canonical_v2_dataframe(
        df_unified,
        task_type="multi_label",
        validation_mode="catalog_audit",
        allow_internal_poc=True,
        allow_held_datasets=False,
        require_single_dataset=False,
    )
    if not unified_val.valid:
        raise ValueError(f"Unified Canonical Dataset v2 validation failed: {unified_val.summary_by_error_code}")

    # Build unified split overlay cleanly without leaking upstream unverified splits into active training splits
    gtzan_splits_pq = spl_root / "gtzan_v2" / "split_assignments.parquet"
    gtzan_split_map: dict[str, str] = {}
    if gtzan_splits_pq.is_file():
        df_gs = pd.read_parquet(gtzan_splits_pq)
        gtzan_split_map = {str(r.track_id): str(r.split) for r in df_gs.itertuples(index=False)}

    upstream_split_map: dict[str, str] = {}
    fma_full_pq = mig_root / "fma" / "fma_full_metadata.parquet"
    if fma_full_pq.is_file():
        df_ff = pd.read_parquet(fma_full_pq, columns=["fma_track_id", "subset", "upstream_split"])
        for r in df_ff[df_ff["subset"] == "small"].itertuples(index=False):
            upstream_split_map[f"fma_small::{int(r.fma_track_id):06d}"] = str(r.upstream_split)
    if cat_pq.is_file():
        df_mtg_spl = pd.read_parquet(cat_pq, columns=["track_id", "split"])
        for r in df_mtg_spl.itertuples(index=False):
            upstream_split_map[f"mtg_jamendo::{str(r.track_id).strip()}"] = str(r.split)

    split_rows: list[dict[str, Any]] = []
    for r in df_unified[["track_id", "dataset_id", "artist_id", "is_eligible", "exclusion_reason"]].itertuples(index=False):
        tid = str(r.track_id)
        ds = str(r.dataset_id)
        elig = bool(r.is_eligible)
        if ds == "gtzan":
            if tid in gtzan_split_map:
                sp_val = gtzan_split_map[tid]
            elif "CONFLICTING" in str(r.exclusion_reason) or "CORRUPT" in str(r.exclusion_reason):
                sp_val = "excluded_quarantined"
            else:
                sp_val = "excluded_rejected"
            art_disjoint = False
        else:
            sp_val = "unassigned_audio_missing"
            art_disjoint = bool(r.artist_id is not None)
        split_rows.append(
            {
                "track_id": tid,
                "dataset_id": ds,
                "is_eligible": elig,
                "split_assignment": sp_val,
                "upstream_split": upstream_split_map.get(tid, "none"),
                "artist_id": r.artist_id,
                "artist_disjoint_verified": False if ds == "gtzan" else art_disjoint,
            }
        )
    df_splits = pd.DataFrame(split_rows)

    # Cross-source metadata title+artist overlap check (flag-only audit)
    cross_source_matches = 0
    cross_source_samples: list[dict[str, Any]] = []
    title_index: dict[tuple[str, str], tuple[str, str]] = {}
    if fma_full_pq.is_file():
        for r in pd.read_parquet(fma_full_pq, columns=["track_id", "artist_name", "track_title", "subset"]).query("subset == 'small'").itertuples(index=False):
            key = (_norm_text(r.artist_name), _norm_text(r.track_title))
            if key[0] and key[1]:
                title_index.setdefault(key, ("fma_small", str(r.track_id)))
    mtt_audit_pq = mig_root / "magnatagatune" / "clip_metadata_audit.parquet"
    if mtt_audit_pq.is_file():
        for r in pd.read_parquet(mtt_audit_pq).itertuples(index=False):
            key = (_norm_text(r.artist_name), _norm_text(r.track_title))
            if key in title_index:
                cross_source_matches += 1
                if len(cross_source_samples) < 20:
                    cross_source_samples.append({
                        "artist_norm": key[0],
                        "title_norm": key[1],
                        "source_a": title_index[key][1],
                        "source_b": str(r.track_id),
                    })
    if cat_pq.is_file():
        for r in pd.read_parquet(cat_pq, columns=["track_id", "artist_name", "track_title"]).itertuples(index=False):
            key = (_norm_text(r.artist_name), _norm_text(r.track_title))
            if key in title_index:
                cross_source_matches += 1
                if len(cross_source_samples) < 20:
                    cross_source_samples.append({
                        "artist_norm": key[0],
                        "title_norm": key[1],
                        "source_a": title_index[key][1],
                        "source_b": f"mtg_jamendo::{r.track_id}",
                    })

    # Null matrix & quality stats
    null_counts = {col: int(df_unified[col].isna().sum()) for col in CANONICAL_SCHEMA_V2_COLUMNS}
    eligible_shas = df_unified.loc[df_unified["is_eligible"], "audio_sha256"].dropna()
    eligible_sha_dups = int(eligible_shas.duplicated().sum())

    out_root.mkdir(parents=True, exist_ok=True)
    p_unified_pq = atomic_write_parquet(df_unified, out_root / "canonical_dataset_v2.parquet")
    p_splits_pq = atomic_write_parquet(df_splits, out_root / "unified_split_assignments.parquet")

    now_utc = datetime.now(timezone.utc).isoformat()
    quality_report = {
        "schema_version": unified_val.schema_version,
        "generated_at_utc": now_utc,
        "total_records": int(len(df_unified)),
        "schema_validation_valid": bool(unified_val.valid),
        "schema_error_count": int(unified_val.error_count),
        "schema_warning_count": int(unified_val.warning_count),
        "duplicate_track_ids": int(df_unified["track_id"].duplicated().sum()),
        "eligible_audio_sha256_duplicates": eligible_sha_dups,
        "synthetic_records_present": 0,
        "null_counts_by_column": null_counts,
        "counts_by_dataset": {str(k): int(v) for k, v in df_unified["dataset_id"].value_counts().items()},
        "counts_by_audio_status": {str(k): int(v) for k, v in df_unified["audio_status"].value_counts().items()},
        "counts_by_license_status": {str(k): int(v) for k, v in df_unified["license_status"].value_counts().items()},
        "counts_by_validation_status": {str(k): int(v) for k, v in df_unified["validation_status"].value_counts().items()},
        "split_assignment_counts": {str(k): int(v) for k, v in df_splits["split_assignment"].value_counts().items()},
        "cross_source_artist_title_overlap_candidates": int(cross_source_matches),
        "cross_source_overlap_samples": cross_source_samples,
    }
    p_qual = atomic_write_text(out_root / "migration_quality_report.json", json.dumps(quality_report, indent=2))

    fma_full_man_path = mig_root / "fma" / "migration_manifest.json"
    fma_full_man = json.loads(fma_full_man_path.read_text("utf-8")) if fma_full_man_path.is_file() else {}
    reconciliation = {
        "generated_at_utc": now_utc,
        "unified_canonical_total": int(len(df_unified)),
        "unified_audio_verified_eligible": int(df_unified["is_eligible"].sum()),
        "unified_audio_missing": int((df_unified["audio_status"] == "MISSING").sum()),
        "sources_in_canonical_v2": source_reconciliation,
        "fma_full_catalog_summary": fma_full_man.get("reconciliation", {}),
        "multi_source_training_ready": False,
        "production_training_ready": False,
        "active_audio_training_source": "gtzan (984 clean WAV, INTERNAL_POC_ONLY)",
    }
    p_recon = atomic_write_text(out_root / "migration_reconciliation.json", json.dumps(reconciliation, indent=2))

    dataset_manifest = {
        "manifest_version": "unified_canonical_v2_1.0.0",
        "schema_version": "2.0.0",
        "generated_at_utc": now_utc,
        "policy_disposition": "METADATA_MIGRATION_COMPLETE_AUDIO_PENDING_NON_GTZAN",
        "production_approved": False,
        "multi_dataset_training_ready": False,
        "synthetic_data_included": False,
        "spotify_data_included": False,
        "total_canonical_records": int(len(df_unified)),
        "eligible_poc_audio_records": int(df_unified["is_eligible"].sum()),
        "dataset_breakdown": quality_report["counts_by_dataset"],
        "artifacts": {
            "canonical_dataset_v2.parquet": {
                "path": str(p_unified_pq.relative_to(PROJECT_ROOT).as_posix()) if p_unified_pq.is_relative_to(PROJECT_ROOT) else str(p_unified_pq),
                "bytes": int(p_unified_pq.stat().st_size),
                "sha256": sha256_file(p_unified_pq),
            },
            "unified_split_assignments.parquet": {
                "path": str(p_splits_pq.relative_to(PROJECT_ROOT).as_posix()) if p_splits_pq.is_relative_to(PROJECT_ROOT) else str(p_splits_pq),
                "bytes": int(p_splits_pq.stat().st_size),
                "sha256": sha256_file(p_splits_pq),
            },
            "migration_quality_report.json": {
                "bytes": int(p_qual.stat().st_size),
                "sha256": sha256_file(p_qual),
            },
            "migration_reconciliation.json": {
                "bytes": int(p_recon.stat().st_size),
                "sha256": sha256_file(p_recon),
            },
        },
    }
    atomic_write_text(out_root / "dataset_manifest.json", json.dumps(dataset_manifest, indent=2))
    return dataset_manifest
