"""Unit tests for TRACK_ID uniqueness validation."""

from pathlib import Path

import pytest

from src.ingestion.metadata import parse_autotagging_tsv


def test_detects_duplicate_track_ids(tmp_path: Path) -> None:
    tsv = tmp_path / "dup.tsv"
    tsv.write_text(
        "\n".join(
            [
                "TRACK_ID\tARTIST_ID\tALBUM_ID\tPATH\tDURATION\tTAGS",
                "track_0000010\tartist_000001\talbum_000001\t10/10.mp3\t120.0\tgenre---rock",
                "track_0000010\tartist_000001\talbum_000001\t10/10.mp3\t120.0\tgenre---pop",
            ]
        ),
        encoding="utf-8",
    )
    _, summary = parse_autotagging_tsv(tsv)
    assert summary["duplicate_track_ids"] == ["track_0000010"]


def test_real_base_metadata_track_id_uniqueness() -> None:
    tsv = Path("data/raw/metadata/data/raw_30s_cleantags_50artists.tsv")
    if not tsv.is_file():
        pytest.skip("Optional downloaded MTG-Jamendo metadata is not present in this clean checkout")
    _, summary = parse_autotagging_tsv(tsv)
    assert summary["valid_row_count"] == summary["unique_track_count"] == 55609
    assert summary["duplicate_track_ids"] == []
