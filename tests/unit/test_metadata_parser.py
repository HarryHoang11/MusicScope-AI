"""Unit tests for MTG-Jamendo TSV metadata parsing."""

from pathlib import Path

import pytest

from src.ingestion.metadata import parse_autotagging_tsv, summarize_tag_distributions


def test_parse_autotagging_tsv_variable_columns(tmp_path: Path) -> None:
    sample = tmp_path / "sample.tsv"
    sample.write_text(
        "\n".join(
            [
                "TRACK_ID\tARTIST_ID\tALBUM_ID\tPATH\tDURATION\tTAGS",
                "track_0000241\tartist_000005\talbum_000033\t41/241.mp3\t340.1\tgenre---rock",
                "track_0000247\tartist_000005\talbum_000033\t47/247.mp3\t85.9\tgenre---pop\tgenre---rock\tinstrument---guitar\tmood/theme---happy",
                "bad_id\tartist_000005\talbum_000033\t48/248.mp3\t100.0\tgenre---rock",
                "track_0000249\tartist_000005\talbum_000033\t49/249.mp3\t-5.0\tgenre---rock",
            ]
        ),
        encoding="utf-8",
    )
    records, summary = parse_autotagging_tsv(sample)
    assert summary["valid_row_count"] == 2
    assert summary["malformed_row_count"] == 2
    assert summary["min_columns"] == 6
    assert summary["max_columns"] == 9
    assert records[1].genre_tags == ("pop", "rock")
    assert records[1].instrument_tags == ("guitar",)
    assert records[1].mood_theme_tags == ("happy",)

    stats = summarize_tag_distributions(records)
    assert stats["genre"]["multi_label_tracks"] == 1
    assert stats["total_unique_tags"] == 4


def test_parse_autotagging_tsv_rejects_bad_header(tmp_path: Path) -> None:
    bad = tmp_path / "bad_header.tsv"
    bad.write_text("COL1\tCOL2\n1\t2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Unexpected header"):
        parse_autotagging_tsv(bad)


def test_real_downloaded_split0_genre_train_schema() -> None:
    tsv = Path("data/raw/metadata/data/splits/split-0/autotagging_genre-train.tsv")
    if not tsv.is_file():
        pytest.skip("Optional downloaded MTG-Jamendo metadata is not present in this clean checkout")
    records, summary = parse_autotagging_tsv(tsv)
    assert summary["valid_row_count"] == 32572
    assert summary["malformed_row_count"] == 0
    assert len(summary["duplicate_track_ids"]) == 0
    assert len(records) == 32572
