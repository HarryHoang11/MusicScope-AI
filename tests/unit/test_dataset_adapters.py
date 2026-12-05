"""Unit tests for independent dataset adapters, leakage detection, checksums, and corruption filters."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import soundfile as sf

from src.data.adapters import (
    GTZANAdapter,
    MagnaTagATuneAdapter,
    MTGJamendoAdapter,
    FMAAdapter,
    assign_artist_grouped_splits,
    build_cross_dataset_summary_df,
    get_adapter,
    inspect_all_datasets,
)


def _write_wav(path: Path, freq_hz: float = 440.0, duration_s: float = 1.5, sr: int = 22050) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    t = np.linspace(0, duration_s, int(sr * duration_s), endpoint=False, dtype=np.float32)
    sig = 0.2 * np.sin(2.0 * np.pi * freq_hz * t)
    sf.write(path, sig, sr)


def test_magnatagatune_adapter_prevents_artist_leakage_and_handles_zero_tags(tmp_path: Path) -> None:
    meta_dir = tmp_path / "metadata"
    meta_dir.mkdir(parents=True)

    # 6 artists across 12 clips: verify folder-0..f vs artist-grouped splitting never leaks artists
    rows = []
    clip_rows = []
    artists = ["Artist A", "Artist B", "Artist C", "Artist D", "Artist E", "Artist F"]
    for idx in range(12):
        art = artists[idx % len(artists)]
        folder = "0" if idx < 8 else "d"  # Deliberately place same artist in both train and test folders
        mp3_path = f"{folder}/clip_{idx:02d}.mp3"
        is_untagged = idx == 11
        rows.append(
            {
                "clip_id": 100 + idx,
                "guitar": 0 if is_untagged else (1 if idx % 2 == 0 else 0),
                "classical": 0 if is_untagged else (1 if idx % 2 == 1 else 0),
                "slow": 0 if is_untagged else (1 if idx % 3 == 0 else 0),
                "mp3_path": mp3_path,
            }
        )
        clip_rows.append(
            {
                "clip_id": 100 + idx,
                "track_number": idx + 1,
                "title": f"Track {idx}",
                "artist": art,
                "album": f"Album {idx % 3}",
                "url": "https://example.org",
                "segmentStart": 0,
                "segmentEnd": 29,
                "original_url": "https://example.org/x.mp3",
                "mp3_path": mp3_path,
            }
        )

    pd.DataFrame(rows).to_csv(meta_dir / "annotations_final.csv", sep="\t", index=False)
    pd.DataFrame(clip_rows).to_csv(meta_dir / "clip_info_final.csv", sep="\t", index=False)

    adapter = MagnaTagATuneAdapter(root_dir=tmp_path)
    df_all = adapter.load_metadata(clean_only=False)
    df_clean = adapter.load_metadata(clean_only=True)
    assert len(df_all) == 12
    assert len(df_clean) == 11

    tr_a = set(df_clean.loc[df_clean["split"] == "train", "artist_id"])
    va_a = set(df_clean.loc[df_clean["split"] == "validation", "artist_id"])
    te_a = set(df_clean.loc[df_clean["split"] == "test", "artist_id"])
    assert tr_a and va_a and te_a
    assert len(tr_a & va_a) == 0
    assert len(tr_a & te_a) == 0
    assert len(va_a & te_a) == 0

    manifest = adapter.inspect_status(verify_audio=False)
    assert manifest.overall_status == "METADATA_VERIFIED_AUDIO_MISSING"
    assert manifest.leakage_warnings, "Folder split artist leakage must trigger explicit warning"


def test_gtzan_adapter_filters_corrupt_files_sidecars_and_detects_duplicates(tmp_path: Path) -> None:
    genres_dir = tmp_path / "genres"
    for g_idx, g in enumerate(["blues", "classical", "jazz", "rock"]):
        for n in range(5):
            fname = f"{g}.{n:05d}.wav"
            _write_wav(genres_dir / g / fname, freq_hz=220.0 + g_idx * 100 + n * 7)
        # Write macOS AppleDouble hidden sidecar that MUST be ignored
        (genres_dir / g / f"._{g}.00000.wav").write_bytes(b"AppleDoubleGarbage")

    # Corrupt jazz.00004.wav with invalid bytes
    (genres_dir / "jazz" / "jazz.00004.wav").write_bytes(b"NOT_A_VALID_RIFF_WAV_FILE")
    # Create byte-exact duplicate between rock.00004 and blues.00000
    (genres_dir / "rock" / "rock.00004.wav").write_bytes((genres_dir / "blues" / "blues.00000.wav").read_bytes())

    adapter = GTZANAdapter(root_dir=tmp_path)
    man = adapter.inspect_status(verify_audio=True)
    assert man.overall_status == "VERIFIED_AUDIO_AND_METADATA"
    assert man.audio_files_total == 20
    assert man.audio_files_corrupted == 1
    assert man.audio_files_valid == 19
    assert man.duplicate_files_count == 1
    assert any("jazz.00004.wav" in c["path"] for c in man.corrupted_files)
    assert any("AppleDouble" in note for note in man.notes)

    df_clean = adapter.load_metadata(clean_only=True)
    assert len(df_clean) == 19
    assert "jazz.00004" not in set(df_clean["track_id"])


def test_fma_adapter_parses_multiindex_tracks_csv_and_handles_missing_root(tmp_path: Path) -> None:
    missing_adapter = FMAAdapter(root_dir=tmp_path / "empty_fma")
    assert missing_adapter.inspect_status().overall_status == "NOT_DOWNLOADED"
    assert missing_adapter.load_metadata().empty

    fma_meta = tmp_path / "metadata" / "fma_metadata"
    fma_meta.mkdir(parents=True)
    cols = pd.MultiIndex.from_tuples(
        [
            ("set", "subset"),
            ("set", "split"),
            ("track", "genre_top"),
            ("track", "duration"),
            ("track", "title"),
            ("track", "license"),
            ("artist", "id"),
            ("artist", "name"),
        ]
    )
    data = [
        ["small", "training", "Rock", 30, "Song 1", "CC BY 4.0", 10, "Band A"],
        ["small", "validation", "Electronic", 30, "Song 2", "CC BY 4.0", 20, "DJ B"],
        ["small", "test", "Folk", 30, "Song 3", "CC BY 4.0", 30, "Singer C"],
        ["medium", "training", "Jazz", 30, "Ignored Medium", "CC BY 4.0", 40, "Jazz D"],
    ]
    df_tracks = pd.DataFrame(data, index=[2, 5, 10, 99], columns=cols)
    df_tracks.index.name = "track_id"
    df_tracks.to_csv(fma_meta / "tracks.csv")

    adapter = FMAAdapter(root_dir=tmp_path)
    df_small = adapter.load_metadata()
    assert len(df_small) == 3
    assert set(df_small["split"]) == {"train", "validation", "test"}
    man = adapter.inspect_status()
    assert man.overall_status == "METADATA_VERIFIED_AUDIO_MISSING"
    assert man.track_count_usable == 3


def test_registry_preserves_independent_taxonomies_and_mtg_primary() -> None:
    with pytest.raises(ValueError):
        get_adapter("unknown_dataset_id")
    mtg = get_adapter("mtg_jamendo")
    assert isinstance(mtg, MTGJamendoAdapter)
    df_comp = build_cross_dataset_summary_df(inspect_all_datasets(verify_audio=False))
    assert list(df_comp["dataset_id"]) == ["mtg_jamendo", "magnatagatune", "gtzan", "fma_small"]
    assert not bool(df_comp["cross_taxonomy_comparable"].any())


def test_assign_artist_grouped_splits_validates_ratio_and_handles_empty() -> None:
    with pytest.raises(ValueError):
        assign_artist_grouped_splits(pd.DataFrame({"a": [1]}), train_ratio=0.5, val_ratio=0.1, test_ratio=0.1)
    empty_splits, warns = assign_artist_grouped_splits(pd.DataFrame())
    assert empty_splits.empty and warns
