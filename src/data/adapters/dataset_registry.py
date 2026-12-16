"""Central registry and honest cross-dataset inventory for MusicScope AI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.data.adapters.base_adapter import BaseDatasetAdapter, DatasetDescriptor, DatasetVerificationManifest
from src.data.adapters.fma_adapter import FMAAdapter
from src.data.adapters.gtzan_adapter import GTZANAdapter
from src.data.adapters.magnatagatune_adapter import MagnaTagATuneAdapter
from src.data.adapters.mtg_adapter import MTGJamendoAdapter

ADAPTER_CLASSES: dict[str, type[BaseDatasetAdapter]] = {
    "mtg_jamendo": MTGJamendoAdapter,
    "magnatagatune": MagnaTagATuneAdapter,
    "gtzan": GTZANAdapter,
    "fma_small": FMAAdapter,
}


def list_dataset_ids() -> list[str]:
    """Return supported dataset identifiers ordered by research priority."""
    return ["mtg_jamendo", "magnatagatune", "gtzan", "fma_small"]


def get_adapter(dataset_id: str, root_dir: Path | None = None, **kwargs: Any) -> BaseDatasetAdapter:
    """Instantiate adapter for a supported dataset ID."""
    cls = ADAPTER_CLASSES.get(dataset_id)
    if cls is None:
        raise ValueError(f"Unsupported dataset_id {dataset_id!r}. Valid options: {list_dataset_ids()}")
    return cls(root_dir=root_dir, **kwargs) if kwargs else cls(root_dir=root_dir)


def get_all_descriptors() -> list[DatasetDescriptor]:
    """Return descriptors across primary and backup datasets."""
    return [get_adapter(ds_id).get_descriptor() for ds_id in list_dataset_ids()]


def inspect_all_datasets(
    verify_audio: bool = False,
    max_audio_checks: int | None = None,
    custom_roots: dict[str, Path] | None = None,
) -> dict[str, DatasetVerificationManifest]:
    """Inspect real on-disk status for all registered datasets."""
    out: dict[str, DatasetVerificationManifest] = {}
    roots = custom_roots or {}
    for ds_id in list_dataset_ids():
        adapter = get_adapter(ds_id, root_dir=roots.get(ds_id))
        out[ds_id] = adapter.inspect_status(verify_audio=verify_audio, max_audio_checks=max_audio_checks)
    return out


def build_cross_dataset_summary_df(
    manifests: dict[str, DatasetVerificationManifest] | None = None,
) -> pd.DataFrame:
    """Create non-equated comparison table documenting scope, taxonomy, license, and local readiness."""
    resolved = manifests if manifests is not None else inspect_all_datasets(verify_audio=False)
    rows: list[dict[str, Any]] = []
    for ds_id in list_dataset_ids():
        desc = get_adapter(ds_id).get_descriptor()
        m = resolved[ds_id]
        rows.append(
            {
                "dataset_id": ds_id,
                "display_name": desc.display_name,
                "priority": desc.priority,
                "role": desc.role,
                "task_type": desc.task_type,
                "taxonomy_name": desc.taxonomy_name,
                "overall_status": m.overall_status,
                "metadata_available": m.metadata_available,
                "audio_available": m.audio_available,
                "track_count_metadata": m.track_count_metadata,
                "track_count_usable": m.track_count_usable,
                "audio_files_valid": m.audio_files_valid,
                "audio_files_corrupted": m.audio_files_corrupted,
                "tag_count": m.tag_count,
                "license_status": desc.license_status,
                "cross_taxonomy_comparable": False,
            }
        )
    return pd.DataFrame(rows)
