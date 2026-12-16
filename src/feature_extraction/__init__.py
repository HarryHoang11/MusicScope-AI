"""Independent Librosa audio signal feature extraction and caching modules."""

from src.feature_extraction.extractor import (
    FEATURE_DEFINITIONS,
    FEATURE_NAMES,
    extract_features_from_file,
    extract_features_from_waveform,
    extract_pilot_feature_table,
    get_feature_catalog_df,
    select_deterministic_window,
)
from src.feature_extraction.pipeline import (
    CACHE_SCHEMA_VERSION,
    compute_extractor_fingerprint,
    compute_log_mel_spectrogram,
    compute_tempo_reliability,
    extract_and_cache_dataset_features,
    extract_v2_acoustic_cache,
    get_dataset_cache_dir,
    inspect_feature_cache_status,
)

__all__ = [
    "CACHE_SCHEMA_VERSION",
    "FEATURE_DEFINITIONS",
    "FEATURE_NAMES",
    "compute_extractor_fingerprint",
    "compute_log_mel_spectrogram",
    "compute_tempo_reliability",
    "extract_and_cache_dataset_features",
    "extract_v2_acoustic_cache",
    "extract_features_from_file",
    "extract_features_from_waveform",
    "extract_pilot_feature_table",
    "get_dataset_cache_dir",
    "get_feature_catalog_df",
    "inspect_feature_cache_status",
    "select_deterministic_window",
]
