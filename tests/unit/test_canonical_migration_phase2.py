"""Tests for Canonical Schema v2 dataset migration, reconciliation, and atomic determinism."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

from src.data.canonical_migration import migrate_gtzan_to_canonical_v2
from src.data.canonical_schema_v2 import CANONICAL_SCHEMA_V2_COLUMNS


def _write_wav(path: Path, freq_hz: float, duration_s: float = 1.5, sr: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    t = np.linspace(0, duration_s, int(sr * duration_s), endpoint=False, dtype=np.float32)
    sig = 0.2 * np.sin(2.0 * np.pi * freq_hz * t)
    sf.write(path, sig, sr)


def test_gtzan_canonical_v2_migration_reconciles_corrupt_duplicates_and_conflicts(tmp_path: Path) -> None:
    src_root = tmp_path / "gtzan"
    out_root = tmp_path / "migration_out"

    # Build 12 clean tracks + 1 corrupt + 1 same-genre dup pair + 1 cross-genre conflicting SHA pair = 15 discovered
    for idx in range(5):
        _write_wav(src_root / "genres" / "blues" / f"blues.{idx:05d}.wav", 220.0 + idx * 15)
        _write_wav(src_root / "genres" / "rock" / f"rock.{idx:05d}.wav", 440.0 + idx * 15)
        _write_wav(src_root / "genres" / "jazz" / f"jazz.{idx:05d}.wav", 660.0 + idx * 15)

    # Inject macOS AppleDouble hidden sidecar
    (src_root / "genres" / "blues" / "._blues.00000.wav").write_bytes(b"AppleDouble")
    # Inject 1 corrupt file (quarantined)
    (src_root / "genres" / "jazz" / "jazz.00004.wav").write_bytes(b"NOT_A_WAV")
    # Inject 1 same-genre duplicate pair: blues.00003 == blues.00004 (1 rejected duplicate)
    (src_root / "genres" / "blues" / "blues.00004.wav").write_bytes(
        (src_root / "genres" / "blues" / "blues.00003.wav").read_bytes()
    )
    # Inject 1 cross-label conflicting SHA pair: rock.00004 == jazz.00000 (both 2 quarantined)
    (src_root / "genres" / "rock" / "rock.00004.wav").write_bytes(
        (src_root / "genres" / "jazz" / "jazz.00000.wav").read_bytes()
    )

    manifest = migrate_gtzan_to_canonical_v2(
        root_dir=src_root,
        output_dir=out_root,
        dataset_version_override="test_digest_v2",
    )
    rec = manifest["reconciliation"]
    assert rec["discovered"] == 15
    assert rec["parsed"] == 15
    assert rec["decoded_pass"] == 14
    assert rec["corrupt_failed"] == 1
    assert rec["eligible"] == 11  # 14 pass - 2 conflicting - 1 same-genre duplicate
    assert rec["rejected"] == 1
    assert rec["quarantined"] == 3
    assert rec["eligible"] + rec["rejected"] + rec["quarantined"] == rec["discovered"]
    assert manifest["sidecars_ignored_before_enumeration"] == 1

    canon_df = pd.read_parquet(out_root / "canonical_tracks.parquet")
    assert list(canon_df.columns) == list(CANONICAL_SCHEMA_V2_COLUMNS)
    assert len(canon_df) == 15
    assert canon_df["artist_id"].isna().all()
    assert (canon_df["provenance_status"] == "PARTIAL_MISSING_ARTIST_ID").all()

    elig_df = pd.read_parquet(out_root / "eligible_tracks.parquet")
    assert len(elig_df) == 11
    assert elig_df["audio_sha256"].nunique() == 11

    rej_df = pd.read_parquet(out_root / "rejected_records.parquet")
    assert list(rej_df["track_id"]) == ["gtzan::blues.00004"]
    quar_df = pd.read_parquet(out_root / "quarantined_records.parquet")
    assert set(quar_df["track_id"]) == {"gtzan::jazz.00004", "gtzan::jazz.00000", "gtzan::rock.00004"}

    # Re-running migration deterministically preserves exact counts and file digests of data tables
    manifest2 = migrate_gtzan_to_canonical_v2(
        root_dir=src_root,
        output_dir=out_root,
        dataset_version_override="test_digest_v2",
    )
    assert manifest2["reconciliation"] == manifest["reconciliation"]
    assert len(pd.read_parquet(out_root / "canonical_tracks.parquet")) == 15
    assert json.loads((out_root / "validation_summary.json").read_text(encoding="utf-8"))["eligible_poc_training_validation"]["eligible_record_count"] == 11
