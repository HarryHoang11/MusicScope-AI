"""Unit tests for batch audio feature extraction, Mel-spectrogram caching, and error logs."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

from src.data.adapters import GTZANAdapter
from src.feature_extraction import (
    FEATURE_NAMES,
    extract_and_cache_dataset_features,
    inspect_feature_cache_status,
)


def _write_synth_wav(path: Path, freq_hz: float, duration_s: float = 2.0, sr: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    t = np.linspace(0, duration_s, int(sr * duration_s), endpoint=False, dtype=np.float32)
    envelope = 0.5 + 0.5 * np.sin(2.0 * np.pi * 2.0 * t)
    wav = (0.3 * envelope * np.sin(2.0 * np.pi * freq_hz * t)).astype(np.float32)
    sf.write(path, wav, sr)


def test_batch_feature_extraction_caches_features_mel_and_logs_corrupted(tmp_path: Path) -> None:
    data_root = tmp_path / "gtzan_data"
    cache_root = tmp_path / "cache"
    for g_idx, g in enumerate(["blues", "jazz", "rock"]):
        for i in range(4):
            _write_synth_wav(data_root / "genres" / g / f"{g}.{i:05d}.wav", freq_hz=200.0 + 150.0 * g_idx + 11.0 * i)

    # Inject one corrupt audio file that must NOT crash batch extraction
    (data_root / "genres" / "jazz" / "jazz.00003.wav").write_bytes(b"corrupted_audio_header")

    adapter = GTZANAdapter(root_dir=data_root)
    df_cat = adapter.load_metadata(clean_only=False)
    status1 = extract_and_cache_dataset_features(
        dataset_id="gtzan",
        catalog_df=df_cat,
        cache_root=cache_root,
        target_sr=22050,
        min_duration_s=1.0,
        extract_mel=True,
        n_mels=64,
        target_mel_frames=64,
    )
    assert status1["status"] == "VERIFIED"
    assert status1["extracted_count"] == 11
    assert status1["failed_count"] == 1
    assert status1["cache_hits"] == 0
    assert status1["mel_cached"] is True
    assert status1["feature_count"] == len(FEATURE_NAMES) == 65

    df_feat = pd.read_parquet(status1["features_parquet"])
    assert len(df_feat) == 11
    assert all(col in df_feat.columns for col in FEATURE_NAMES)
    assert "tempo_reliable" in df_feat.columns
    assert "audio_sha256" in df_feat.columns

    df_failed = pd.read_csv(status1["failed_tracks_csv"])
    assert len(df_failed) == 1
    assert "jazz.00003" in str(df_failed.iloc[0]["track_id"])

    with np.load(status1["mel_npz"]) as npz:
        assert len(npz.files) == 11
        sample_arr = npz[npz.files[0]]
        assert sample_arr.shape == (64, 64)
        assert sample_arr.dtype == np.float16

    # Second run without force_recompute hits cache for all 11 valid tracks (also test multi-worker execution path cleanly)
    status2 = extract_and_cache_dataset_features(
        dataset_id="gtzan",
        catalog_df=df_cat,
        cache_root=cache_root,
        target_sr=22050,
        min_duration_s=1.0,
        extract_mel=True,
        n_mels=64,
        target_mel_frames=64,
        force_recompute=False,
        n_workers=2,
    )
    assert status2["cache_hits"] == 11
    assert inspect_feature_cache_status("gtzan", cache_root=cache_root)["cache_available"] is True

    # Parallel recompute with n_workers=2 matches single-worker output count & error log
    status3 = extract_and_cache_dataset_features(
        dataset_id="gtzan",
        catalog_df=df_cat,
        cache_root=cache_root,
        target_sr=22050,
        min_duration_s=1.0,
        extract_mel=True,
        n_mels=64,
        target_mel_frames=64,
        force_recompute=True,
        n_workers=2,
    )
    assert status3["extracted_count"] == 11
    assert status3["failed_count"] == 1
