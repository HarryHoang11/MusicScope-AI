"""Primary MTG-Jamendo dataset adapter wrapping existing verified metadata without altering Phase 2 state."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.config import (
    MANIFESTS_DIR,
    METADATA_CACHE_DIR,
    PROJECT_ROOT,
    RAW_METADATA_DIR,
    inspect_platform_status,
)
from src.data.adapters.base_adapter import (
    STANDARD_METADATA_COLUMNS,
    BaseDatasetAdapter,
    DatasetDescriptor,
    DatasetVerificationManifest,
    compute_file_digest,
)
from src.services.unified_data_service import load_unified_mtg_catalog_view


class MTGJamendoAdapter(BaseDatasetAdapter):
    """Read-only adapter for primary MTG-Jamendo metadata and blocked audio channel."""

    def _default_root(self) -> Path:
        return PROJECT_ROOT / "data"

    def get_descriptor(self) -> DatasetDescriptor:
        return DatasetDescriptor(
            dataset_id="mtg_jamendo",
            display_name="MTG-Jamendo (Primary)",
            role="primary",
            priority=0,
            task_type="multi_label",
            taxonomy_name="mtg_jamendo_87_genres",
            audio_format="mp3",
            sample_rate_native_hz=44100,
            license_name="Creative Commons track licenses + CC BY-NC-SA 4.0 metadata",
            license_status="TRACK_LEVEL_CC",
            license_notes=(
                "Metadata verified from upstream commit cafd8e20c2. Individual tracks carry Creative Commons "
                "licenses (ND derivatives excluded for redistribution/adaptation audits)."
            ),
            official_urls={
                "repository": "https://github.com/MTG/mtg-jamendo-dataset",
                "homepage": "https://mtg.github.io/mtg-jamendo-dataset/",
            },
            known_caveats=[
                "Audio channel currently BLOCKED locally (0 verified local audio files; incomplete pilot tar).",
                "Of 55,609 metadata tracks, 36,728 hold eligible Non-ND licenses and 36,664 align with clean tags.",
                "349 Pilot bucket-10 candidates identified; awaiting official audio unblocking.",
            ],
        )

    def load_metadata(self, clean_only: bool = True) -> pd.DataFrame:
        try:
            df, _ = load_unified_mtg_catalog_view(allow_legacy_fallback=True)
        except FileNotFoundError:
            return pd.DataFrame(columns=list(STANDARD_METADATA_COLUMNS))
        if df.empty:
            return pd.DataFrame(columns=list(STANDARD_METADATA_COLUMNS))

        work = df.copy()
        if clean_only and "eligibility_decision" in work.columns:
            work = work[work["eligibility_decision"] == "ELIGIBLE"].copy()
            if "genre_tags" in work.columns:
                work = work[work["genre_tags"].astype(str) != ""].copy()

        genres = work.get("genre_tags", pd.Series("", index=work.index)).fillna("").astype(str)
        primary = genres.apply(lambda s: s.split("|")[0] if s else "")

        out = pd.DataFrame(
            {
                "track_id": work["track_id"].astype(str),
                "dataset_id": "mtg_jamendo",
                "artist_id": work["artist_id"].astype(str),
                "artist_name": work.get("artist_name", work["artist_id"]).astype(str),
                "title": work.get("track_title", "").astype(str),
                "audio_path": pd.Series([None] * len(work), index=work.index, dtype="object"),
                "duration_seconds": pd.to_numeric(
                    work["duration_seconds"] if "duration_seconds" in work.columns else work.get("duration", None),
                    errors="coerce",
                ),
                "task_type": "multi_label",
                "taxonomy_name": "mtg_jamendo_87_genres",
                "target_labels": genres,
                "primary_label": primary,
                "split": work.get("split", "unassigned").astype(str),
                "license_info": work.get("license_category", "UNKNOWN").astype(str),
                "is_corrupted": False,
                "corruption_reason": "",
            }
        )
        return out.reset_index(drop=True)

    def inspect_status(
        self,
        verify_audio: bool = False,
        max_audio_checks: int | None = None,
    ) -> DatasetVerificationManifest:
        st = inspect_platform_status()
        df_all = self.load_metadata(clean_only=False)
        df_clean = self.load_metadata(clean_only=True)

        meta_files: list[dict[str, Any]] = []
        for cand in (
            RAW_METADATA_DIR / "data" / "raw_30s_cleantags_50artists.tsv",
            MANIFESTS_DIR / "audio_licenses.csv",
            METADATA_CACHE_DIR / "metadata_catalog.parquet",
        ):
            if cand.is_file():
                meta_files.append(
                    {
                        "path": str(cand),
                        "size_bytes": cand.stat().st_size,
                        "sha256": compute_file_digest(cand),
                    }
                )

        if not st.metadata_available:
            overall = "NOT_DOWNLOADED"
        elif st.audio_status == "VERIFIED" and st.local_audio_files_count > 0:
            overall = "VERIFIED_AUDIO_AND_METADATA"
        else:
            overall = "METADATA_VERIFIED_AUDIO_BLOCKED"

        tags = (
            df_clean["target_labels"].loc[df_clean["target_labels"] != ""].str.split("|").explode().nunique()
            if not df_clean.empty
            else 0
        )

        return DatasetVerificationManifest(
            dataset_id="mtg_jamendo",
            verified_at_utc=self._utc_now(),
            overall_status=overall,
            metadata_available=bool(st.metadata_available),
            metadata_files=meta_files,
            audio_available=bool(st.audio_status == "VERIFIED" and st.local_audio_files_count > 0),
            audio_files_total=int(st.local_audio_files_count),
            audio_files_valid=int(st.local_audio_files_count) if st.audio_status == "VERIFIED" else 0,
            audio_files_corrupted=0,
            duplicate_files_count=0,
            track_count_metadata=int(st.metadata_tracks_count),
            track_count_usable=int(len(df_clean)),
            artist_count=int(df_all["artist_id"].nunique()) if not df_all.empty else 0,
            tag_count=int(tags),
            sample_rate_distribution={},
            corrupted_files=[],
            duplicate_groups=[],
            leakage_warnings=[],
            notes=[
                f"MTG audio_status={st.audio_status}; phase_2_1_gate={st.phase_2_1_gate}; phase_2_2_decision={st.phase_2_2_decision}",
                f"Eligible license records={st.license_eligible_count:,}; pilot candidates={st.pilot_candidates_count:,}",
            ],
        )
