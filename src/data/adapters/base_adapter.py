"""Base dataset adapter contract, verification manifest schema, and shared audit utilities."""

from __future__ import annotations

import hashlib
import json
import logging
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, StratifiedShuffleSplit

from src.audio.validator import validate_audio_file
from src.config import PROJECT_ROOT

logger = logging.getLogger(__name__)


STANDARD_METADATA_COLUMNS = (
    "track_id",
    "dataset_id",
    "artist_id",
    "artist_name",
    "title",
    "audio_path",
    "duration_seconds",
    "task_type",
    "taxonomy_name",
    "target_labels",
    "primary_label",
    "split",
    "license_info",
    "is_corrupted",
    "corruption_reason",
)


@dataclass(frozen=True)
class DatasetDescriptor:
    """Immutable metadata describing a dataset's scientific scope, license, and caveats."""

    dataset_id: str
    display_name: str
    role: str
    priority: int
    task_type: str  # "multi_label" | "single_label"
    taxonomy_name: str
    audio_format: str
    sample_rate_native_hz: int | None
    license_name: str
    license_status: str
    license_notes: str
    official_urls: dict[str, str] = field(default_factory=dict)
    known_caveats: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class DatasetVerificationManifest:
    """Verified on-disk integrity, audio validation, duplicate check, and split leakage report."""

    dataset_id: str
    verified_at_utc: str
    overall_status: str
    metadata_available: bool
    metadata_files: list[dict[str, Any]]
    audio_available: bool
    audio_files_total: int
    audio_files_valid: int
    audio_files_corrupted: int
    duplicate_files_count: int
    track_count_metadata: int
    track_count_usable: int
    artist_count: int | None
    tag_count: int
    sample_rate_distribution: dict[str, int]
    corrupted_files: list[dict[str, str]]
    duplicate_groups: list[dict[str, Any]]
    leakage_warnings: list[str]
    notes: list[str]

    def to_dict(self) -> dict[str, Any]:
        """Serialize manifest dataclass to JSON-safe dictionary."""
        return asdict(self)


