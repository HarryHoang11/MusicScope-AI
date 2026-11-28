"""Artist-disjoint and track-disjoint validation for MTG-Jamendo splits."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.ingestion.metadata import TrackRecord, parse_autotagging_tsv


class SplitLeakageError(RuntimeError):
    """Raised when artist or track overlap is detected across official splits."""


def audit_split_partitions(
    split_files: dict[str, Path],
    split_name: str = "split-0",
    raise_on_leakage: bool = True,
) -> dict[str, Any]:
    """Audit train/validation/test split TSVs for artist, track, and schema leakage."""
    required = ("train", "validation", "test")
    missing = [part for part in required if part not in split_files]
    if missing:
        raise ValueError(f"Missing required split files: {missing}")

    parsed: dict[str, list[TrackRecord]] = {}
    parse_summaries: dict[str, dict[str, Any]] = {}
    artists_by_part: dict[str, set[str]] = {}
    tracks_by_part: dict[str, set[str]] = {}

    for part in required:
        records, summary = parse_autotagging_tsv(split_files[part])
        parsed[part] = records
        parse_summaries[part] = summary
        artists_by_part[part] = {r.artist_id for r in records}
        tracks_by_part[part] = {r.track_id for r in records}

    artist_overlaps = {
        "train_validation": sorted(artists_by_part["train"] & artists_by_part["validation"]),
        "train_test": sorted(artists_by_part["train"] & artists_by_part["test"]),
        "validation_test": sorted(artists_by_part["validation"] & artists_by_part["test"]),
    }
    track_overlaps = {
        "train_validation": sorted(tracks_by_part["train"] & tracks_by_part["validation"]),
        "train_test": sorted(tracks_by_part["train"] & tracks_by_part["test"]),
        "validation_test": sorted(tracks_by_part["validation"] & tracks_by_part["test"]),
    }

    malformed_total = sum(s["malformed_row_count"] for s in parse_summaries.values())
    duplicate_total = sum(len(s["duplicate_track_ids"]) for s in parse_summaries.values())
    artist_leak_count = sum(len(v) for v in artist_overlaps.values())
    track_leak_count = sum(len(v) for v in track_overlaps.values())

    passed = (
        artist_leak_count == 0
        and track_leak_count == 0
        and malformed_total == 0
        and duplicate_total == 0
    )

    report = {
        "split_id": split_name,
        "audited_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if passed else "FAIL",
        "partition_counts": {
            part: {
                "tracks": len(parsed[part]),
                "unique_tracks": len(tracks_by_part[part]),
                "unique_artists": len(artists_by_part[part]),
                "duplicate_track_ids": len(parse_summaries[part]["duplicate_track_ids"]),
                "malformed_rows": parse_summaries[part]["malformed_row_count"],
            }
            for part in required
        },
        "artist_overlap_counts": {k: len(v) for k, v in artist_overlaps.items()},
        "artist_overlaps_sample": {k: v[:20] for k, v in artist_overlaps.items()},
        "track_overlap_counts": {k: len(v) for k, v in track_overlaps.items()},
        "track_overlaps_sample": {k: v[:20] for k, v in track_overlaps.items()},
    }

    if raise_on_leakage and not passed:
        raise SplitLeakageError(
            f"Split audit FAILED for {split_name}: "
            f"artist_overlaps={report['artist_overlap_counts']}, "
            f"track_overlaps={report['track_overlap_counts']}, "
            f"malformed={malformed_total}, duplicates={duplicate_total}"
        )

    return report


def load_official_track_sha256(sha_file: Path) -> dict[str, str]:
    """Load official track relative-path -> SHA-256 map keyed by normalized track_id."""
    mapping: dict[str, str] = {}
    for line in sha_file.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) != 2:
            continue
        digest, rel_path = parts
        stem = rel_path.rsplit("/", 1)[-1].split(".")[0]
        if stem.isdigit():
            mapping[f"track_{int(stem):07d}"] = digest
    return mapping


def audit_cross_split_checksums(
    split_files: dict[str, Path],
    track_sha_map: dict[str, str],
) -> dict[str, Any]:
    """Check whether identical audio SHA-256 hashes appear across different split partitions."""
    by_hash: dict[str, list[dict[str, str]]] = {}
    parts_by_hash: dict[str, set[str]] = {}
    for part in ("train", "validation", "test"):
        records, _ = parse_autotagging_tsv(split_files[part])
        for rec in records:
            digest = track_sha_map.get(rec.track_id)
            if not digest:
                continue
            parts_by_hash.setdefault(digest, set()).add(part)
            by_hash.setdefault(digest, []).append(
                {"split": part, "track_id": rec.track_id, "artist_id": rec.artist_id}
            )

    cross_split = {h: rows for h, rows in by_hash.items() if len(parts_by_hash[h]) > 1}
    within_split = {h: rows for h, rows in by_hash.items() if len(parts_by_hash[h]) == 1 and len(rows) > 1}
    cross_track_ids = sorted({row["track_id"] for rows in cross_split.values() for row in rows})
    return {
        "checked_track_hashes": len(track_sha_map),
        "cross_split_duplicate_hash_count": len(cross_split),
        "cross_split_affected_track_count": len(cross_track_ids),
        "cross_split_affected_track_ids": cross_track_ids,
        "cross_split_samples": [
            {"sha256": h, "occurrences": rows} for h, rows in list(cross_split.items())[:10]
        ],
        "within_split_duplicate_hash_count": len(within_split),
    }


def export_split_audit(report: dict[str, Any], output_path: Path) -> None:
    """Persist split audit JSON report."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
