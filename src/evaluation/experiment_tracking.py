"""Auditable experiment records and evaluation-readiness gates.

This module records supplied evaluation outputs; it never trains a model and
never upgrades synthetic or unverified results into production evidence.
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any

METRIC_RANGES = {
    "micro_precision": (0.0, 1.0),
    "micro_recall": (0.0, 1.0),
    "micro_f1": (0.0, 1.0),
    "macro_precision": (0.0, 1.0),
    "macro_recall": (0.0, 1.0),
    "macro_f1": (0.0, 1.0),
    "weighted_f1": (0.0, 1.0),
    "hamming_loss": (0.0, 1.0),
    "subset_accuracy": (0.0, 1.0),
}


def validate_classification_metrics(metrics: dict[str, Any]) -> dict[str, float]:
    """Validate known multi-label metrics and return finite normalized floats."""
    if not isinstance(metrics, dict) or not metrics:
        raise ValueError("metrics must be a non-empty dictionary")
    normalized: dict[str, float] = {}
    for name, value in metrics.items():
        if name not in METRIC_RANGES:
            raise ValueError(f"unsupported classification metric: {name}")
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"metric {name} must be numeric") from exc
        low, high = METRIC_RANGES[name]
        if not math.isfinite(number) or not low <= number <= high:
            raise ValueError(f"metric {name} is outside its valid range")
        normalized[name] = number
    return normalized


def build_experiment_record(
    *,
    model_name: str,
    metrics: dict[str, Any],
    split_name: str,
    is_synthetic: bool,
    audio_verified: bool,
    dataset_fingerprint: str | None = None,
    model_artifact_verified: bool = False,
    random_state: int = 42,
) -> dict[str, Any]:
    """Create a provenance-aware record with conservative readiness labels."""
    if not isinstance(model_name, str) or not model_name.strip() or len(model_name) > 120:
        raise ValueError("model_name must be a non-empty string of at most 120 characters")
    if split_name not in {"validation", "test"}:
        raise ValueError("split_name must be validation or test")
    if not isinstance(is_synthetic, bool) or not isinstance(audio_verified, bool):
        raise ValueError("provenance flags must be boolean")
    if not isinstance(model_artifact_verified, bool):
        raise ValueError("model_artifact_verified must be boolean")
    if isinstance(random_state, bool) or not isinstance(random_state, int):
        raise ValueError("random_state must be an integer")
    if dataset_fingerprint is not None and not re.fullmatch(r"[a-fA-F0-9]{64}", dataset_fingerprint):
        raise ValueError("dataset_fingerprint must be a SHA-256 hex digest")

    normalized_metrics = validate_classification_metrics(metrics)
    real_evidence = not is_synthetic and audio_verified and bool(dataset_fingerprint)
    production_eligible = real_evidence and model_artifact_verified and split_name == "test"

    return {
        "schema_version": 1,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_name": model_name.strip(),
        "split_name": split_name,
        "random_state": random_state,
        "provenance": {
            "is_synthetic": is_synthetic,
            "audio_verified": audio_verified,
            "dataset_fingerprint_sha256": dataset_fingerprint.lower() if dataset_fingerprint else None,
            "model_artifact_verified": model_artifact_verified,
        },
        "metrics": normalized_metrics,
        "evidence_status": "REAL_VERIFIED" if real_evidence else "SYNTHETIC_OR_UNVERIFIED",
        "production_evaluation_eligible": production_eligible,
    }


def compare_experiment_metrics(
    candidate: dict[str, Any],
    baseline: dict[str, Any],
) -> dict[str, float]:
    """Return candidate-minus-baseline deltas for shared metric keys."""
    candidate_metrics = validate_classification_metrics(candidate.get("metrics", {}))
    baseline_metrics = validate_classification_metrics(baseline.get("metrics", {}))
    shared = sorted(candidate_metrics.keys() & baseline_metrics.keys())
    if not shared:
        raise ValueError("experiments have no comparable metrics")
    return {name: candidate_metrics[name] - baseline_metrics[name] for name in shared}