def compute_file_digest(path: Path, algorithm: str = "sha256") -> str:
    """Compute streaming hex cryptographic digest for a file without loading it all into RAM."""
    hasher = hashlib.new(algorithm)
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def assign_artist_grouped_splits(
    df: pd.DataFrame,
    artist_col: str = "artist_id",
    stratify_col: str | None = "primary_label",
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    seed: int = 42,
) -> tuple[pd.Series, list[str]]:
    """Assign deterministic train/validation/test splits, preventing artist leakage when possible."""
    if not np.isclose(train_ratio + val_ratio + test_ratio, 1.0, atol=1e-6):
        raise ValueError("train_ratio + val_ratio + test_ratio must sum to 1.0")
    if df.empty:
        return pd.Series([], index=df.index, dtype="object"), ["Dataset empty; no splits assigned."]

    warnings: list[str] = []
    splits = pd.Series("unassigned", index=df.index, dtype="object")
    idx = np.arange(len(df))

    artists = df[artist_col].fillna("").astype(str).str.strip() if artist_col in df.columns else pd.Series("", index=df.index)
    has_artists = bool((artists != "").sum() == len(df) and artists.nunique() >= 3)

    if has_artists:
        gss_test = GroupShuffleSplit(n_splits=1, test_size=test_ratio, random_state=seed)
        train_val_pos, test_pos = next(gss_test.split(idx, groups=artists.to_numpy()))

        rel_val = val_ratio / (train_ratio + val_ratio)
        tv_artists = artists.iloc[train_val_pos].to_numpy()
        if pd.Series(tv_artists).nunique() >= 2:
            gss_val = GroupShuffleSplit(n_splits=1, test_size=rel_val, random_state=seed + 1)
            tr_sub, va_sub = next(gss_val.split(train_val_pos, groups=tv_artists))
            train_pos = train_val_pos[tr_sub]
            val_pos = train_val_pos[va_sub]
        else:
            train_pos = train_val_pos
            val_pos = np.array([], dtype=int)
            warnings.append("Too few unique artists in train/val pool to isolate validation group.")

        splits.iloc[train_pos] = "train"
        splits.iloc[val_pos] = "validation"
        splits.iloc[test_pos] = "test"

        # Explicitly verify disjoint artist sets
        a_tr = set(artists.iloc[train_pos])
        a_va = set(artists.iloc[val_pos])
        a_te = set(artists.iloc[test_pos])
        if (a_tr & a_va) or (a_tr & a_te) or (a_va & a_te):
            raise AssertionError("Artist leakage detected immediately after GroupShuffleSplit.")
        return splits, warnings

    warnings.append(
        "Artist identifiers unavailable or insufficient; fell back to track-level split "
        "(potential same-artist leakage across train/val/test)."
    )
    strat_vals = None
    if stratify_col and stratify_col in df.columns:
        cand = df[stratify_col].fillna("UNKNOWN").astype(str)
        n_cls = int(cand.nunique())
        n_test_est = int(np.ceil(len(df) * test_ratio))
        rel_val = val_ratio / (train_ratio + val_ratio)
        n_val_est = int(np.ceil((len(df) - n_test_est) * rel_val))
        if n_cls >= 2 and int(cand.value_counts().min()) >= 3 and n_test_est >= n_cls and n_val_est >= n_cls:
            strat_vals = cand.to_numpy()

    if strat_vals is not None:
        sss_test = StratifiedShuffleSplit(n_splits=1, test_size=test_ratio, random_state=seed)
        train_val_pos, test_pos = next(sss_test.split(idx, strat_vals))
        rel_val = val_ratio / (train_ratio + val_ratio)
        tv_strat = strat_vals[train_val_pos]
        n_tv_cls = int(len(np.unique(tv_strat)))
        if (
            n_tv_cls >= 2
            and int(pd.Series(tv_strat).value_counts().min()) >= 2
            and int(np.ceil(len(train_val_pos) * rel_val)) >= n_tv_cls
        ):
            sss_val = StratifiedShuffleSplit(n_splits=1, test_size=rel_val, random_state=seed + 1)
            tr_sub, va_sub = next(sss_val.split(train_val_pos, tv_strat))
            train_pos = train_val_pos[tr_sub]
            val_pos = train_val_pos[va_sub]
        else:
            rng = np.random.default_rng(seed)
            perm = rng.permutation(train_val_pos)
            n_val = max(1, int(round(len(perm) * rel_val)))
            val_pos = perm[:n_val]
            train_pos = perm[n_val:]
    elif stratify_col and stratify_col in df.columns and int(df[stratify_col].fillna("UNKNOWN").astype(str).nunique()) >= 2:
        # Per-class deterministic allocation preserving every class when total size is too small for sklearn SSS
        rng = np.random.default_rng(seed)
        tr_parts, va_parts, te_parts = [], [], []
        labels_s = df[stratify_col].fillna("UNKNOWN").astype(str)
        for cls_name in sorted(labels_s.unique()):
            c_idx = rng.permutation(idx[labels_s.to_numpy() == cls_name])
            if len(c_idx) >= 3:
                n_te = max(1, int(round(len(c_idx) * test_ratio)))
                n_va = max(1, int(round(len(c_idx) * val_ratio)))
                while n_te + n_va >= len(c_idx):
                    if n_te > 1:
                        n_te -= 1
                    elif n_va > 1:
                        n_va -= 1
                    else:
                        break
                te_parts.append(c_idx[:n_te])
                va_parts.append(c_idx[n_te : n_te + n_va])
                tr_parts.append(c_idx[n_te + n_va :])
            else:
                tr_parts.append(c_idx)
        train_pos = np.concatenate(tr_parts) if tr_parts else np.array([], dtype=int)
        val_pos = np.concatenate(va_parts) if va_parts else np.array([], dtype=int)
        test_pos = np.concatenate(te_parts) if te_parts else np.array([], dtype=int)
    else:
        rng = np.random.default_rng(seed)
        perm = rng.permutation(idx)
        n_test = max(1, int(round(len(perm) * test_ratio)))
        n_val = max(1, int(round(len(perm) * val_ratio)))
        test_pos = perm[:n_test]
        val_pos = perm[n_test : n_test + n_val]
        train_pos = perm[n_test + n_val :]

    splits.iloc[train_pos] = "train"
    splits.iloc[val_pos] = "validation"
    splits.iloc[test_pos] = "test"
    return splits, warnings


