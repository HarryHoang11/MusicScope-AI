"""Leakage and split-integrity tests for official MTG-Jamendo splits."""

import json
from pathlib import Path

import pytest

from src.validation.splits import SplitLeakageError, audit_cross_split_checksums, audit_split_partitions


def _write_tsv(path: Path, rows: list[str]) -> Path:
    path.write_text(
        "\n".join(["TRACK_ID\tARTIST_ID\tALBUM_ID\tPATH\tDURATION\tTAGS", *rows]),
        encoding="utf-8",
    )
    return path


def test_split_audit_raises_on_artist_overlap(tmp_path: Path) -> None:
    files = {
        "train": _write_tsv(tmp_path / "tr.tsv", ["track_0000001\tartist_000001\talbum_000001\t01/1.mp3\t60.0\tgenre---rock"]),
        "validation": _write_tsv(tmp_path / "va.tsv", ["track_0000002\tartist_000001\talbum_000002\t02/2.mp3\t60.0\tgenre---pop"]),
        "test": _write_tsv(tmp_path / "te.tsv", ["track_0000003\tartist_000003\talbum_000003\t03/3.mp3\t60.0\tgenre---jazz"]),
    }
    with pytest.raises(SplitLeakageError):
        audit_split_partitions(files, split_name="synthetic", raise_on_leakage=True)


def test_split_audit_raises_on_track_overlap(tmp_path: Path) -> None:
    files = {
        "train": _write_tsv(tmp_path / "tr.tsv", ["track_0000001\tartist_000001\talbum_000001\t01/1.mp3\t60.0\tgenre---rock"]),
        "validation": _write_tsv(tmp_path / "va.tsv", ["track_0000002\tartist_000002\talbum_000002\t02/2.mp3\t60.0\tgenre---pop"]),
        "test": _write_tsv(tmp_path / "te.tsv", ["track_0000001\tartist_000003\talbum_000003\t01/1.mp3\t60.0\tgenre---jazz"]),
    }
    with pytest.raises(SplitLeakageError):
        audit_split_partitions(files, split_name="synthetic", raise_on_leakage=True)


def test_cross_split_checksum_detection(tmp_path: Path) -> None:
    files = {
        "train": _write_tsv(tmp_path / "tr.tsv", ["track_0000001\tartist_000001\talbum_000001\t01/1.mp3\t60.0\tgenre---rock"]),
        "validation": _write_tsv(tmp_path / "va.tsv", ["track_0000002\tartist_000002\talbum_000002\t02/2.mp3\t60.0\tgenre---pop"]),
        "test": _write_tsv(tmp_path / "te.tsv", ["track_0000003\tartist_000003\talbum_000003\t03/3.mp3\t60.0\tgenre---jazz"]),
    }
    sha_map = {"track_0000001": "dup_sha", "track_0000002": "unique_sha", "track_0000003": "dup_sha"}
    res = audit_cross_split_checksums(files, sha_map)
    assert res["cross_split_duplicate_hash_count"] == 1
    assert res["cross_split_affected_track_ids"] == ["track_0000001", "track_0000003"]


def test_real_split_audit_json_passes_id_checks() -> None:
    audit = json.loads(Path("data/splits/split_audit.json").read_text(encoding="utf-8"))
    assert audit["artist_and_track_id_status"] == "PASS"
    for subset in ("overall", "genre_subset"):
        assert audit[subset]["status"] == "PASS"
        assert all(v == 0 for v in audit[subset]["artist_overlap_counts"].values())
        assert all(v == 0 for v in audit[subset]["track_overlap_counts"].values())
