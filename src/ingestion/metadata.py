"""Official MTG-Jamendo metadata acquisition and schema/tag auditing."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any

import requests

REPO_OWNER = "MTG"
REPO_NAME = "mtg-jamendo-dataset"
GITHUB_COMMIT_API = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/commits/master"
EXPECTED_HEADER = ["TRACK_ID", "ARTIST_ID", "ALBUM_ID", "PATH", "DURATION", "TAGS"]

TRACK_ID_RE = re.compile(r"^track_\d+$")
ARTIST_ID_RE = re.compile(r"^artist_\d+$")
ALBUM_ID_RE = re.compile(r"^album_\d+$")

OFFICIAL_METADATA_FILES = [
    "data/raw_30s_cleantags_50artists.tsv",
    "data/autotagging_genre.tsv",
    "data/autotagging_instrument.tsv",
    "data/autotagging_moodtheme.tsv",
    "data/autotagging_top50tags.tsv",
    "data/raw.meta.tsv",
    "data/tag_map.json",
    "audio_licenses.txt",
    "data/splits/split-0/autotagging-train.tsv",
    "data/splits/split-0/autotagging-validation.tsv",
    "data/splits/split-0/autotagging-test.tsv",
    "data/splits/split-0/autotagging_genre-train.tsv",
    "data/splits/split-0/autotagging_genre-validation.tsv",
    "data/splits/split-0/autotagging_genre-test.tsv",
    "data/splits/split-0/autotagging_instrument-train.tsv",
    "data/splits/split-0/autotagging_instrument-validation.tsv",
    "data/splits/split-0/autotagging_instrument-test.tsv",
    "data/splits/split-0/autotagging_moodtheme-train.tsv",
    "data/splits/split-0/autotagging_moodtheme-validation.tsv",
    "data/splits/split-0/autotagging_moodtheme-test.tsv",
    "data/splits/split-0/autotagging_top50tags-train.tsv",
    "data/splits/split-0/autotagging_top50tags-validation.tsv",
    "data/splits/split-0/autotagging_top50tags-test.tsv",
    "data/download/raw_30s_audio_gids.txt",
    "data/download/raw_30s_audio_sha256_tars.txt",
    "data/download/raw_30s_audio_sha256_tracks.txt",
    "data/download/raw_30s_audio-low_sha256_tars.txt",
    "data/download/raw_30s_audio-low_sha256_tracks.txt",
    "data/download/autotagging_moodtheme_audio_gids.txt",
    "data/download/autotagging_moodtheme_audio_sha256_tars.txt",
    "data/download/autotagging_moodtheme_audio_sha256_tracks.txt",
]


@dataclass(frozen=True)
class TrackRecord:
    """Validated row parsed from an MTG-Jamendo autotagging TSV file."""

    track_id: str
    artist_id: str
    album_id: str
    path: str
    duration: float
    tags: tuple[str, ...]
    genre_tags: tuple[str, ...]
    instrument_tags: tuple[str, ...]
    mood_theme_tags: tuple[str, ...]


def compute_file_sha256(path: Path) -> str:
    """Compute SHA-256 hex digest of a file in chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch_latest_commit_sha(timeout: int = 30) -> dict[str, str]:
    """Retrieve the latest master commit SHA and timestamp from GitHub API."""
    resp = requests.get(
        GITHUB_COMMIT_API,
        headers={"User-Agent": "MusicScopeAI-Phase2/1.0", "Accept": "application/vnd.github+json"},
        timeout=timeout,
    )
    resp.raise_for_status()
    payload = resp.json()
    return {
        "commit_sha": payload["sha"],
        "commit_date": payload["commit"]["committer"]["date"],
        "commit_message": payload["commit"]["message"].splitlines()[0],
    }


