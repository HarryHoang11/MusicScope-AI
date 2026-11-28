"""Integration tests verifying leak-free ML suite, strict real-audio guards, and no synthetic model persistence."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.classification.multilabel import (
    assert_artist_and_track_disjoint,
    save_verified_model_bundle,
    train_and_evaluate_multilabel_suite,
)
from src.config import inspect_platform_status
from src.evaluation.metrics import compute_threshold_sensitivity
from src.feature_extraction.extractor import FEATURE_NAMES
from src.preprocessing.dataset_builder import load_metadata_catalog, load_or_create_synthetic_demo


def test_status_and_real_training_guard() -> None:
    st = inspect_platform_status()
    assert st.metadata_available is True
    assert st.metadata_tracks_count == 55609
    assert st.audio_status == "BLOCKED"
    assert st.trained_model_available is False
    assert st.spotify_allowed is False

    # Confirm real metadata catalog is clean and shows 0 local audio
    cat = load_metadata_catalog()
    assert len(cat) == 55609
    assert int(cat["is_pilot_candidate"].sum()) == 349
    assert int(cat["audio_available_locally"].sum()) == 0

    synth_marked_real = load_or_create_synthetic_demo().copy()
    synth_marked_real["is_synthetic"] = False
    with pytest.raises(RuntimeError, match="TRAINING BLOCKED"):
        train_and_evaluate_multilabel_suite(synth_marked_real, list(FEATURE_NAMES), allow_synthetic=False)

    synth_df = load_or_create_synthetic_demo()
    with pytest.raises(RuntimeError, match="allow_synthetic=True"):
        train_and_evaluate_multilabel_suite(synth_df, list(FEATURE_NAMES), allow_synthetic=False)


def test_artist_disjoint_guard_detects_cross_split_leakage() -> None:
    bad_df = pd.DataFrame({
        "track_id": ["t1", "t2"],
        "artist_id": ["same_artist", "same_artist"],
        "split": ["train", "test"],
    })
    with pytest.raises(ValueError, match="Leakage detected"):
        assert_artist_and_track_disjoint(bad_df)


def test_end_to_end_synthetic_multilabel_benchmark_and_refuse_save(tmp_path: Path) -> None:
    synth_df = load_or_create_synthetic_demo()
    suite = train_and_evaluate_multilabel_suite(
        synth_df,
        feature_cols=list(FEATURE_NAMES),
        top_k_labels=6,
        min_train_support=5,
        pca_components=0.95,
        allow_synthetic=True,
    )
    assert suite["is_synthetic"] is True
    assert "SYNTHETIC" in suite["data_origin"]
    assert suite["partition_counts"]["train"] > 0
    assert suite["partition_counts"]["validation"] > 0
    assert suite["partition_counts"]["test"] > 0

    comp = suite["comparison_df"]
    expected_models = {
        "DummyPriorBaseline",
        "LogisticRegression_OVR",
        "RandomForest_OVR",
        "LinearSVC_Calibrated_OVR",
    }
    assert set(comp["model"]) == expected_models
    assert ((comp["micro_f1"] >= 0.0) & (comp["micro_f1"] <= 1.0)).all()
    assert ((comp["hamming_loss"] >= 0.0) & (comp["hamming_loss"] <= 1.0)).all()

    lr_eval = suite["models"]["LogisticRegression_OVR"]["test_eval"]
    assert set(lr_eval["per_label_df"]["label"]) == set(suite["vocabulary"])
    assert len(lr_eval["pr_curves"]) > 0

    sens = compute_threshold_sensitivity(
        np.array([[1, 0], [0, 1], [1, 1]]),
        np.array([[0.8, 0.2], [0.1, 0.9], [0.6, 0.7]]),
    )
    assert len(sens) == 8

    with pytest.raises(RuntimeError, match="Refusing to persist synthetic"):
        save_verified_model_bundle(suite, tmp_path / "synthetic_should_fail.joblib")
