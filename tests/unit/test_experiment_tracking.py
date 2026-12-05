"""Tests for provenance-aware experiment tracking and metric validation."""

import math

import pytest

from src.evaluation.experiment_tracking import (
    build_experiment_record,
    compare_experiment_metrics,
    validate_classification_metrics,
)


GOOD = {
    "micro_precision": 0.8,
    "micro_recall": 0.7,
    "micro_f1": 0.746,
    "macro_f1": 0.61,
    "weighted_f1": 0.72,
    "hamming_loss": 0.12,
    "subset_accuracy": 0.55,
}


def test_synthetic_preview_never_becomes_production_evidence():
    record = build_experiment_record(
        model_name="LogisticRegression_OVR",
        metrics=GOOD,
        split_name="test",
        is_synthetic=True,
        audio_verified=False,
        dataset_fingerprint="a" * 64,
        model_artifact_verified=True,
    )
    assert record["evidence_status"] == "SYNTHETIC_OR_UNVERIFIED"
    assert record["production_evaluation_eligible"] is False


def test_real_verified_test_record_requires_verified_model_artifact():
    kwargs = dict(
        model_name="LogisticRegression_OVR",
        metrics=GOOD,
        split_name="test",
        is_synthetic=False,
        audio_verified=True,
        dataset_fingerprint="b" * 64,
    )
    pending = build_experiment_record(**kwargs)
    accepted = build_experiment_record(**kwargs, model_artifact_verified=True)
    assert pending["evidence_status"] == "REAL_VERIFIED"
    assert pending["production_evaluation_eligible"] is False
    assert accepted["production_evaluation_eligible"] is True


def test_validation_split_is_not_final_production_evaluation():
    record = build_experiment_record(
        model_name="RandomForest_OVR",
        metrics=GOOD,
        split_name="validation",
        is_synthetic=False,
        audio_verified=True,
        dataset_fingerprint="c" * 64,
        model_artifact_verified=True,
    )
    assert record["production_evaluation_eligible"] is False


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -0.01, 1.01, "not-a-number"])
def test_metric_values_must_be_finite_and_in_range(value):
    with pytest.raises(ValueError):
        validate_classification_metrics({"micro_f1": value})


def test_unknown_regression_metric_is_rejected_for_multilabel_classifier():
    with pytest.raises(ValueError, match="unsupported"):
        validate_classification_metrics({"mae": 0.2})


def test_invalid_fingerprint_and_split_are_rejected():
    args = dict(
        model_name="Baseline",
        metrics=GOOD,
        split_name="test",
        is_synthetic=False,
        audio_verified=True,
    )
    with pytest.raises(ValueError, match="SHA-256"):
        build_experiment_record(**args, dataset_fingerprint="not-a-hash")
    with pytest.raises(ValueError, match="split_name"):
        build_experiment_record(**{**args, "split_name": "train"})


def test_metric_comparison_returns_candidate_minus_baseline():
    candidate = {"metrics": {"micro_f1": 0.8, "hamming_loss": 0.1}}
    baseline = {"metrics": {"micro_f1": 0.7, "hamming_loss": 0.2}}
    delta = compare_experiment_metrics(candidate, baseline)
    assert delta == {"hamming_loss": pytest.approx(-0.1), "micro_f1": pytest.approx(0.1)}