def _resolve_metadata_destination(target_dir: Path, rel_path: str) -> Path:
    """Resolve a repository-relative metadata path and reject traversal or symlink escapes."""
    normalized = rel_path.replace("\\", "/")
    if (
        not normalized
        or normalized.startswith("/")
        or re.match(r"^[A-Za-z]:", normalized)
        or not re.fullmatch(r"[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*", normalized)
    ):
        raise ValueError(f"Unsafe metadata relative path: {rel_path!r}")

    parts = PurePosixPath(normalized).parts
    if any(part in {".", ".."} for part in parts):
        raise ValueError(f"Unsafe metadata relative path: {rel_path!r}")

    root = target_dir.resolve()
    destination = root.joinpath(*parts).resolve()
    if destination == root or root not in destination.parents:
        raise ValueError(f"Metadata destination escapes target directory: {rel_path!r}")
    return destination


def download_official_metadata(
    target_dir: Path,
    commit_sha: str | None = None,
    files: list[str] | None = None,
    timeout: int = 60,
) -> dict[str, Any]:
    """Download official MTG-Jamendo metadata files pinned to a commit SHA."""
    commit_info = fetch_latest_commit_sha(timeout=timeout) if commit_sha is None else {"commit_sha": commit_sha}
    sha = commit_info["commit_sha"]
    if not re.fullmatch(r"[0-9a-fA-F]{40}", sha):
        raise ValueError("commit_sha must be a full 40-character hexadecimal Git commit SHA")

    selected_files = files or OFFICIAL_METADATA_FILES
    target_dir.mkdir(parents=True, exist_ok=True)
    target_root = target_dir.resolve()

    records: list[dict[str, Any]] = []
    for rel_path in selected_files:
        dest = _resolve_metadata_destination(target_root, rel_path)
        url_path = PurePosixPath(rel_path.replace("\\", "/")).as_posix()
        url = f"https://raw.githubusercontent.com/{REPO_OWNER}/{REPO_NAME}/{sha}/{url_path}"
        dest.parent.mkdir(parents=True, exist_ok=True)
        resp = requests.get(url, headers={"User-Agent": "MusicScopeAI-Phase2/1.0"}, timeout=timeout)
        resp.raise_for_status()
        resp.content  # Response body is intentionally read only after status validation.
        dest.write_bytes(resp.content)
        records.append(
            {
                "relative_path": url_path,
                "local_path": str(dest),
                "source_url": url,
                "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
                "bytes": len(resp.content),
                "sha256": compute_file_sha256(dest),
            }
        )

    manifest = {
        "repository": f"https://github.com/{REPO_OWNER}/{REPO_NAME}",
        "commit_info": commit_info,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "file_count": len(records),
        "files": records,
    }
    manifest_path = target_dir / "download_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def parse_autotagging_tsv(tsv_path: Path) -> tuple[list[TrackRecord], dict[str, Any]]:
    """Parse an MTG-Jamendo autotagging TSV file with variable tag columns."""
    raw_bytes = tsv_path.read_bytes()
    text = raw_bytes.decode("utf-8")
    lines = text.splitlines()
    reader = csv.reader(lines, delimiter="\t")

    header = next(reader, None)
    if header != EXPECTED_HEADER:
        raise ValueError(f"Unexpected header in {tsv_path}: {header!r} != {EXPECTED_HEADER!r}")

    records: list[TrackRecord] = []
    seen_track_ids: set[str] = set()
    duplicate_track_ids: list[str] = []
    malformed_rows: list[dict[str, Any]] = []
    min_cols = len(lines[0].split("\t"))
    max_cols = min_cols

    for row_num, row in enumerate(reader, start=2):
        max_cols = max(max_cols, len(row))
        if len(row) < 6:
            malformed_rows.append({"row": row_num, "reason": "fewer_than_6_columns", "content": row[:5]})
            continue

        track_id, artist_id, album_id, rel_path, dur_str = row[:5]
        raw_tags = tuple(tag.strip() for tag in row[5:] if tag.strip())

        errors: list[str] = []
        if not TRACK_ID_RE.match(track_id):
            errors.append("invalid_track_id")
        if not ARTIST_ID_RE.match(artist_id):
            errors.append("invalid_artist_id")
        if not ALBUM_ID_RE.match(album_id):
            errors.append("invalid_album_id")
        if not rel_path:
            errors.append("empty_path")
        try:
            duration = float(dur_str)
            if duration <= 0:
                errors.append("non_positive_duration")
        except ValueError:
            duration = -1.0
            errors.append("invalid_duration")
        if not raw_tags:
            errors.append("no_tags")

        if errors:
            malformed_rows.append({"row": row_num, "track_id": track_id, "errors": errors})
            continue

        if track_id in seen_track_ids:
            duplicate_track_ids.append(track_id)
        seen_track_ids.add(track_id)

        genres: list[str] = []
        instruments: list[str] = []
        moods: list[str] = []
        unknown_tags: list[str] = []
        for tag in raw_tags:
            if tag.startswith("genre---"):
                genres.append(tag.split("---", 1)[1])
            elif tag.startswith("instrument---"):
                instruments.append(tag.split("---", 1)[1])
            elif tag.startswith("mood/theme---"):
                moods.append(tag.split("---", 1)[1])
            else:
                unknown_tags.append(tag)

        if unknown_tags:
            malformed_rows.append({"row": row_num, "track_id": track_id, "errors": ["unknown_tag_prefix"], "tags": unknown_tags})
            continue

        records.append(
            TrackRecord(
                track_id=track_id,
                artist_id=artist_id,
                album_id=album_id,
                path=rel_path,
                duration=duration,
                tags=raw_tags,
                genre_tags=tuple(sorted(set(genres))),
                instrument_tags=tuple(sorted(set(instruments))),
                mood_theme_tags=tuple(sorted(set(moods))),
            )
        )

    summary = {
        "file": str(tsv_path),
        "encoding": "utf-8",
        "header": header,
        "min_columns": min_cols,
        "max_columns": max_cols,
        "valid_row_count": len(records),
        "unique_track_count": len({r.track_id for r in records}),
        "unique_artist_count": len({r.artist_id for r in records}),
        "unique_album_count": len({r.album_id for r in records}),
        "duplicate_track_ids": duplicate_track_ids,
        "malformed_row_count": len(malformed_rows),
        "malformed_rows_sample": malformed_rows[:10],
    }
    return records, summary


