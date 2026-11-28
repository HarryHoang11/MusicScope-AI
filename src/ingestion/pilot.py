"""Pilot dataset candidate selection preserving official split-0 and license/checksum gates."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path
from typing import Any

from src.ingestion.metadata import parse_autotagging_tsv


def load_eligible_licenses(licenses_csv: Path) -> dict[str, dict[str, str]]:
    """Load only ELIGIBLE license records keyed by track_id."""
    eligible: dict[str, dict[str, str]] = {}
    with licenses_csv.open("r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["eligibility_decision"] == "ELIGIBLE":
                eligible[row["track_id"]] = row
    return eligible


def select_pilot_candidates_from_bucket(
    split_files: dict[str, Path],
    licenses_csv: Path,
    track_sha_map: dict[str, str],
    cross_split_excluded_ids: set[str],
    bucket: str = "10",
    audio_root: Path | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Build deterministic Pilot track manifest from a single archive bucket (00..99).

    Preserves official train/validation/test split assignments and excludes:
    - tracks not passing license gate (e.g., ND / REQUIRES_REVIEW);
    - tracks involved in cross-split duplicate audio SHA-256 groups;
    - if audio_root is provided, tracks whose local MP3 file does not exist.
    """
    eligible_licenses = load_eligible_licenses(licenses_csv)
    selected: list[dict[str, Any]] = []
    split_counts: Counter[str] = Counter()
    genre_counts: Counter[str] = Counter()
    excluded_reasons: Counter[str] = Counter()
    seen_sha: set[str] = set()

    for split_name in ("train", "validation", "test"):
        records, _ = parse_autotagging_tsv(split_files[split_name])
        for rec in records:
            if not rec.path.startswith(f"{bucket}/"):
                continue
            if rec.track_id not in eligible_licenses:
                excluded_reasons["license_not_eligible"] += 1
                continue
            if rec.track_id in cross_split_excluded_ids:
                excluded_reasons["cross_split_duplicate_sha256"] += 1
                continue
            sha = track_sha_map.get(rec.track_id, "")
            if not sha:
                excluded_reasons["missing_official_sha256"] += 1
                continue
            if sha in seen_sha:
                excluded_reasons["within_bucket_duplicate_sha256"] += 1
                continue

            audio_exists = False
            if audio_root is not None:
                audio_exists = (audio_root / rec.path).is_file()
                if not audio_exists:
                    excluded_reasons["audio_file_missing_locally"] += 1
                    continue

            seen_sha.add(sha)
            lic = eligible_licenses[rec.track_id]
            selected.append(
                {
                    "track_id": rec.track_id,
                    "artist_id": rec.artist_id,
                    "album_id": rec.album_id,
                    "split_name": split_name,
                    "official_split_id": "split-0",
                    "audio_relative_path": rec.path,
                    "duration_metadata_s": rec.duration,
                    "genre_tags": ";".join(rec.genre_tags),
                    "license_category": lic["license_category"],
                    "license_url": lic["license_url"],
                    "expected_sha256": sha,
                    "audio_available_locally": audio_exists,
                }
            )
            split_counts[split_name] += 1
            genre_counts.update(rec.genre_tags)

    summary = {
        "bucket": bucket,
        "archive_name": f"raw_30s_audio-{bucket}.tar",
        "selected_count": len(selected),
        "split_counts": dict(split_counts),
        "unique_artists": len({r["artist_id"] for r in selected}),
        "excluded_within_bucket": dict(excluded_reasons),
        "top_10_genres": genre_counts.most_common(10),
        "has_all_three_splits": all(split_counts.get(s, 0) > 0 for s in ("train", "validation", "test")),
    }
    return selected, summary


def write_pilot_manifest(rows: list[dict[str, Any]], output_path: Path) -> None:
    """Write Pilot candidate or verified manifest CSV."""
    fieldnames = [
        "track_id",
        "artist_id",
        "album_id",
        "split_name",
        "official_split_id",
        "audio_relative_path",
        "duration_metadata_s",
        "genre_tags",
        "license_category",
        "license_url",
        "expected_sha256",
        "audio_available_locally",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
