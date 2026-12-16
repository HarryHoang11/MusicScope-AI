"""Tests for Phase 5 GTZAN Schema v2 trainer: alignment, decoupling, baseline comparison, and provenance."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import soundfile as sf

from src.classification.gtzan_v2_trainer import train_and_evaluate_gtzan_v2
from src.data.canonical_migration import migrate_gtzan_to_canonical_v2
from src.feature_extraction.pipeline import extract_v2_acoustic_cache
from src.validation.multisource_splits import build_gtzan_splits_and_dedup_v2


def _write_tone_wav(path: Path, freq_hz: float, duration_s: float = 1.5, sr: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    t = np.linspace(0, duration_s, int(sr * duration_s), endpoint=False, dtype=np.float32)
    env = 0.6 + 0.4 * np.sin(2.0 * np.pi * 3.0 * t)
    wav = (0.3 * env * np.sin(2.0 * np.pi * freq_hz * t)).astype(np.float32)
    sf.write(path, wav, sr)


def test_gtzan_v2_end_to_end_pipeline_and_provenance(tmp_path: Path) -> None:
    src = tmp_path / "gtzan"
    mig = tmp_path / "mig"
    spl = tmp_path / "spl"
    cac = tmp_path / "cache_v2"
    exp = tmp_path / "exp" / "gtzan_v2"

    # Build separable 3-genre WAV fixture (12 tracks per genre = 36 total)
    for g_idx, genre in enumerate(("blues", "classical", "jazz")):
        for idx in range(12):
            _write_tone_wav(src / "genres" / genre / f"{genre}.{idx:05d}.wav", freq_hz=220.0 + g_idx * 320.0 + idx * 5.0)

    migrate_gtzan_to_canonical_v2(root_dir=src, output_dir=mig, dataset_version_override="fixture_v2")
    build_gtzan_splits_and_dedup_v2(migration_dir=mig, source_root=src, output_dir=spl, scan_near_duplicates=False)
    extract_v2_acoustic_cache(
        dataset_id="gtzan",
        eligible_parquet=mig / "eligible_tracks.parquet",
        source_root=src,
        cache_root=cac,
        n_workers=1,
    )

    rep = train_and_evaluate_gtzan_v2(
        migration_dir=mig,
        split_dir=spl,
        cache_dir=cac / "gtzan" / "acoustic",
        output_dir=exp,
        seed=42,
        save_artifacts=True,
    )
    assert rep["verified_real_data"] is True
    assert rep["promoted_to_production"] is False
    assert rep["baseline_comparison"]["beats_dummy_baseline"] is True
    assert rep["test_bootstrap_95ci"]["accuracy"]["n_bootstrap"] == 1000
    assert (exp / "model_bundle.joblib").is_file()
    prov = json.loads((exp / "model_provenance.json").read_text(encoding="utf-8"))
    assert prov["synthetic_data_used"] is False
    assert prov["spotify_data_used"] is False
    assert len(prov["model_sha256"]) == 64

    bundle = joblib.load(exp / "model_bundle.joblib")
    assert bundle["best_model"] == rep["best_model"]
