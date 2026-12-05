"""Deterministic provenance manifests for reproducible ML experiments."""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any


def _canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _require_sha256(value: str, field: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", value):
        raise ValueError(f"{field} must be a SHA-256 hex digest")
    return value.lower()


def build_reproducibility_manifest(
    *,
    experiment_name: str,
    model_name: str,
    config: dict[str, Any],
    dataset_fingerprint: str,
    split_id: str,
    random_seed: int,
    library_versions: dict[str, str],
    source_revision: str | None = None,
) -> dict[str, Any]:
    """Build a stable manifest; no data, model, or training operation is performed."""
    if not isinstance(experiment_name, str) or not experiment_name.strip() or len(experiment_name) > 120:
        raise ValueError("experiment_name must be a non-empty string of at most 120 characters")
    if not isinstance(model_name, str) or not model_name.strip() or len(model_name) > 120:
        raise ValueError("model_name must be a non-empty string of at most 120 characters")
    if not isinstance(config, dict) or not config:
        raise ValueError("config must be a non-empty dictionary")
    if not isinstance(split_id, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", split_id):
        raise ValueError("split_id contains unsupported characters")
    if isinstance(random_seed, bool) or not isinstance(random_seed, int) or not 0 <= random_seed <= 2**32 - 1:
        raise ValueError("random_seed must be an integer in [0, 2**32 - 1]")
    if not isinstance(library_versions, dict) or not library_versions:
        raise ValueError("library_versions must be a non-empty dictionary")
    versions: dict[str, str] = {}
    for name, version in library_versions.items():
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", name):
            raise ValueError("invalid library name")
        if not isinstance(version, str) or not version.strip() or len(version) > 80:
            raise ValueError(f"invalid version for library {name}")
        versions[name] = version.strip()
    if source_revision is not None and (
        not isinstance(source_revision, str) or not re.fullmatch(r"[a-fA-F0-9]{40}", source_revision)
    ):
        raise ValueError("source_revision must be a 40-character Git commit SHA")

    dataset_sha = _require_sha256(dataset_fingerprint, "dataset_fingerprint")
    config_sha = _canonical_sha256(config)
    payload = {
        "schema_version": 1,
        "experiment_name": experiment_name.strip(),
        "model_name": model_name.strip(),
        "dataset_sha256": dataset_sha,
        "config_sha256": config_sha,
        "split_id": split_id,
        "random_seed": random_seed,
        "library_versions": dict(sorted(versions.items())),
        "source_revision": source_revision.lower() if source_revision else None,
    }
    payload["manifest_sha256"] = _canonical_sha256(payload)
    return payload


def _validate_manifest_integrity(manifest: dict[str, Any]) -> None:
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("unsupported reproducibility manifest")
    supplied = manifest.get("manifest_sha256")
    payload = {key: value for key, value in manifest.items() if key != "manifest_sha256"}
    if not isinstance(supplied, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", supplied):
        raise ValueError("manifest_sha256 is missing or invalid")
    if _canonical_sha256(payload) != supplied.lower():
        raise ValueError("manifest integrity check failed")


def compare_reproducibility_manifests(
    first: dict[str, Any],
    second: dict[str, Any],
) -> dict[str, Any]:
    """Report whether two intact manifests describe the same conditions."""
    _validate_manifest_integrity(first)
    _validate_manifest_integrity(second)
    keys = (
        "model_name",
        "dataset_sha256",
        "config_sha256",
        "split_id",
        "random_seed",
        "library_versions",
        "source_revision",
    )
    differences = {
        key: {"first": first.get(key), "second": second.get(key)}
        for key in keys
        if first.get(key) != second.get(key)
    }
    return {"reproducible_match": not differences, "differences": differences}
