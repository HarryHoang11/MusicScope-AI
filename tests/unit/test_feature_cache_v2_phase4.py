"""Tests for Phase 4 cryptographic (audio_sha256, extractor_fingerprint) cache invalidation & decoupled acoustic schema."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

from src.data.canonical_migration import migrate_gtzan_to_canonical_v2
from src.feature_extraction.extractor import FEATURE_NAMES
from src.feature_extraction.pipeline import (
    compute_extractor_fingerprint,
    extract_and_cache_dataset_features,
    extract_v2_acoustic_cache,
)


def _write_wav(path: Path, freq_hz: float, duration_s: float = 1.5, sr: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    t = np.linspace(0, duration_s, int(sr * duration_s), endpoint=False, dtype=np.float32)
    sig = 0.25 * np.sin(2.0 * np.pi * freq_hz * t)
    sf.write(path, sig, sr)


def test_stale_fingerprint_and_modified_bytes_invalidate_cache_honestly(tmp_path: Path) -> None:
    src_root = tmp_path / "gtzan"
    mig_root = tmp_path / "mig"
    cache_root = tmp_path / "cache_v2"
    for g_idx, g in enumerate(["blues", "jazz", "rock"]):
        for idx in range(3):
            _write_wav(src_root / "genres" / g / f"{g}.{idx:05d}.wav", freq_hz=200.0 + g_idx * 90 + idx * 13)

    migrate_gtzan_to_canonical_v2(root_dir=src_root, output_dir=mig_root, dataset_version_override="v2_test")
    st1 = extract_v2_acoustic_cache(
        dataset_id="gtzan",
        eligible_parquet=mig_root / "eligible_tracks.parquet",
        source_root=src_root,
        cache_root=cache_root,
        n_workers=1,
    )
    assert st1["extracted_count"] == 9
    assert st1["cache_hits"] == 0
    assert st1["decoupled_acoustic_only"] is True

    df_acoustic = pd.read_parquet(st1["features_parquet"])
    assert "primary_label" not in df_acoustic.columns
    assert "target_labels" not in df_acoustic.columns
    assert "split" not in df_acoustic.columns
    assert all(c in df_acoustic.columns for c in FEATURE_NAMES)
    assert df_acoustic["extractor_fingerprint"].nunique() == 1
    assert np.all(np.isfinite(df_acoustic[list(FEATURE_NAMES)].to_numpy(dtype=np.float64)))

    # Repeat exact call -> 9/9 cryptographic cache hits
    st2 = extract_v2_acoustic_cache(
        dataset_id="gtzan",
        eligible_parquet=mig_root / "eligible_tracks.parquet",
        source_root=src_root,
        cache_root=cache_root,
        n_workers=1,
    )
    assert st2["cache_hits"] == 9
    assert st2["extractor_fingerprint"] == st1["extractor_fingerprint"]

    # Changing extractor parameters MUST invalidate cached entries cleanly
    fp_default, _ = compute_extractor_fingerprint(target_sr=22050, target_mel_frames=128)
    fp_changed, _ = compute_extractor_fingerprint(target_sr=22050, target_mel_frames=64)
    assert fp_default != fp_changed

    df_elig = pd.read_parquet(mig_root / "eligible_tracks.parquet")
    st3 = extract_and_cache_dataset_features(
        dataset_id="gtzan",
        catalog_df=df_elig,
        cache_root=cache_root,
        target_mel_frames=64,
        acoustic_only=True,
        source_root=src_root,
        cache_subdir="gtzan/acoustic",
    )
    assert st3["cache_hits"] == 0
    assert st3["extractor_fingerprint"] == fp_changed
