"""Regression tests for robust multi-label evaluation and threshold selection."""

import numpy as np
import pytest

from src.classification.multilabel import select_train_genre_vocabulary, tune_thresholds_on_validation
from src.evaluation.metrics import bootstrap_metric_intervals


def test_vocabulary_excludes_labels_without_negative_training_examples():
    genres = [["all_tracks", "rock"], ["all_tracks", "pop"], ["all_tracks", "rock"], ["all_tracks", "jazz"], ["all_tracks", "ambient"]]
    assert select_train_genre_vocabulary(genres, top_k=8, min_support=2) == ["rock"]


def test_threshold_tuning_uses_neutral_default_for_single_class_validation_label():
    y_true = np.array([[1, 0], [1, 0], [1, 0], [1, 0]])
    y_prob = np.array([[0.9, 0.1], [0.8, 0.2], [0.7, 0.8], [0.6, 0.9]])
    thresholds = tune_thresholds_on_validation(y_true, y_prob)
    assert thresholds[0] == 0.5
    assert thresholds[1] == 0.5


def test_threshold_tuning_rejects_invalid_probability_values():
    with pytest.raises(ValueError, match="finite probabilities"):
        tune_thresholds_on_validation(np.array([[0], [1]]), np.array([[0.2], [1.2]]))


def test_threshold_tuning_prefers_neutral_threshold_on_equal_f1():
    y_true = np.array([[0], [1]])
    y_prob = np.array([[0.5], [0.5]])
    thresholds = tune_thresholds_on_validation(y_true, y_prob, [0.2, 0.5, 0.8])
    assert thresholds.tolist() == [0.5]


def test_bootstrap_intervals_are_reproducible_and_bounded():
    y_true = np.array([[1, 0], [0, 1], [1, 1], [0, 0], [1, 0]])
    y_pred = np.array([[1, 0], [0, 0], [1, 1], [0, 1], [0, 0]])
    first = bootstrap_metric_intervals(y_true, y_pred, n_bootstrap=200, random_state=17)
    second = bootstrap_metric_intervals(y_true, y_pred, n_bootstrap=200, random_state=17)
    assert first == second
    for metric in first.values():
        assert 0.0 <= metric["lower"] <= metric["median"] <= metric["upper"] <= 1.0


def test_bootstrap_intervals_reject_too_small_samples():
    with pytest.raises(ValueError, match="At least two"):
        bootstrap_metric_intervals(np.array([[1]]), np.array([[1]]))