def audit_audio_paths(
    audio_paths: list[Path],
    target_sr: int = 22050,
    min_duration_s: float = 1.0,
    max_files: int | None = None,
) -> dict[str, Any]:
    """Run real SoundFile + Librosa validation and SHA-256 duplicate audit across audio files."""
    checked_paths = audio_paths[:max_files] if max_files is not None else audio_paths
    valid_count = 0
    corrupted: list[dict[str, str]] = []
    sr_counts: dict[str, int] = {}
    hash_to_paths: dict[str, list[str]] = {}
    records: list[dict[str, Any]] = []

    for path in checked_paths:
        res = validate_audio_file(path, target_sr=target_sr, min_duration_s=min_duration_s)
        records.append(
            {
                "path": str(path),
                "status": res.status,
                "sha256": res.sha256,
                "sample_rate_native": res.sample_rate_native,
                "duration_seconds": res.duration_seconds,
                "size_bytes": res.size_bytes,
                "error": res.error,
            }
        )
        if res.status == "PASS":
            valid_count += 1
        else:
            corrupted.append({"path": str(path), "status": res.status, "error": res.error})
        if res.sample_rate_native is not None:
            key = str(res.sample_rate_native)
            sr_counts[key] = sr_counts.get(key, 0) + 1
        if res.sha256:
            hash_to_paths.setdefault(res.sha256, []).append(str(path))

    duplicate_groups = [
        {"sha256": digest, "count": len(paths), "paths": paths[:10]}
        for digest, paths in hash_to_paths.items()
        if len(paths) > 1
    ]
    duplicate_files_count = sum(len(paths) - 1 for paths in hash_to_paths.values() if len(paths) > 1)

    return {
        "audio_files_checked": len(checked_paths),
        "audio_files_total_discovered": len(audio_paths),
        "audio_files_valid": valid_count,
        "audio_files_corrupted": len(corrupted),
        "duplicate_files_count": duplicate_files_count,
        "sample_rate_distribution": sr_counts,
        "corrupted_files": corrupted,
        "duplicate_groups": duplicate_groups,
        "records": records,
    }


class BaseDatasetAdapter(ABC):
    """Unified interface for independent dataset ingestion without forced taxonomy merging."""

    def __init__(self, root_dir: Path | None = None) -> None:
        self.root_dir = Path(root_dir) if root_dir is not None else self._default_root()

    @abstractmethod
    def _default_root(self) -> Path:
        """Return canonical workspace directory for this dataset."""

    @abstractmethod
    def get_descriptor(self) -> DatasetDescriptor:
        """Return immutable descriptor and licensing details."""

    @abstractmethod
    def load_metadata(self, clean_only: bool = True) -> pd.DataFrame:
        """Load dataset catalog using canonical metadata columns while preserving native labels."""

    @abstractmethod
    def inspect_status(
        self,
        verify_audio: bool = False,
        max_audio_checks: int | None = None,
    ) -> DatasetVerificationManifest:
        """Inspect real local metadata, audio integrity, duplicates, and split safety."""

    def get_taxonomy(self, clean_only: bool = True) -> dict[str, Any]:
        """Summarize dataset's native label taxonomy, label frequency, and cross-dataset caveat."""
        desc = self.get_descriptor()
        df = self.load_metadata(clean_only=clean_only)
        if df.empty or "target_labels" not in df.columns:
            return {
                "dataset_id": desc.dataset_id,
                "taxonomy_name": desc.taxonomy_name,
                "task_type": desc.task_type,
                "num_classes": 0,
                "label_counts": {},
                "mean_labels_per_track": 0.0,
                "cross_taxonomy_comparable": False,
                "warning": "Dataset metadata unavailable locally or empty.",
            }

        exploded = df["target_labels"].loc[df["target_labels"].astype(str) != ""].astype(str).str.split("|").explode()
        counts = exploded.value_counts()
        per_track = df["target_labels"].astype(str).apply(lambda s: len([x for x in s.split("|") if x]))
        return {
            "dataset_id": desc.dataset_id,
            "taxonomy_name": desc.taxonomy_name,
            "task_type": desc.task_type,
            "num_classes": int(len(counts)),
            "label_counts": {str(k): int(v) for k, v in counts.items()},
            "mean_labels_per_track": float(per_track.mean()),
            "cross_taxonomy_comparable": False,
            "warning": (
                f"Taxonomy '{desc.taxonomy_name}' is native to {desc.display_name}; "
                "raw evaluation metrics MUST NOT be directly equated to datasets with different label spaces."
            ),
        }

    def save_manifest(
        self,
        output_path: Path | None = None,
        verify_audio: bool = False,
        max_audio_checks: int | None = None,
    ) -> Path:
        """Run inspect_status and persist audit manifest JSON deterministically."""
        manifest = self.inspect_status(verify_audio=verify_audio, max_audio_checks=max_audio_checks)
        dest = output_path or (PROJECT_ROOT / "data" / "manifests" / f"{manifest.dataset_id}_manifest.json")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(manifest.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        return dest

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()
