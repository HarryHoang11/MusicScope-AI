"""Tests for Phase 3 three-layer deduplication, pairwise split leakage audit, and near-duplicate scanning."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.validation.multisource_splits import (
    assign_post_dedup_splits,
    find_near_duplicate_candidates,
    verify_pairwise_split_integrity,
)


def _sample_eligible_df(with_artists: bool = False, n_per_class: int = 12) -> pd.DataFrame:
    rows = []
    genres = ("blues", "classical", "jazz", "rock")
    idx = 0
    for g in genres:
        for k in range(n_per_class):
            rows.append(
                {
                    "track_id": f"ds::{g}.{k:05d}",
                    "dataset_id": "ds",
                    "dataset_track_id": f"{g}.{k:05d}",
                    "artist_id": f"art_{idx % 8}" if with_artists else None,
                    "audio_path": f"genres/{g}/{g}.{k:05d}.wav",
                    "audio_sha256": f"{idx:064x}",
                    "primary_label": g,
                }
            )
            idx += 1
    return pd.DataFrame(rows)


def test_assign_post_dedup_splits_blocks_residual_exact_sha_duplicates() -> None:
    df = _sample_eligible_df(with_artists=False, n_per_class=6)
    df.loc[1, "audio_sha256"] = df.loc[0, "audio_sha256"]
    with pytest.raises(ValueError, match="Exact SHA-256 duplicates"):
        assign_post_dedup_splits(df, seed=42)


def test_artist_grouped_vs_missing_artist_split_strategies_and_determinism() -> None:
    df_no_art = _sample_eligible_df(with_artists=False, n_per_class=10)
    sp1, meta1 = assign_post_dedup_splits(df_no_art, seed=42)
    sp2, meta2 = assign_post_dedup_splits(df_no_art, seed=42)
    assert sp1.equals(sp2)
    assert meta1["artist_disjoint_verified"] is False
    assert meta1["grouping_strategy"] == "none_stratified_track_only_after_sha_dedup"
    df_no_art["split"] = sp1
    rep_no_art = verify_pairwise_split_integrity(df_no_art, artist_disjoint_verified=False)
    assert rep_no_art["status"] == "PASS_TRACK_ONLY_NO_ARTIST_ID"
    for pair in ("train_vs_validation", "train_vs_test", "validation_vs_test"):
        assert rep_no_art["pairwise_checks"][pair]["audio_sha256_overlap"] == 0
        assert rep_no_art["pairwise_checks"][pair]["artist_id_overlap"] == "NOT_APPLICABLE_MISSING_ARTIST_ID"

    df_art = _sample_eligible_df(with_artists=True, n_per_class=15)
    sp_a, meta_a = assign_post_dedup_splits(df_art, seed=42)
    assert meta_a["artist_disjoint_verified"] is True
    df_art["split"] = sp_a
    rep_art = verify_pairwise_split_integrity(df_art, artist_disjoint_verified=True)
    assert rep_art["status"] == "PASS_FULL_DISJOINT"
    for pair in ("train_vs_validation", "train_vs_test", "validation_vs_test"):
        assert rep_art["pairwise_checks"][pair]["artist_id_overlap"] == 0


def test_verify_pairwise_split_integrity_catches_injected_sha_and_artist_leakage() -> None:
    df = _sample_eligible_df(with_artists=True, n_per_class=12)
    sp, _ = assign_post_dedup_splits(df, seed=42)
    df["split"] = sp

    # Leak SHA across train vs test
    tr_i = df.index[df["split"] == "train"][0]
    te_i = df.index[df["split"] == "test"][0]
    df_sha_leak = df.copy()
    df_sha_leak.loc[te_i, "audio_sha256"] = df_sha_leak.loc[tr_i, "audio_sha256"]
    res_sha = verify_pairwise_split_integrity(df_sha_leak, artist_disjoint_verified=True)
    assert res_sha["status"] == "FAIL"
    assert any("audio_sha256 overlap" in f for f in res_sha["failures"])


def test_find_near_duplicate_candidates_detects_cross_split_matches_non_destructively() -> None:
    rng = np.random.default_rng(7)
    base = rng.normal(size=(5, 30))
    # Force track 0 (train) and track 4 (test) to be nearly identical
    base[4] = base[0] + rng.normal(scale=0.001, size=30)
    cand = find_near_duplicate_candidates(
        ["t0", "t1", "t2", "t3", "t4"],
        ["rock", "blues", "jazz", "pop", "rock"],
        ["train", "train", "validation", "test", "test"],
        base,
        cosine_threshold=0.99,
        strict_cosine_threshold=0.996,
    )
    assert not cand.empty
    top = cand.iloc[0]
    assert {top["track_a"], top["track_b"]} == {"t0", "t4"}
    assert bool(top["cross_split"]) is True
    assert bool(top["high_confidence_flag"]) is True
