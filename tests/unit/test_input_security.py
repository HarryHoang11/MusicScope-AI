"""Regression tests for untrusted dashboard search and filter input."""

import pandas as pd
import pytest

from src.services.analytics_service import filter_metadata_catalog


def _catalog() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "split": "train", "license_category": "CC BY", "eligibility_decision": "ELIGIBLE",
                "genre_tags": "rock|.*", "n_genre_tags": 2, "n_instrument_tags": 0,
                "n_mood_theme_tags": 0, "artist_id": "artist_1", "artist_name": "A[rtist",
                "track_title": "Song [one",
            },
            {
                "split": "test", "license_category": "CC BY", "eligibility_decision": "ELIGIBLE",
                "genre_tags": "pop", "n_genre_tags": 1, "n_instrument_tags": 0,
                "n_mood_theme_tags": 0, "artist_id": "artist_2", "artist_name": "Other",
                "track_title": "Song two",
            },
        ]
    )


def test_genre_filter_treats_regex_metacharacters_as_literal_tokens() -> None:
    result = filter_metadata_catalog(_catalog(), genre=".*")
    assert result["artist_id"].tolist() == ["artist_1"]


def test_artist_search_treats_regex_metacharacters_as_literal_text() -> None:
    result = filter_metadata_catalog(_catalog(), artist_query="[")
    assert result["artist_id"].tolist() == ["artist_1"]


def test_artist_search_rejects_excessive_query_length() -> None:
    with pytest.raises(ValueError, match="128 characters"):
        filter_metadata_catalog(_catalog(), artist_query="x" * 129)