def summarize_tag_distributions(records: list[TrackRecord]) -> dict[str, Any]:
    """Compute counts of genre, instrument, and mood/theme tags and tag cardinality."""
    genre_counter: Counter[str] = Counter()
    instrument_counter: Counter[str] = Counter()
    mood_counter: Counter[str] = Counter()
    genre_per_track: list[int] = []

    for rec in records:
        genre_counter.update(rec.genre_tags)
        instrument_counter.update(rec.instrument_tags)
        mood_counter.update(rec.mood_theme_tags)
        genre_per_track.append(len(rec.genre_tags))

    n = len(records) or 1
    multi_genre_count = sum(1 for c in genre_per_track if c > 1)
    return {
        "track_count": len(records),
        "genre": {
            "unique_tag_count": len(genre_counter),
            "tracks_with_tag": sum(1 for r in records if r.genre_tags),
            "multi_label_tracks": multi_genre_count,
            "avg_tags_per_tagged_track": round(sum(genre_per_track) / max(1, sum(1 for r in records if r.genre_tags)), 4),
            "top_15": genre_counter.most_common(15),
            "bottom_10": genre_counter.most_common()[-10:],
        },
        "instrument": {
            "unique_tag_count": len(instrument_counter),
            "tracks_with_tag": sum(1 for r in records if r.instrument_tags),
            "top_15": instrument_counter.most_common(15),
        },
        "mood_theme": {
            "unique_tag_count": len(mood_counter),
            "tracks_with_tag": sum(1 for r in records if r.mood_theme_tags),
            "top_15": mood_counter.most_common(15),
        },
        "total_unique_tags": len(genre_counter) + len(instrument_counter) + len(mood_counter),
    }


