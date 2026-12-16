"""Unified adapter registry exports."""

from src.data.adapters.base_adapter import (
    STANDARD_METADATA_COLUMNS,
    BaseDatasetAdapter,
    DatasetDescriptor,
    DatasetVerificationManifest,
    assign_artist_grouped_splits,
    audit_audio_paths,
    compute_file_digest,
)
from src.data.adapters.dataset_registry import (
    ADAPTER_CLASSES,
    build_cross_dataset_summary_df,
    get_adapter,
    get_all_descriptors,
    inspect_all_datasets,
    list_dataset_ids,
)
from src.data.adapters.fma_adapter import FMAAdapter
from src.data.adapters.gtzan_adapter import GTZANAdapter
from src.data.adapters.magnatagatune_adapter import MagnaTagATuneAdapter
from src.data.adapters.mtg_adapter import MTGJamendoAdapter

__all__ = [
    "ADAPTER_CLASSES",
    "BaseDatasetAdapter",
    "DatasetDescriptor",
    "DatasetVerificationManifest",
    "FMAAdapter",
    "GTZANAdapter",
    "MTGJamendoAdapter",
    "MagnaTagATuneAdapter",
    "STANDARD_METADATA_COLUMNS",
    "assign_artist_grouped_splits",
    "audit_audio_paths",
    "build_cross_dataset_summary_df",
    "compute_file_digest",
    "get_adapter",
    "get_all_descriptors",
    "inspect_all_datasets",
    "list_dataset_ids",
]
