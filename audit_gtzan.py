#!/usr/bin/env python3
"""
Non-destructive GTZAN audio audit.

Reads:
    data/backup/gtzan/genres/**/*.wav

Writes:
    data/processed/audits/gtzan/
        duplicate_groups.csv
        corrupt_audio.csv
        conflicting_labels.csv
        eligible_audio.csv
        audit_manifest.json

Original audio files are never modified, moved, or deleted.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, TypedDict

import numpy as np
import soundfile as sf


PROJECT_ROOT = Path(__file__).resolve().parent
AUDIO_ROOT = PROJECT_ROOT / "data" / "backup" / "gtzan" / "genres"
OUTPUT_ROOT = PROJECT_ROOT / "data" / "processed" / "audits" / "gtzan"

AUDIO_EXTENSIONS = {".wav"}
EXPECTED_GENRES = {
    "blues", "classical", "country", "disco", "hiphop",
    "jazz", "metal", "pop", "reggae", "rock",
}


# Type alias for a single audio row in the CSV output
class AudioRow(TypedDict):
    relative_path: str
    label: str
    sha256: str
    sample_rate: int
    channels: int
    frames: int
    duration_seconds: float
    subtype: str
    file_size_bytes: int


# Type alias for a corrupt audio entry
class CorruptRow(TypedDict):
    relative_path: str
    label: str
    file_size_bytes: int
    error_type: str
    error: str


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, rows: List[Dict[str, Any]], fields: List[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    if not AUDIO_ROOT.is_dir():
        print(f"ERROR: audio directory not found: {AUDIO_ROOT}", file=sys.stderr)
        return 2

    files = sorted(
        p for p in AUDIO_ROOT.rglob("*")
        if p.is_file()
        and p.suffix.lower() in AUDIO_EXTENSIONS
        and not p.name.startswith("._")
    )

    if not files:
        print(f"ERROR: no WAV files found under {AUDIO_ROOT}", file=sys.stderr)
        return 2

    decoded_rows: List[AudioRow] = []
    corrupt_rows: List[CorruptRow] = []
    hash_groups: defaultdict[str, List[AudioRow]] = defaultdict(list)
    genre_counts: Counter[str] = Counter()

    for path in files:
        label = path.parent.name.lower()
        relative_path = path.relative_to(PROJECT_ROOT).as_posix()
        genre_counts[label] += 1

        try:
            info = sf.info(str(path))
            audio, sample_rate = sf.read(
                str(path),
                dtype="float32",
                always_2d=True,
            )

            if audio.size == 0 or audio.shape[0] == 0:
                raise ValueError("empty audio")
            if not np.isfinite(audio).all():
                raise ValueError("audio contains NaN or Inf")

            digest = sha256_file(path)
            row = {
                "relative_path": relative_path,
                "label": label,
                "sha256": digest,
                "sample_rate": int(sample_rate),
                "channels": int(audio.shape[1]),
                "frames": int(audio.shape[0]),
                "duration_seconds": round(
                    audio.shape[0] / sample_rate, 6
                ),
                "subtype": info.subtype or "",
                "file_size_bytes": path.stat().st_size,
            }
            decoded_rows.append(row)
            hash_groups[digest].append(row)

        except Exception as exc:
            corrupt_rows.append(
                CorruptRow({
                    "relative_path": relative_path,
                    "label": label,
                    "file_size_bytes": path.stat().st_size,
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                })
            )

    duplicate_rows: List[Dict[str, Any]] = []
    conflicting_rows: List[Dict[str, Any]] = []
    eligible_rows: List[AudioRow] = []
    duplicate_group_count = 0
    conflicting_group_count = 0
    same_label_duplicate_group_count = 0

    # A stable path ordering makes the retained representative reproducible.
    for digest, members in sorted(hash_groups.items()):
        members = sorted(members, key=lambda item: item["relative_path"])
        labels = sorted({item["label"] for item in members})
        is_duplicate = len(members) > 1
        is_conflict = len(labels) > 1

        if is_duplicate:
            duplicate_group_count += 1
            if is_conflict:
                conflicting_group_count += 1
            else:
                same_label_duplicate_group_count += 1

            group_id = f"sha256_{digest[:16]}"
            for index, member in enumerate(members):
                duplicate_rows.append({
                    "duplicate_group_id": group_id,
                    "sha256": digest,
                    "relative_path": member["relative_path"],
                    "label": member["label"],
                    "group_labels": "|".join(labels),
                    "is_conflicting_label_group": is_conflict,
                    "is_canonical_copy": (
                        not is_conflict and index == 0
                    ),
                    "action": (
                        "exclude_conflicting_group"
                        if is_conflict
                        else ("retain_canonical" if index == 0
                              else "exclude_duplicate_copy")
                    ),
                })

        if is_conflict:
            for member in members:
                conflicting_rows.append({
                    "duplicate_group_id": f"sha256_{digest[:16]}",
                    "sha256": digest,
                    "relative_path": member["relative_path"],
                    "label": member["label"],
                    "conflicting_labels": "|".join(labels),
                    "reason": "identical_audio_has_multiple_genre_labels",
                })
            # Exclude every copy of a conflicting-label audio from eligibility.
            continue

        # One deterministic representative per unique audio hash.
        eligible_rows.append(members[0])

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    write_csv(
        OUTPUT_ROOT / "duplicate_groups.csv",
        duplicate_rows,
        [
            "duplicate_group_id", "sha256", "relative_path", "label",
            "group_labels", "is_conflicting_label_group",
            "is_canonical_copy", "action",
        ],
    )
    write_csv(
        OUTPUT_ROOT / "corrupt_audio.csv",
        corrupt_rows,
        ["relative_path", "label", "file_size_bytes", "error_type", "error"],
    )
    write_csv(
        OUTPUT_ROOT / "conflicting_labels.csv",
        conflicting_rows,
        [
            "duplicate_group_id", "sha256", "relative_path",
            "label", "conflicting_labels", "reason",
        ],
    )
    write_csv(
        OUTPUT_ROOT / "eligible_audio.csv",
        sorted(eligible_rows, key=lambda item: item["relative_path"]),
        [
            "relative_path", "label", "sha256", "sample_rate",
            "channels", "frames", "duration_seconds", "subtype",
            "file_size_bytes",
        ],
    )

    eligible_genres = Counter(row["label"] for row in eligible_rows)
    manifest = {
        "audit_name": "GTZAN non-destructive audio integrity and deduplication audit",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "project_root": str(PROJECT_ROOT),
        "audio_root": str(AUDIO_ROOT),
        "output_root": str(OUTPUT_ROOT),
        "policy": {
            "source_files_modified": False,
            "source_files_deleted_or_moved": False,
            "hash_algorithm": "SHA-256",
            "duplicate_rule": (
                "Keep one deterministic representative for same-label "
                "duplicate groups."
            ),
            "conflicting_label_rule": (
                "Exclude every copy in an identical-audio group whose "
                "genre labels disagree."
            ),
            "corrupt_rule": "Exclude files that fail decode or numeric validation.",
        },
        "counts": {
            "wav_candidates": len(files),
            "decoded_valid": len(decoded_rows),
            "corrupt": len(corrupt_rows),
            "unique_sha256_audio": len(hash_groups),
            "duplicate_groups": duplicate_group_count,
            "same_label_duplicate_groups": same_label_duplicate_group_count,
            "conflicting_label_groups": conflicting_group_count,
            "duplicate_file_rows": len(duplicate_rows),
            "conflicting_file_rows": len(conflicting_rows),
            "eligible_unique_audio": len(eligible_rows),
        },
        "genre_counts_before_validation": dict(sorted(genre_counts.items())),
        "eligible_genre_counts": dict(sorted(eligible_genres.items())),
        "expected_genres": sorted(EXPECTED_GENRES),
        "missing_expected_genres": sorted(EXPECTED_GENRES - set(genre_counts)),
        "unexpected_genres": sorted(set(genre_counts) - EXPECTED_GENRES),
        "artifacts": [
            "duplicate_groups.csv",
            "corrupt_audio.csv",
            "conflicting_labels.csv",
            "eligible_audio.csv",
        ],
    }

    with (OUTPUT_ROOT / "audit_manifest.json").open(
        "w", encoding="utf-8"
    ) as stream:
        json.dump(manifest, stream, indent=2, ensure_ascii=False)

    print("\n========== GTZAN AUDIT RESULT ==========")
    for key, value in manifest["counts"].items():
        print(f"{key}: {value}")

    print("\n========== ELIGIBLE TRACKS BY GENRE ==========")
    for genre, count in sorted(eligible_genres.items()):
        print(f"{genre}: {count}")

    print("\n========== CORRUPT FILES ==========")
    for row in corrupt_rows:
        print(f"{row['relative_path']} -> {row['error']}")

    print("\n========== CONFLICTING LABEL GROUPS ==========")
    for row in conflicting_rows:
        print(
            f"{row['relative_path']} | "
            f"labels={row['conflicting_labels']} | "
            f"sha256={row['sha256']}"
        )

    print(f"\nAudit artifacts written to: {OUTPUT_ROOT}")
    print("Original audio files were not modified.")

    if len(files) != 1000:
        print(
            f"WARNING: expected 1000 WAV candidates based on the prior audit; "
            f"found {len(files)}."
        )
    if len(eligible_rows) != 984:
        print(
            f"WARNING: expected 984 eligible unique tracks based on the "
            f"prior audit; calculated {len(eligible_rows)}. "
            "Inspect the CSV artifacts before using this dataset."
        )
    else:
        print("PASS: eligible track count matches the previously reported 984.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
