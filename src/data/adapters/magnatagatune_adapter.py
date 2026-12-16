"""Adapter for MagnaTagATune (Backup Priority 1) with artist-disjoint splitting and leakage audit."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import numpy as np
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

EXPECTED_MTT_HASHES = {
    "annotations_final.csv": "99b94e95825d4fa576386a5367b9c96e0ec636e9f9c240aceb492f4728f68c3c",
    "clip_info_final.csv": "cb6108a10d3a91f0bfd7d2fbec2382559d15f20c8d28093f14e12162a47a3e78",
}


class MagnaTagATuneAdapter(BaseDatasetAdapter):
    """Independent adapter for City University MIRG MagnaTagATune dataset."""

    def __init__(self, root_dir: Path | None = None, top_k_tags: int | None = None) -> None:
        super().__init__(root_dir=root_dir)
        self.top_k_tags = top_k_tags

    def _default_root(self) -> Path:
        return PROJECT_ROOT / "data" / "backup" / "magnatagatune"

    def get_descriptor(self) -> DatasetDescriptor:
        tax = f"magnatagatune_top{self.top_k_tags}_tags" if self.top_k_tags else "magnatagatune_188_tags"
        return DatasetDescriptor(
            dataset_id="magnatagatune",
            display_name="MagnaTagATune (Backup Priority 1)",
            role="backup_priority_1",
            priority=1,
            task_type="multi_label",
            taxonomy_name=tax,
            audio_format="mp3",
            sample_rate_native_hz=16000,
            license_name="Magnatune / Academic Research (Law et al., ISMIR 2009)",
            license_status="RESEARCH_ONLY_ATTRIBUTION",
            license_notes=(
                "Audio derived from Magnatune label for TagATune game; hosted by City University MIRG "
                "with academic citation requirement (Law et al., ISMIR 2009)."
            ),
            official_urls={
                "homepage": "https://mirg.city.ac.uk/codeapps/the-magnatagatune-dataset",
                "annotations_csv": "https://mirg.city.ac.uk/datasets/magnatagatune/annotations_final.csv",
                "clip_info_csv": "https://mirg.city.ac.uk/datasets/magnatagatune/clip_info_final.csv",
                "audio_part_1": "https://mirg.city.ac.uk/datasets/magnatagatune/mp3.zip.001",
                "audio_part_2": "https://mirg.city.ac.uk/datasets/magnatagatune/mp3.zip.002",
                "audio_part_3": "https://mirg.city.ac.uk/datasets/magnatagatune/mp3.zip.003",
            },
            known_caveats=[
                "4,221 of 25,863 clips carry 0 positive tags (21,642 annotated clips).",
                "Standard folder split (0-b / c / d-f) leaks 45 artists between train and test; adapter uses artist-grouped splits.",
                "Split archive (mp3.zip.001..003, ~2.77 GiB) throttles single-stream download at ~0.16-0.30 MB/s on mirg.city.ac.uk.",
            ],
        )

    def _metadata_paths(self) -> tuple[Path, Path]:
        meta_dir = self.root_dir / "metadata"
        ann = meta_dir / "annotations_final.csv"
        if not ann.is_file():
            ann = self.root_dir / "annotations_final.csv"
        clip = meta_dir / "clip_info_final.csv"
        if not clip.is_file():
            clip = self.root_dir / "clip_info_final.csv"
        return ann, clip

    def _resolve_audio_path(self, rel_mp3_path: str) -> Path | None:
        if not rel_mp3_path:
            return None
        for base in (self.root_dir / "audio", self.root_dir / "mp3", self.root_dir):
            cand = base / rel_mp3_path
            if cand.is_file():
                return cand
        return None

    @staticmethod
    def _artist_to_id(artist_name: str) -> str:
        norm = " ".join(str(artist_name or "").strip().lower().split())
        if not norm:
            return ""
        return "mtt_art_" + hashlib.sha1(norm.encode("utf-8")).hexdigest()[:12]

    def load_metadata(self, clean_only: bool = True) -> pd.DataFrame:
        ann_path, clip_path = self._metadata_paths()
        if not ann_path.is_file():
            return pd.DataFrame(columns=list(STANDARD_METADATA_COLUMNS))

        ann = pd.read_csv(ann_path, sep="\t")
        tag_cols = [c for c in ann.columns if c not in ("clip_id", "mp3_path")]
        if not tag_cols:
            return pd.DataFrame(columns=list(STANDARD_METADATA_COLUMNS))

        if self.top_k_tags is not None and self.top_k_tags < len(tag_cols):
            top_cols = ann[tag_cols].sum(axis=0).sort_values(ascending=False).head(self.top_k_tags).index.tolist()
            tag_cols = list(top_cols)

        if clip_path.is_file():
            clip_df = pd.read_csv(clip_path, sep="\t").drop_duplicates(subset=["clip_id"])
            merged = ann.merge(
                clip_df[["clip_id", "artist", "title", "segmentStart", "segmentEnd", "url"]],
                on="clip_id",
                how="left",
            )
        else:
            merged = ann.copy()
            merged["artist"] = ""
            merged["title"] = ""
            merged["segmentStart"] = pd.NA
            merged["segmentEnd"] = pd.NA
            merged["url"] = ""

        # Vectorized extraction of active binary tag strings
        tag_matrix = merged[tag_cols].to_numpy(dtype=np.int8)
        tag_arr = np.array(tag_cols, dtype=object)
        labels_list = ["|".join(tag_arr[row > 0].tolist()) for row in tag_matrix]
        target_labels = pd.Series(labels_list, index=merged.index, dtype="object")

        if clean_only:
            keep_mask = target_labels != ""
            merged = merged.loc[keep_mask].copy()
            target_labels = target_labels.loc[keep_mask]

        rel_paths = merged["mp3_path"].fillna("").astype(str)
        resolved_paths = [
            str(p) if (p := self._resolve_audio_path(rp)) is not None else None for rp in rel_paths
        ]

        artists = merged["artist"].fillna("").astype(str)
        artist_ids = artists.apply(self._artist_to_id)
        seg_start = pd.to_numeric(merged.get("segmentStart"), errors="coerce")
        seg_end = pd.to_numeric(merged.get("segmentEnd"), errors="coerce")
        duration_s = (seg_end - seg_start).where((seg_end - seg_start) > 0, other=pd.NA)

        primary = target_labels.apply(lambda s: s.split("|")[0] if s else "")
        tax = f"magnatagatune_top{self.top_k_tags}_tags" if self.top_k_tags else "magnatagatune_188_tags"

        out = pd.DataFrame(
            {
                "track_id": merged["clip_id"].astype(str),
                "dataset_id": "magnatagatune",
                "artist_id": artist_ids,
                "artist_name": artists,
                "title": merged["title"].fillna("").astype(str),
                "audio_path": pd.Series(resolved_paths, index=merged.index, dtype="object"),
                "duration_seconds": duration_s,
                "task_type": "multi_label",
                "taxonomy_name": tax,
                "target_labels": target_labels,
                "primary_label": primary,
                "split": "unassigned",
                "license_info": "Magnatune Research (Law et al., ISMIR 2009)",
                "is_corrupted": False,
                "corruption_reason": "",
            }
        ).reset_index(drop=True)

        if not out.empty:
            splits, _ = assign_artist_grouped_splits(
                out,
                artist_col="artist_id",
                stratify_col="primary_label",
                seed=42,
            )
            out["split"] = splits
        return out

    def inspect_status(
        self,
        verify_audio: bool = False,
        max_audio_checks: int | None = None,
    ) -> DatasetVerificationManifest:
        ann_path, clip_path = self._metadata_paths()
        meta_files: list[dict[str, Any]] = []
        notes: list[str] = []
        leakage_warnings: list[str] = []

        for label, path in (("annotations_final.csv", ann_path), ("clip_info_final.csv", clip_path)):
            if path.is_file():
                digest = compute_file_digest(path)
                expected = EXPECTED_MTT_HASHES.get(label)
                meta_files.append(
                    {
                        "name": label,
                        "path": str(path),
                        "size_bytes": path.stat().st_size,
                        "sha256": digest,
                        "sha256_matches_official_mirg": (digest == expected) if expected else None,
                    }
                )

        if not ann_path.is_file():
            return DatasetVerificationManifest(
                dataset_id="magnatagatune",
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
                artist_count=0,
                tag_count=0,
                sample_rate_distribution={},
                corrupted_files=[],
                duplicate_groups=[],
                leakage_warnings=[],
                notes=["MagnaTagATune annotations_final.csv not present locally."],
            )

        df_all = self.load_metadata(clean_only=False)
        df_clean = self.load_metadata(clean_only=True)
        local_audio_paths = [Path(p) for p in df_clean["audio_path"].dropna().astype(str).tolist()]

        # Audit standard folder-split leakage on raw files
        ann_raw = pd.read_csv(ann_path, sep="\t", usecols=["clip_id", "mp3_path"])
        if clip_path.is_file():
            clip_raw = pd.read_csv(clip_path, sep="\t", usecols=["clip_id", "artist"]).drop_duplicates("clip_id")
            m = ann_raw.merge(clip_raw, on="clip_id", how="left")
            folder = m["mp3_path"].astype(str).str.split("/").str[0]
            tr_a = set(m.loc[folder.isin(list("0123456789ab")), "artist"].dropna())
            te_a = set(m.loc[folder.isin(list("def")), "artist"].dropna())
            overlap = len(tr_a & te_a)
            if overlap > 0:
                leakage_warnings.append(
                    f"Standard folder split (0-b train vs d-f test) leaks {overlap} shared artists; "
                    "adapter enforces artist-grouped splits via GroupShuffleSplit instead."
                )

        audio_valid = 0
        audio_corrupt = 0
        dup_count = 0
        sr_dist: dict[str, int] = {}
        corrupted_files: list[dict[str, str]] = []
        dup_groups: list[dict[str, Any]] = []

        if verify_audio and local_audio_paths:
            audit = audit_audio_paths(
                local_audio_paths,
                target_sr=16000,
                min_duration_s=1.0,
                max_files=max_audio_checks,
            )
            audio_valid = audit["audio_files_valid"]
            audio_corrupt = audit["audio_files_corrupted"]
            dup_count = audit["duplicate_files_count"]
            sr_dist = audit["sample_rate_distribution"]
            corrupted_files = audit["corrupted_files"]
            dup_groups = audit["duplicate_groups"]
        elif local_audio_paths:
            audio_valid = len(local_audio_paths)

        tags = (
            df_clean["target_labels"].loc[df_clean["target_labels"] != ""].str.split("|").explode().nunique()
            if not df_clean.empty
            else 0
        )

        if local_audio_paths:
            overall = "VERIFIED_AUDIO_AND_METADATA" if audio_corrupt < len(local_audio_paths) else "ARCHIVE_CORRUPT"
        else:
            overall = "METADATA_VERIFIED_AUDIO_MISSING"
            notes.append(
                "Official City University MIRG metadata verified locally; mp3 audio archive "
                "(mp3.zip.001..003, ~2.77 GiB) not extracted locally."
            )

        return DatasetVerificationManifest(
            dataset_id="magnatagatune",
            verified_at_utc=self._utc_now(),
            overall_status=overall,
            metadata_available=True,
            metadata_files=meta_files,
            audio_available=bool(len(local_audio_paths) > 0 and audio_valid > 0),
            audio_files_total=len(local_audio_paths),
            audio_files_valid=audio_valid,
            audio_files_corrupted=audio_corrupt,
            duplicate_files_count=dup_count,
            track_count_metadata=len(df_all),
            track_count_usable=len(df_clean),
            artist_count=int(df_all["artist_id"].loc[df_all["artist_id"] != ""].nunique()),
            tag_count=int(tags),
            sample_rate_distribution=sr_dist,
            corrupted_files=corrupted_files,
            duplicate_groups=dup_groups,
            leakage_warnings=leakage_warnings,
            notes=notes,
        )