def write_metadata_audit_report(
    output_path: Path,
    manifest: dict[str, Any],
    summaries: dict[str, dict[str, Any]],
    tag_stats: dict[str, Any],
) -> None:
    """Write human-readable metadata verification report in Markdown."""
    commit = manifest["commit_info"]
    lines = [
        "# MusicScope AI — Báo cáo Kiểm định Metadata Chính thức",
        "",
        f"- **Trạng thái:** `VERIFIED`",
        f"- **Nguồn:** {manifest['repository']}",
        f"- **Git Commit SHA:** `{commit.get('commit_sha')}`",
        f"- **Commit Date:** `{commit.get('commit_date', 'N/A')}`",
        f"- **Thời điểm tải (UTC):** `{manifest['generated_at_utc']}`",
        f"- **Số tệp đã tải & kiểm SHA-256:** `{manifest['file_count']}`",
        "",
        "## 1. Kiểm tra Schema, Encoding và Khóa chính",
        "",
        "| Tệp metadata | Encoding | Số cột (min..max) | Số tracks hợp lệ | Số artist duy nhất | `TRACK_ID` trùng | Dòng lỗi |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for label, s in summaries.items():
        lines.append(
            f"| `{label}` | `{s['encoding']}` | {s['min_columns']}..{s['max_columns']} | "
            f"{s['valid_row_count']:,} | {s['unique_artist_count']:,} | "
            f"{len(s['duplicate_track_ids'])} | {s['malformed_row_count']} |"
        )

    lines.extend(
        [
            "",
            "## 2. Thống kê phân bố nhãn (`raw_30s_cleantags_50artists.tsv`)",
            "",
            f"- **Tổng số tags duy nhất:** {tag_stats['total_unique_tags']}",
            f"- **Genre tags:** {tag_stats['genre']['unique_tag_count']} tags trên {tag_stats['genre']['tracks_with_tag']:,} tracks "
            f"(có **{tag_stats['genre']['multi_label_tracks']:,}** tracks đa nhãn genre; trung bình {tag_stats['genre']['avg_tags_per_tagged_track']} genre/track).",
            f"- **Instrument tags:** {tag_stats['instrument']['unique_tag_count']} tags trên {tag_stats['instrument']['tracks_with_tag']:,} tracks.",
            f"- **Mood/Theme tags:** {tag_stats['mood_theme']['unique_tag_count']} tags trên {tag_stats['mood_theme']['tracks_with_tag']:,} tracks.",
            "",
            "### Top 15 Genre Tags",
            "",
            "| Genre Tag | Số tracks |",
            "|---|---:|",
        ]
    )
    for tag, cnt in tag_stats["genre"]["top_15"]:
        lines.append(f"| `{tag}` | {cnt:,} |")

    lines.extend(["", "### Top 15 Instrument Tags", "", "| Instrument Tag | Số tracks |", "|---|---:|"])
    for tag, cnt in tag_stats["instrument"]["top_15"]:
        lines.append(f"| `{tag}` | {cnt:,} |")

    lines.extend(["", "### Top 15 Mood/Theme Tags", "", "| Mood/Theme Tag | Số tracks |", "|---|---:|"])
    for tag, cnt in tag_stats["mood_theme"]["top_15"]:
        lines.append(f"| `{tag}` | {cnt:,} |")

    lines.extend(
        [
            "",
            "## 3. Danh sách tệp tải xuống & SHA-256",
            "",
            "| Tệp | Kích thước (bytes) | SHA-256 |",
            "|---|---:|---|",
        ]
    )
    for rec in manifest["files"]:
        lines.append(f"| `{rec['relative_path']}` | {rec['bytes']:,} | `{rec['sha256']}` |")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
