"""Metadata catalog builder, leakage firewall, and clearly-labeled synthetic fixtures."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.config import (
    MANIFESTS_DIR,
    METADATA_CACHE_DIR,
    RAW_METADATA_DIR,
    SYNTHETIC_DIR,
)
from src.feature_extraction.extractor import FEATURE_NAMES
from src.ingestion.metadata import parse_autotagging_tsv

FORBIDDEN_MODEL_COLUMNS = frozenset(
    {
        "track_id",
        "artist_id",
        "album_id",
        "audio_relative_path",
        "source_url",
        "jamendo_track_url",
        "audio_checksum_sha256",
        "official_split_id",
        "split_name",
        "split",
        "audio_license_id",
        "license_category",
        "license_status",
        "eligibility_decision",
        "genre_tags",
        "instrument_tags",
        "mood_theme_tags",
        "tags",
        "duration_seconds",
        "track_title",
        "artist_name",
        "album_name",
        "release_date",
        "is_synthetic",
        "data_origin",
    }
)


def assert_no_leakage_columns(feature_df: pd.DataFrame) -> None:
    """Raise ValueError if any forbidden identifier, metadata, split, or target column is in X."""
    leaked = sorted(col for col in feature_df.columns if col.lower() in FORBIDDEN_MODEL_COLUMNS)
    if leaked:
        raise ValueError(f"Leakage guard triggered: forbidden columns in X matrix: {leaked}")


def _load_raw_meta_lookup(raw_meta_tsv: Path) -> dict[str, dict[str, str]]:
    lookup: dict[str, dict[str, str]] = {}
    if not raw_meta_tsv.is_file():
        return lookup
    with raw_meta_tsv.open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        for row in reader:
            lookup[row["TRACK_ID"]] = {
                "track_title": row.get("TRACK_NAME", ""),
                "artist_name": row.get("ARTIST_NAME", ""),
                "album_name": row.get("ALBUM_NAME", ""),
                "release_date": row.get("RELEASEDATE", ""),
                "jamendo_url": row.get("URL", ""),
            }
    return lookup


def _load_split_map(splits_dir: Path) -> dict[str, str]:
    split_map: dict[str, str] = {}
    for split_name in ("train", "validation", "test"):
        tsv = splits_dir / f"autotagging-{split_name}.tsv"
        if not tsv.is_file():
            continue
        recs, _ = parse_autotagging_tsv(tsv)
        for rec in recs:
            split_map[rec.track_id] = split_name
    return split_map


def _load_license_lookup(licenses_csv: Path) -> dict[str, dict[str, str]]:
    lookup: dict[str, dict[str, str]] = {}
    if not licenses_csv.is_file():
        return lookup
    with licenses_csv.open("r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            lookup[row["track_id"]] = {
                "license_category": row["license_category"],
                "license_status": row["license_status"],
                "eligibility_decision": row["eligibility_decision"],
                "license_url": row["license_url"],
            }
    return lookup


def _load_pilot_candidate_ids(candidates_csv: Path) -> set[str]:
    if not candidates_csv.is_file():
        return set()
    with candidates_csv.open("r", encoding="utf-8") as handle:
        return {row["track_id"] for row in csv.DictReader(handle)}


def build_verified_metadata_catalog(
    metadata_root: Path = RAW_METADATA_DIR,
    manifests_dir: Path = MANIFESTS_DIR,
    output_parquet: Path | None = None,
) -> pd.DataFrame:
    """Build clean unified metadata DataFrame from real MTG-Jamendo TSVs & license manifest."""
    base_tsv = metadata_root / "data" / "raw_30s_cleantags_50artists.tsv"
    if not base_tsv.is_file():
        raise FileNotFoundError(f"Official metadata TSV not found: {base_tsv}")

    records, _ = parse_autotagging_tsv(base_tsv)
    raw_meta = _load_raw_meta_lookup(metadata_root / "data" / "raw.meta.tsv")
    split_map = _load_split_map(metadata_root / "data" / "splits" / "split-0")
    license_map = _load_license_lookup(manifests_dir / "audio_licenses.csv")
    pilot_ids = _load_pilot_candidate_ids(manifests_dir / "pilot_candidates_proposed.csv")

    rows: list[dict[str, Any]] = []
    for rec in records:
        rm = raw_meta.get(rec.track_id, {})
        lic = license_map.get(rec.track_id, {})
        rows.append(
            {
                "track_id": rec.track_id,
                "artist_id": rec.artist_id,
                "album_id": rec.album_id,
                "audio_relative_path": rec.path,
                "duration_seconds": rec.duration,
                "track_title": rm.get("track_title", ""),
                "artist_name": rm.get("artist_name", ""),
                "album_name": rm.get("album_name", ""),
                "release_date": rm.get("release_date", ""),
                "genre_tags": "|".join(rec.genre_tags),
                "instrument_tags": "|".join(rec.instrument_tags),
                "mood_theme_tags": "|".join(rec.mood_theme_tags),
                "n_genre_tags": len(rec.genre_tags),
                "n_instrument_tags": len(rec.instrument_tags),
                "n_mood_theme_tags": len(rec.mood_theme_tags),
                "n_total_tags": len(rec.tags),
                "split": split_map.get(rec.track_id, "unassigned"),
                "license_category": lic.get("license_category", "Missing"),
                "license_status": lic.get("license_status", "MISSING_INVALID"),
                "eligibility_decision": lic.get("eligibility_decision", "EXCLUDED"),
                "license_url": lic.get("license_url", ""),
                "is_pilot_candidate": rec.track_id in pilot_ids,
                "audio_available_locally": False,
                "data_origin": "MTG_JAMENDO_OFFICIAL_METADATA",
            }
        )

    df = pd.DataFrame(rows)
    if output_parquet is not None:
        output_parquet.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(output_parquet, index=False)
    return df


def load_metadata_catalog(force_rebuild: bool = False) -> pd.DataFrame:
    """Load cached real metadata catalog or build it from official TSVs/manifests."""
    cache_path = METADATA_CACHE_DIR / "metadata_catalog.parquet"
    if cache_path.is_file() and not force_rebuild:
        return pd.read_parquet(cache_path)
    return build_verified_metadata_catalog(output_parquet=cache_path)


def generate_synthetic_feature_dataset(
    n_tracks: int = 240,
    seed: int = 42,
    output_parquet: Path | None = None,
) -> pd.DataFrame:
    """Create clearly-labeled synthetic audio feature dataset STRICTLY for UI/testing demos.

    This dataset does NOT come from MTG-Jamendo audio and MUST NEVER be mixed with real research.
    """
    rng = np.random.default_rng(seed)
    n_train = int(0.6 * n_tracks)
    n_val = int(0.2 * n_tracks)
    n_test = n_tracks - n_train - n_val
    split_list = ["train"] * n_train + ["validation"] * n_val + ["test"] * n_test
    split_counters = {"train": 0, "validation": 0, "test": 0}

    # Create 4 latent acoustic regimes so synthetic clustering/PCA tests have clear non-degenerate structure
    regimes = rng.integers(0, 4, size=n_tracks)
    regime_genres = {
        0: ["electronic", "pop"],
        1: ["rock", "pop"],
        2: ["ambient", "classical"],
        3: ["jazz", "classical"],
    }

    records: list[dict[str, Any]] = []
    for idx in range(n_tracks):
        reg = int(regimes[idx])
        sp = split_list[idx]
        split_counters[sp] += 1
        artist_num = ((split_counters[sp] - 1) // 3) + 1
        row: dict[str, Any] = {
            "track_id": f"synth_track_{idx:05d}",
            "artist_id": f"synth_{sp}_artist_{artist_num:04d}",
            "split": sp,
            "genre_tags": "|".join(
                sorted({regime_genres[reg][0], regime_genres[reg][1]} if rng.random() < 0.45 else {regime_genres[reg][0]})
            ),
            "is_synthetic": True,
            "data_origin": "SYNTHETIC DATA — FOR UI/TESTING ONLY",
        }
        # Populate the exact schema columns from FEATURE_NAMES
        row["tempo_bpm"] = float(np.clip(80 + reg * 18 + rng.normal(0, 8), 55, 185))
        row["onset_strength_mean"] = float(np.clip(0.8 + reg * 0.45 + rng.normal(0, 0.2), 0.1, 4.0))
        row["onset_strength_std"] = float(np.clip(0.4 + reg * 0.25 + rng.normal(0, 0.1), 0.05, 2.5))
        row["rms_mean"] = float(np.clip(0.04 + (reg % 2) * 0.08 + rng.normal(0, 0.015), 0.005, 0.35))
        row["rms_std"] = float(np.clip(0.02 + (reg % 2) * 0.03 + rng.normal(0, 0.008), 0.001, 0.2))
        row["zcr_mean"] = float(np.clip(0.04 + reg * 0.025 + rng.normal(0, 0.01), 0.005, 0.25))
        row["zcr_std"] = float(np.clip(0.02 + reg * 0.01 + rng.normal(0, 0.005), 0.001, 0.12))
        row["spectral_centroid_mean"] = float(np.clip(1100 + reg * 600 + rng.normal(0, 200), 300, 6000))
        row["spectral_centroid_std"] = float(np.clip(350 + reg * 140 + rng.normal(0, 60), 50, 2000))
        row["spectral_bandwidth_mean"] = float(np.clip(1300 + reg * 350 + rng.normal(0, 150), 400, 4500))
        row["spectral_bandwidth_std"] = float(np.clip(280 + reg * 80 + rng.normal(0, 45), 40, 1500))
        row["spectral_rolloff_mean"] = float(np.clip(2200 + reg * 900 + rng.normal(0, 300), 600, 9500))
        row["spectral_rolloff_std"] = float(np.clip(600 + reg * 200 + rng.normal(0, 100), 100, 3500))
        row["spectral_contrast_mean"] = float(np.clip(18.0 + (3 - reg) * 2.5 + rng.normal(0, 1.5), 8.0, 40.0))
        row["spectral_contrast_std"] = float(np.clip(4.0 + reg * 0.6 + rng.normal(0, 0.8), 1.0, 15.0))
        for m in range(1, 14):
            row[f"mfcc_{m:02d}_mean"] = float((-120.0 + reg * 22.0) if m == 1 else rng.normal((reg - 1.5) * (3.5 / m), 4.0))
            row[f"mfcc_{m:02d}_std"] = float(np.clip(12.0 + reg * 2.0 + rng.normal(0, 2.5), 1.0, 45.0))
        for c in range(1, 13):
            row[f"chroma_{c:02d}_mean"] = float(np.clip(0.28 + (0.12 if (c % 4) == reg else 0.0) + rng.normal(0, 0.05), 0.01, 1.0))
            row[f"chroma_{c:02d}_std"] = float(np.clip(0.18 + rng.normal(0, 0.03), 0.01, 0.6))
        records.append(row)

    df = pd.DataFrame(records)
    # Enforce exact column ordering
    ordered_cols = ["track_id", "artist_id", "split", "genre_tags", "is_synthetic", "data_origin", *FEATURE_NAMES]
    df = df[ordered_cols]
    if output_parquet is not None:
        output_parquet.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(output_parquet, index=False)
    return df


def load_or_create_synthetic_demo() -> pd.DataFrame:
    """Load or generate clearly-labeled synthetic feature fixture in data/synthetic/."""
    path = SYNTHETIC_DIR / "synthetic_audio_features.parquet"
    if path.is_file():
        return pd.read_parquet(path)
    return generate_synthetic_feature_dataset(output_parquet=path)
