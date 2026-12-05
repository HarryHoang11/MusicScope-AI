"""Tests for deterministic experiment provenance manifests."""

import pytest

from src.evaluation.reproducibility import (
    build_reproducibility_manifest,
    compare_reproducibility_manifests,
)


def _manifest(**overrides):
    args = {
        "experiment_name": "baseline-run",
        "model_name": "LogisticRegression_OVR",
        "config": {"seed": 42, "thresholds": [0.3, 0.5]},
        "dataset_fingerprint": "a" * 64,
        "split_id": "split-0",
        "random_seed": 42,
        "library_versions": {"numpy": "2.2.0", "scikit-learn": "1.7.0"},
        "source_revision": "b" * 40,
    }
    args.update(overrides)
    return build_reproducibility_manifest(**args)


def test_manifest_is_stable_for_identical_inputs():
    assert _manifest() == _manifest()


def test_config_order_does_not_change_config_fingerprint():
    first = _manifest(config={"seed": 42, "thresholds": [0.3, 0.5]})
    second = _manifest(config={"thresholds": [0.3, 0.5], "seed": 42})
    assert first["config_sha256"] == second["config_sha256"]
    assert first["manifest_sha256"] == second["manifest_sha256"]


@pytest.mark.parametrize(
    "overrides",
    [
        {"dataset_fingerprint": "bad"},
        {"split_id": "../test"},
        {"random_seed": -1},
        {"random_seed": True},
        {"library_versions": {}},
        {"source_revision": "not-a-commit"},
    ],
)
def test_invalid_provenance_is_rejected(overrides):
    with pytest.raises(ValueError):
        _manifest(**overrides)


def test_manifest_comparison_detects_changed_dataset_or_config():
    first = _manifest()
    same = _manifest()
    changed = _manifest(dataset_fingerprint="c" * 64)
    assert compare_reproducibility_manifests(first, same)["reproducible_match"] is True
    result = compare_reproducibility_manifests(first, changed)
    assert result["reproducible_match"] is False
    assert "dataset_sha256" in result["differences"]


def test_manifest_comparison_detects_library_version_drift():
    first = _manifest()
    second = _manifest(library_versions={"numpy": "2.2.1", "scikit-learn": "1.7.0"})
    result = compare_reproducibility_manifests(first, second)
    assert result["reproducible_match"] is False
    assert "library_versions" in result["differences"]


def test_manifest_comparison_rejects_tampered_manifest():
    first = _manifest()
    second = _manifest()
    second["random_seed"] = 123
    with pytest.raises(ValueError, match="integrity"):
        compare_reproducibility_manifests(first, second)
