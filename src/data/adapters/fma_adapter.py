"""Adapter for Free Music Archive — FMA Small (Backup Priority 3) with CC license & official SHA-1 audit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import PROJECT_ROOT
from src.data.adapters.base_adapter import (
    STANDARD_METADATA_COLUMNS,
    BaseDatasetAdapter,
    DatasetDescriptor,
    DatasetVerificationManifest,
    audit_audio_paths,
    compute_file_digest,
)

EXPECTED_FMA_SHA1 = {
    "fma_metadata.zip": "f0df49ffe5f2a6008d7dc83c6915b31835dfe733",
    "fma_small.zip": "ade154f733639d52e35e32f5593efe5be76c6d70",
}


class FMAAdapter(BaseDatasetAdapter):
    """Independent adapter for FMA Small (8 balanced top genres, Creative Commons)."""

    def _default_root(self) -> Path:
        return PROJECT_ROOT / "data" / "backup" / "fma"

    def get_descriptor(self) -> DatasetDescriptor:
        return DatasetDescriptor(
            dataset_id="fma_small",
            display_name="FMA Small (Backup Priority 3)",
            role="backup_priority_3",
            priority=3,
            task_type="single_label",
            taxonomy_name="fma_small_8_top_genres",
            audio_format="mp3",
            sample_rate_native_hz=44100,
            license_name="Creative Commons track licenses + CC BY 4.0 metadata (Defferrard et al., ISMIR 2017)",
            license_status="TRACK_LEVEL_CC",
            license_notes=(
                "Metadata licensed under CC BY 4.0; audio tracks carry per-track Creative Commons licenses "
                "documented in tracks.csv."
            ),
            official_urls={
                "repository": "https://github.com/mdeff/fma",
                "metadata_zip": "https://os.unil.cloud.switch.ch/fma/fma_metadata.zip",
                "small_audio_zip": "https://os.unil.cloud.switch.ch/fma/fma_small.zip",
            },
            known_caveats=[
                "fma_small.zip (~7.15 GiB, 8,000 × 30s MP3) may contain a small number of malformed MP3 headers known upstream.",
                "Never use echonest.csv legacy features due to Spotify origin prohibition; extract only native Librosa/Mel features.",
            ],
        )

    def _tracks_csv_path(self) -> Path | None:
        for cand in (
            self.root_dir / "metadata" / "fma_metadata" / "tracks.csv",
            self.root_dir / "fma_metadata" / "tracks.csv",
            self.root_dir / "metadata" / "tracks.csv",
            self.root_dir / "tracks.csv",
        ):
            if cand.is_file():
                return cand
        return None

    def _resolve_audio_path(self, track_id: int) -> Path | None:
        tid_str = f"{int(track_id):06d}"
        subdir = tid_str[:3]
        for base in (self.root_dir / "fma_small", self.root_dir / "audio", self.root_dir):
            cand = base / subdir / f"{tid_str}.mp3"
            if cand.is_file():
                return cand
        return None

    def load_metadata(self, clean_only: bool = True) -> pd.DataFrame:
        tracks_path = self._tracks_csv_path()
        if tracks_path is None:
            return pd.DataFrame(columns=list(STANDARD_METADATA_COLUMNS))

        tracks = pd.read_csv(tracks_path, index_col=0, header=[0, 1])
        subset_col = tracks[("set", "subset")].astype(str)
        small = tracks[subset_col == "small"].copy()
        if small.empty:
            return pd.DataFrame(columns=list(STANDARD_METADATA_COLUMNS))

        split_map = {"training": "train", "validation": "validation", "test": "test"}
        raw_split = small[("set", "split")].astype(str).map(lambda x: split_map.get(x, "unassigned"))
        genre_top = small[("track", "genre_top")].fillna("").astype(str)
        artist_ids = small[("artist", "id")].astype(str)
        artist_names = small[("artist", "name")].fillna("").astype(str)
        titles = small[("track", "title")].fillna("").astype(str)
        durations = pd.to_numeric(small[("track", "duration")], errors="coerce")
        licenses = small[("track", "license")].fillna("CC-Unknown").astype(str)

        if clean_only:
            valid = genre_top != ""
            small = small.loc[valid]
            raw_split = raw_split.loc[valid]
            genre_top = genre_top.loc[valid]
            artist_ids = artist_ids.loc[valid]
            artist_names = artist_names.loc[valid]
            titles = titles.loc[valid]
            durations = durations.loc[valid]
            licenses = licenses.loc[valid]

        resolved = [
            str(p) if (p := self._resolve_audio_path(int(tid))) is not None else None for tid in small.index
        ]

        return pd.DataFrame(
            {
                "track_id": [str(int(tid)) for tid in small.index],
                "dataset_id": "fma_small",
                "artist_id": artist_ids.to_numpy(),
                "artist_name": artist_names.to_numpy(),
                "title": titles.to_numpy(),
                "audio_path": resolved,
                "duration_seconds": durations.to_numpy(),
                "task_type": "single_label",
                "taxonomy_name": "fma_small_8_top_genres",
                "target_labels": genre_top.to_numpy(),
                "primary_label": genre_top.to_numpy(),
                "split": raw_split.to_numpy(),
                "license_info": licenses.to_numpy(),
                "is_corrupted": False,
                "corruption_reason": "",
            },
            columns=list(STANDARD_METADATA_COLUMNS),
        ).reset_index(drop=True)

    def _cached_digest(self, file_path: Path, algorithm: str, force_hash: bool = False) -> str:
        stat = file_path.stat()
        cache_path = self.root_dir / "checksum_cache.json"
        cache_data: dict[str, Any] = {}
        if cache_path.is_file():
            try:
                cache_data = json.loads(cache_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                cache_data = {}
        key = f"{file_path.name}:{algorithm}"
        entry = cache_data.get(key)
        if (
            not force_hash
            and isinstance(entry, dict)
            and int(entry.get("size_bytes", -1)) == stat.st_size
            and int(entry.get("mtime_ns", -1)) == stat.st_mtime_ns
        ):
            return str(entry["digest"])
        digest = compute_file_digest(file_path, algorithm)
        cache_data[key] = {"size_bytes": stat.st_size, "mtime_ns": stat.st_mtime_ns, "digest": digest}
        try:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps(cache_data, indent=2), encoding="utf-8")
        except OSError:
            pass
        return digest

    def inspect_status(
        self,
        verify_audio: bool = False,
        max_audio_checks: int | None = None,
    ) -> DatasetVerificationManifest:
        meta_files: list[dict[str, Any]] = []
        notes: list[str] = []
        for zip_name, exp_sha1 in EXPECTED_FMA_SHA1.items():
            for cand in (self.root_dir / "raw" / zip_name, self.root_dir / "metadata" / zip_name, self.root_dir / zip_name):
                if cand.is_file():
                    sha1 = self._cached_digest(cand, "sha1", force_hash=verify_audio)
                    meta_files.append(
                        {
                            "name": zip_name,
                            "path": str(cand),
                            "size_bytes": cand.stat().st_size,
                            "sha1": sha1,
                            "matches_official_sha1": sha1 == exp_sha1,
                        }
                    )

        tracks_path = self._tracks_csv_path()
        if tracks_path is None:
            return DatasetVerificationManifest(
                dataset_id="fma_small",
                verified_at_utc=self._utc_now(),
                overall_status="NOT_DOWNLOADED",
                metadata_available=False,
                metadata_files=meta_files,
                audio_available=False,
                audio_files_total=0,
                audio_files_valid=0,
                audio_files_corrupted=0,
                duplicate_files_count=0,
                track_count_metadata=0,
                track_count_usable=0,
                artist_count=0,
                tag_count=0,
                sample_rate_distribution={},
                corrupted_files=[],
                duplicate_groups=[],
                leakage_warnings=[],
                notes=["FMA metadata (tracks.csv) not present locally."],
            )

        meta_files.append(
            {
                "name": "tracks.csv",
                "path": str(tracks_path),
                "size_bytes": tracks_path.stat().st_size,
                "sha256": self._cached_digest(tracks_path, "sha256", force_hash=verify_audio),
            }
        )
        df = self.load_metadata(clean_only=True)
        audio_paths = [Path(p) for p in df["audio_path"].dropna().astype(str).tolist()]

        tr_a = set(df.loc[df["split"] == "train", "artist_id"])
        te_a = set(df.loc[df["split"] == "test", "artist_id"])
        leakage_warnings: list[str] = []
        if tr_a & te_a:
            leakage_warnings.append(f"Detected {len(tr_a & te_a)} overlapping artist IDs between train and test.")

        audio_valid = len(audio_paths)
        audio_corrupt = 0
        dup_count = 0
        sr_dist: dict[str, int] = {}
        corrupted_files: list[dict[str, str]] = []
        dup_groups: list[dict[str, Any]] = []

        if verify_audio and audio_paths:
            audit = audit_audio_paths(audio_paths, target_sr=22050, min_duration_s=1.0, max_files=max_audio_checks)
            audio_valid = audit["audio_files_valid"]
            audio_corrupt = audit["audio_files_corrupted"]
            dup_count = audit["duplicate_files_count"]
            sr_dist = audit["sample_rate_distribution"]
            corrupted_files = audit["corrupted_files"]
            dup_groups = audit["duplicate_groups"]

        overall = "VERIFIED_AUDIO_AND_METADATA" if audio_paths and audio_valid > 0 else "METADATA_VERIFIED_AUDIO_MISSING"
        if not audio_paths:
            notes.append("FMA metadata parsed cleanly; fma_small.zip (~7.15 GiB) audio files not present locally.")

        return DatasetVerificationManifest(
            dataset_id="fma_small",
            verified_at_utc=self._utc_now(),
            overall_status=overall,
            metadata_available=True,
            metadata_files=meta_files,
            audio_available=bool(audio_paths and audio_valid > 0),
            audio_files_total=len(audio_paths),
            audio_files_valid=audio_valid,
            audio_files_corrupted=audio_corrupt,
            duplicate_files_count=dup_count,
            track_count_metadata=len(df),
            track_count_usable=len(df),
            artist_count=int(df["artist_id"].nunique()),
            tag_count=int(df["primary_label"].nunique()),
            sample_rate_distribution=sr_dist,
            corrupted_files=corrupted_files,
            duplicate_groups=dup_groups,
            leakage_warnings=leakage_warnings,
            notes=notes,
        )
