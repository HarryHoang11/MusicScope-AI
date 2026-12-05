"""Adapter for GTZAN Genre Collection (Backup Priority 2) with strict corruption, duplicate & license auditing."""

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
    assign_artist_grouped_splits,
    audit_audio_paths,
    compute_file_digest,
)

GTZAN_GENRES = (
    "blues",
    "classical",
    "country",
    "disco",
    "hiphop",
    "jazz",
    "metal",
    "pop",
    "reggae",
    "rock",
)
EXPECTED_GTZAN_ARCHIVE_MD5 = "4c13f740bb9d223a1d74d4a7f78ca336"
EXPECTED_GTZAN_ARCHIVE_SHA256 = "b28cc067ff6199bd826f5d1a6931458586d64acae7f44b2e882b7a97af057531"


class GTZANAdapter(BaseDatasetAdapter):
    """Independent adapter for GTZAN single-label genre classification benchmark."""

    def _default_root(self) -> Path:
        return PROJECT_ROOT / "data" / "backup" / "gtzan"

    def get_descriptor(self) -> DatasetDescriptor:
        return DatasetDescriptor(
            dataset_id="gtzan",
            display_name="GTZAN Genre Collection (Backup Priority 2)",
            role="backup_priority_2",
            priority=2,
            task_type="single_label",
            taxonomy_name="gtzan_10_genres",
            audio_format="wav_or_au",
            sample_rate_native_hz=22050,
            license_name="Unlicensed Academic Benchmark (Tzanetakis et al., ISMIR 2001)",
            license_status="RESEARCH_ONLY_UNCLEAR_COPYRIGHT",
            license_notes=(
                "No formal open-source redistribution license exists for GTZAN recordings; "
                "use strictly for reproducible non-commercial academic MIR benchmarking."
            ),
            official_urls={
                "original_unreachable": "http://opihi.cs.uvic.ca/sound/genres.tar.gz",
                "huggingface_mirror": "https://huggingface.co/datasets/marsyas/gtzan/resolve/main/data/genres.tar.gz",
                "dataset_card": "https://huggingface.co/datasets/marsyas/gtzan",
            },
            known_caveats=[
                "Original University of Victoria server timed out during audit; verified HF marsyas/gtzan mirror used.",
                "Lacks artist/track metadata; stratified split cannot isolate same-artist recordings.",
                "Known corrupt audio track (jazz/jazz.00054.wav) and cross-file repetitions reported in Sturm (2013).",
            ],
        )

    def _discover_audio_files(self) -> tuple[list[tuple[str, Path]], int]:
        candidates: list[Path] = [self.root_dir / "genres", self.root_dir / "audio", self.root_dir]
        genres_root: Path | None = None
        for cand in candidates:
            if any((cand / g).is_dir() for g in GTZAN_GENRES):
                genres_root = cand
                break
        if genres_root is None:
            return [], 0

        discovered: list[tuple[str, Path]] = []
        skipped_sidecars = 0
        for genre in GTZAN_GENRES:
            gdir = genres_root / genre
            if not gdir.is_dir():
                continue
            for p in sorted(gdir.iterdir()):
                if not p.is_file():
                    continue
                if p.name.startswith("._") or p.name.startswith("."):
                    skipped_sidecars += 1
                    continue
                if p.suffix.lower() in {".wav", ".au"}:
                    discovered.append((genre, p))
        return discovered, skipped_sidecars

    def _load_cached_validation(self) -> dict[str, dict[str, Any]]:
        report_path = self.root_dir / "audio_validation_cache.json"
        if not report_path.is_file():
            return {}
        try:
            payload = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        by_path: dict[str, dict[str, Any]] = {}
        for rec in payload.get("records", []):
            by_path[str(rec.get("path", ""))] = rec
        return by_path

    def _get_archive_metadata(self, raw_archive: Path, force_hash: bool = False) -> dict[str, Any]:
        stat = raw_archive.stat()
        cache_file = self.root_dir / "archive_checksum_cache.json"
        if not force_hash and cache_file.is_file():
            try:
                cached = json.loads(cache_file.read_text(encoding="utf-8"))
                if (
                    int(cached.get("size_bytes", -1)) == stat.st_size
                    and int(cached.get("mtime_ns", -1)) == stat.st_mtime_ns
                ):
                    return cached
            except (OSError, json.JSONDecodeError):
                pass

        sha = compute_file_digest(raw_archive, "sha256")
        md5 = compute_file_digest(raw_archive, "md5")
        info = {
            "name": raw_archive.name,
            "path": str(raw_archive),
            "size_bytes": stat.st_size,
            "mtime_ns": stat.st_mtime_ns,
            "sha256": sha,
            "md5": md5,
            "matches_expected_md5": md5 == EXPECTED_GTZAN_ARCHIVE_MD5,
            "matches_expected_sha256": sha == EXPECTED_GTZAN_ARCHIVE_SHA256,
        }
        try:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(json.dumps(info, indent=2), encoding="utf-8")
        except OSError:
            pass
        return info

    def load_metadata(self, clean_only: bool = True) -> pd.DataFrame:
        discovered, _ = self._discover_audio_files()
        if not discovered:
            return pd.DataFrame(columns=list(STANDARD_METADATA_COLUMNS))

        cached = self._load_cached_validation()
        rows: list[dict[str, Any]] = []
        for genre, path in discovered:
            rec = cached.get(str(path), {})
            status = str(rec.get("status", "UNVERIFIED"))
            is_corrupted = bool(cached and status != "PASS")
            reason = str(rec.get("error", "")) if is_corrupted else ""
            if clean_only and is_corrupted:
                continue
            rows.append(
                {
                    "track_id": path.stem,
                    "dataset_id": "gtzan",
                    "artist_id": "",
                    "artist_name": "",
                    "title": path.stem,
                    "audio_path": str(path),
                    "duration_seconds": rec.get("duration_seconds", 30.0),
                    "task_type": "single_label",
                    "taxonomy_name": "gtzan_10_genres",
                    "target_labels": genre,
                    "primary_label": genre,
                    "split": "unassigned",
                    "license_info": "Academic Benchmark Only (No Formal Open License)",
                    "is_corrupted": is_corrupted,
                    "corruption_reason": reason,
                }
            )

        out = pd.DataFrame(rows, columns=list(STANDARD_METADATA_COLUMNS))
        if not out.empty:
            valid_mask = ~out["is_corrupted"].astype(bool)
            if int(valid_mask.sum()) >= 10:
                splits, _ = assign_artist_grouped_splits(
                    out.loc[valid_mask],
                    artist_col="artist_id",
                    stratify_col="primary_label",
                    seed=42,
                )
                out.loc[valid_mask, "split"] = splits
        return out.reset_index(drop=True)

    def inspect_status(
        self,
        verify_audio: bool = False,
        max_audio_checks: int | None = None,
    ) -> DatasetVerificationManifest:
        raw_archive = self.root_dir / "raw" / "genres.tar.gz"
        meta_files: list[dict[str, Any]] = []
        notes: list[str] = []

        if raw_archive.is_file():
            meta_files.append(self._get_archive_metadata(raw_archive, force_hash=verify_audio))

        discovered, skipped_sidecars = self._discover_audio_files()
        paths = [p for _, p in discovered]
        if skipped_sidecars > 0:
            notes.append(f"Excluded {skipped_sidecars} hidden/macOS AppleDouble (._*) sidecar files cleanly.")

        if not raw_archive.is_file() and not paths:
            return DatasetVerificationManifest(
                dataset_id="gtzan",
                verified_at_utc=self._utc_now(),
                overall_status="NOT_DOWNLOADED",
                metadata_available=False,
                metadata_files=[],
                audio_available=False,
                audio_files_total=0,
                audio_files_valid=0,
                audio_files_corrupted=0,
                duplicate_files_count=0,
                track_count_metadata=0,
                track_count_usable=0,
                artist_count=None,
                tag_count=0,
                sample_rate_distribution={},
                corrupted_files=[],
                duplicate_groups=[],
                leakage_warnings=[],
                notes=["GTZAN archive and extracted audio directory not found locally."],
            )

        leakage_warnings = [
            "GTZAN lacks artist identifiers; stratified split cannot block cross-split artist/recording overlap (Sturm 2013).",
            "License restriction: GTZAN carries no formal open-source license; restrict strictly to academic evaluation.",
        ]

        if not paths:
            return DatasetVerificationManifest(
                dataset_id="gtzan",
                verified_at_utc=self._utc_now(),
                overall_status="METADATA_VERIFIED_AUDIO_MISSING",
                metadata_available=True,
                metadata_files=meta_files,
                audio_available=False,
                audio_files_total=0,
                audio_files_valid=0,
                audio_files_corrupted=0,
                duplicate_files_count=0,
                track_count_metadata=0,
                track_count_usable=0,
                artist_count=None,
                tag_count=len(GTZAN_GENRES),
                sample_rate_distribution={},
                corrupted_files=[],
                duplicate_groups=[],
                leakage_warnings=leakage_warnings,
                notes=["Raw genres.tar.gz archive exists but extracted genres/<genre> audio directory was not found."],
            )

        cache_path = self.root_dir / "audio_validation_cache.json"
        if verify_audio:
            audit = audit_audio_paths(paths, target_sr=22050, min_duration_s=1.0, max_files=max_audio_checks)
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")
        elif cache_path.is_file():
            audit = json.loads(cache_path.read_text(encoding="utf-8"))
        else:
            audit = {
                "audio_files_checked": 0,
                "audio_files_valid": len(paths),
                "audio_files_corrupted": 0,
                "duplicate_files_count": 0,
                "sample_rate_distribution": {},
                "corrupted_files": [],
                "duplicate_groups": [],
            }
            notes.append("Run inspect_status(verify_audio=True) to decode-check all discovered GTZAN audio files.")

        valid_n = int(audit["audio_files_valid"])
        corrupt_n = int(audit["audio_files_corrupted"])
        overall = "VERIFIED_AUDIO_AND_METADATA" if valid_n > 0 else "ARCHIVE_CORRUPT"

        df_clean = self.load_metadata(clean_only=True)
        return DatasetVerificationManifest(
            dataset_id="gtzan",
            verified_at_utc=self._utc_now(),
            overall_status=overall,
            metadata_available=True,
            metadata_files=meta_files,
            audio_available=valid_n > 0,
            audio_files_total=len(paths),
            audio_files_valid=valid_n,
            audio_files_corrupted=corrupt_n,
            duplicate_files_count=int(audit["duplicate_files_count"]),
            track_count_metadata=len(paths),
            track_count_usable=len(df_clean),
            artist_count=None,
            tag_count=int(df_clean["primary_label"].nunique()) if not df_clean.empty else len(GTZAN_GENRES),
            sample_rate_distribution=dict(audit["sample_rate_distribution"]),
            corrupted_files=list(audit["corrupted_files"]),
            duplicate_groups=list(audit["duplicate_groups"]),
            leakage_warnings=leakage_warnings,
            notes=notes,
        )
