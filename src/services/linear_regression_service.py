"""Dataset discovery, provenance handling, and unit metadata for Linear Regression Analysis."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.config import PROJECT_ROOT
from src.feature_extraction.extractor import FEATURE_NAMES, get_feature_catalog_df
from src.preprocessing.dataset_builder import load_or_create_synthetic_demo
from src.services.analytics_service import get_feature_dataset_for_page
from src.services.backup_dataset_service import load_real_cached_features
from src.services.unified_data_service import (
    LEGACY_METADATA_REL,
    UNIFIED_DATASET_REL,
    load_unified_mtg_catalog_view,
    load_unified_real_feature_catalog,
)

_EXCLUDED_NUMERIC_IDS = {
    "fma_track_id",
    "track_id",
    "artist_id",
    "album_id",
    "audio_size_bytes",
    "native_sample_rate_hz",
    "target_sample_rate_hz",
    "sample_rate_hz",
    "frame_length",
    "hop_length",
}

_CONCEPTUAL_PAIR_CANDIDATES: list[tuple[str, str, str, str]] = [
    ("energy", "loudness", "Energy -> Loudness", "Energy -> Loudness"),
    ("acousticness", "energy", "Acousticness -> Energy", "Acousticness -> Energy"),
    ("danceability", "valence", "Danceability -> Valence", "Danceability -> Valence"),
    ("tempo", "energy", "Tempo -> Energy", "Tempo -> Energy"),
    ("instrumentalness", "speechiness", "Instrumentalness -> Speechiness", "Instrumentalness -> Speechiness"),
]

_LIBROSA_PAIR_CANDIDATES: list[tuple[str, str, str, str]] = [
    ("rms_mean", "spectral_contrast_mean", "Năng lượng RMS -> Độ tương phản phổ (tương đương Energy -> Loudness/Contrast)", "RMS Energy -> Spectral Contrast (Librosa physical analog)"),
    ("spectral_centroid_mean", "spectral_rolloff_mean", "Trọng tâm phổ -> Tần số suy giảm 85%", "Spectral Centroid -> Spectral Rolloff"),
    ("tempo_bpm", "onset_strength_mean", "Nhịp độ Tempo -> Cường độ khởi phát (tương đương Tempo -> Energy)", "Tempo (BPM) -> Onset Strength"),
    ("harmonic_rms_ratio", "zcr_mean", "Tỷ lệ RMS hòa âm -> Tỷ lệ qua trục 0 (ZCR)", "Harmonic RMS Ratio -> Zero-Crossing Rate"),
    ("rms_mean", "spectral_centroid_mean", "Năng lượng RMS -> Trọng tâm phổ", "RMS Energy -> Spectral Centroid"),
    ("zcr_mean", "spectral_bandwidth_mean", "Tỷ lệ qua trục 0 (ZCR) -> Băng thông phổ", "Zero-Crossing Rate -> Spectral Bandwidth"),
]

_FMA_PAIR_CANDIDATES: list[tuple[str, str, str, str]] = [
    ("rmse_mean_01", "spectral_contrast_mean_01", "Năng lượng RMSE -> Tương phản phổ FMA (tương đương Energy -> Contrast)", "FMA RMSE Mean -> Spectral Contrast Mean"),
    ("spectral_centroid_mean_01", "spectral_rolloff_mean_01", "Trọng tâm phổ -> Tần số suy giảm FMA", "FMA Spectral Centroid -> Spectral Rolloff"),
    ("zcr_mean_01", "spectral_bandwidth_mean_01", "ZCR -> Độ rộng băng thông FMA", "FMA ZCR Mean -> Spectral Bandwidth"),
    ("rmse_mean_01", "spectral_centroid_mean_01", "Năng lượng RMSE -> Trọng tâm phổ FMA", "FMA RMSE Mean -> Spectral Centroid"),
]

_METADATA_PAIR_CANDIDATES: list[tuple[str, str, str, str]] = [
    ("duration_seconds", "n_total_tags", "Thời lượng bản nhạc -> Tổng số thẻ (Siêu dữ liệu)", "Track Duration (s) -> Total Tag Count (Metadata)"),
    ("n_genre_tags", "n_instrument_tags", "Số thẻ thể loại -> Số thẻ nhạc cụ", "Genre Tag Count -> Instrument Tag Count"),
    ("n_genre_tags", "n_mood_theme_tags", "Số thẻ thể loại -> Số thẻ tâm trạng", "Genre Tag Count -> Mood/Theme Tag Count"),
    ("duration_seconds", "n_genre_tags", "Thời lượng bản nhạc -> Số thẻ thể loại", "Track Duration (s) -> Genre Tag Count"),
]


def _get_feature_unit_map() -> dict[str, str]:
    cat_df = get_feature_catalog_df()
    units = dict(zip(cat_df["name"].astype(str), cat_df["unit"].astype(str)))
    units.update(
        {
            "duration_seconds": "seconds",
            "tempo_stability_score": "stability ratio",
            "n_genre_tags": "tags",
            "n_instrument_tags": "tags",
            "n_mood_theme_tags": "tags",
            "n_total_tags": "tags",
            "rmse_mean_01": "RMS energy",
            "spectral_centroid_mean_01": "Hz/bin",
            "spectral_bandwidth_mean_01": "Hz/bin",
            "spectral_rolloff_mean_01": "Hz/bin",
            "zcr_mean_01": "rate",
        }
    )
    return units


def get_valid_numeric_columns(df: pd.DataFrame) -> list[str]:
    """Return strictly non-Boolean numeric feature columns, excluding IDs and constant columns."""
    out: list[str] = []
    for col in df.columns:
        if col in _EXCLUDED_NUMERIC_IDS:
            continue
        ser = df[col]
        if pd.api.types.is_bool_dtype(ser):
            continue
        if pd.api.types.is_numeric_dtype(ser):
            out.append(str(col))
    return out


def get_suggested_pairs_for_columns(numeric_cols: list[str]) -> list[dict[str, str]]:
    """Build truthful suggested X->Y pairs that actually exist in the selected dataset."""
    col_set = set(numeric_cols)
    suggestions: list[dict[str, str]] = []
    for src in (_CONCEPTUAL_PAIR_CANDIDATES + _LIBROSA_PAIR_CANDIDATES + _FMA_PAIR_CANDIDATES + _METADATA_PAIR_CANDIDATES):
        x_col, y_col, label_vi, label_en = src
        if x_col in col_set and y_col in col_set:
            suggestions.append(
                {
                    "x_col": x_col,
                    "y_col": y_col,
                    "label_vi": label_vi,
                    "label_en": label_en,
                }
            )
    if not suggestions and len(numeric_cols) >= 2:
        suggestions.append(
            {
                "x_col": numeric_cols[0],
                "y_col": numeric_cols[1],
                "label_vi": f"{numeric_cols[0]} -> {numeric_cols[1]}",
                "label_en": f"{numeric_cols[0]} -> {numeric_cols[1]}",
            }
        )
    return suggestions


def list_regression_datasets(project_root: Path | None = None) -> list[dict[str, Any]]:
    """Discover real, metadata-only, and opt-in synthetic datasets available on the runtime host."""
    root = project_root or PROJECT_ROOT
    items: list[dict[str, Any]] = []

    if project_root is None:
        df_gtz = load_real_cached_features("gtzan")
    else:
        gtz_pq = root / "data" / "processed" / "cache_v2" / "gtzan" / "acoustic" / "features.parquet"
        df_gtz = pd.read_parquet(gtz_pq) if gtz_pq.is_file() else None
    if df_gtz is not None and not df_gtz.empty:
        items.append(
            {
                "key": "gtzan_cache_v2",
                "label_vi": f"GTZAN Cache v2 — Đặc trưng Âm thanh Thật ({len(df_gtz):,} bản nhạc · INTERNAL_POC_ONLY)",
                "label_en": f"GTZAN Cache v2 — Real Acoustic Features ({len(df_gtz):,} tracks · INTERNAL_POC_ONLY)",
                "is_synthetic": False,
                "is_metadata_only": False,
                "data_status": "REAL_AUDIO_FEATURES_INTERNAL_POC_ONLY",
                "source_dataset": "gtzan_cache_v2",
            }
        )

    fma_pq = root / "data" / "processed" / "migration" / "fma_small" / "precomputed_features.parquet"
    if fma_pq.is_file():
        items.append(
            {
                "key": "fma_small_precomputed",
                "label_vi": "FMA Small — 518 Đặc trưng Âm thanh Tính sẵn (8,000 bản nhạc · Metadata/Features)",
                "label_en": "FMA Small — 518 Precomputed Acoustic Features (8,000 tracks · Research Features)",
                "is_synthetic": False,
                "is_metadata_only": False,
                "data_status": "REAL_PRECOMPUTED_FEATURES_AUDIO_MISSING",
                "source_dataset": "fma_small_precomputed",
            }
        )

    if project_root is None:
        df_real_mtg, _, status_mtg = get_feature_dataset_for_page(use_synthetic_preview=False)
        if df_real_mtg is not None and not df_real_mtg.empty:
            items.append(
                {
                    "key": "mtg_pilot_real",
                    "label_vi": f"MTG-Jamendo Pilot — Đặc trưng Thật Đã xác minh ({len(df_real_mtg):,} bản nhạc)",
                    "label_en": f"MTG-Jamendo Pilot — Verified Real Audio Features ({len(df_real_mtg):,} tracks)",
                    "is_synthetic": False,
                    "is_metadata_only": False,
                    "data_status": status_mtg,
                    "source_dataset": "mtg_jamendo_pilot",
                }
            )

    uni_pq = root / UNIFIED_DATASET_REL
    meta_pq = root / LEGACY_METADATA_REL
    if uni_pq.is_file() or meta_pq.is_file():
        items.append(
            {
                "key": "mtg_metadata",
                "label_vi": "MTG-Jamendo — Siêu dữ liệu Đã xác minh (55,609 bản nhạc · Chỉ biến Metadata)",
                "label_en": "MTG-Jamendo — Verified Catalog Metadata (55,609 tracks · Metadata Variables Only)",
                "is_synthetic": False,
                "is_metadata_only": True,
                "data_status": "METADATA_ONLY_VERIFIED",
                "source_dataset": "mtg_jamendo_metadata",
            }
        )

    items.append(
        {
            "key": "synthetic_demo",
            "label_vi": "Dữ liệu Tổng hợp (SYNTHETIC_DEMO · 240 mẫu · 65 Đặc trưng Librosa)",
            "label_en": "Synthetic Demo Fixture (SYNTHETIC_DEMO · 240 tracks · 65 Librosa Features)",
            "is_synthetic": True,
            "is_metadata_only": False,
            "data_status": "SYNTHETIC_DEMO",
            "source_dataset": "synthetic_demo",
        }
    )
    return items


def load_regression_dataset(dataset_key: str, project_root: Path | None = None) -> dict[str, Any]:
    """Load selected verified real, metadata-only, or labeled synthetic dataset with full provenance."""
    root = project_root or PROJECT_ROOT
    unit_map = _get_feature_unit_map()

    if dataset_key == "gtzan_cache_v2":
        if project_root is None:
            df = load_real_cached_features("gtzan")
        else:
            df, _ = load_unified_real_feature_catalog("gtzan", project_root=root)
        if df is None or df.empty:
            raise FileNotFoundError("GTZAN Cache v2 features are not available in this workspace.")
        meta_info = {
            "key": "gtzan_cache_v2",
            "label_vi": f"GTZAN Cache v2 ({len(df):,} bản nhạc thật · INTERNAL_POC_ONLY)",
            "label_en": f"GTZAN Cache v2 ({len(df):,} real tracks · INTERNAL_POC_ONLY)",
            "is_synthetic": False,
            "is_metadata_only": False,
            "data_status": "REAL_AUDIO_FEATURES_INTERNAL_POC_ONLY",
            "source_dataset": "gtzan_cache_v2",
            "filter_col": "primary_label" if "primary_label" in df.columns else None,
            "provenance_note_vi": "Đặc trưng Librosa thật trích xuất từ 984 tệp WAV GTZAN sạch (INTERNAL_POC_ONLY — chỉ dùng nghiên cứu, không phân phối thương mại).",
            "provenance_note_en": "Real Librosa DSP descriptors extracted from 984 clean GTZAN WAV tracks (INTERNAL_POC_ONLY — research use only).",
        }
    elif dataset_key == "fma_small_precomputed":
        fma_pq = root / "data" / "processed" / "migration" / "fma_small" / "precomputed_features.parquet"
        if not fma_pq.is_file():
            raise FileNotFoundError(f"Missing FMA Small precomputed features: {fma_pq}")
        df = pd.read_parquet(fma_pq)
        canon_pq = root / "data" / "processed" / "migration" / "fma_small" / "canonical_tracks.parquet"
        if canon_pq.is_file():
            canon_df = pd.read_parquet(canon_pq)
            join_cols = [c for c in ["track_id", "primary_label", "split", "license_bucket"] if c in canon_df.columns]
            if "track_id" in join_cols and "track_id" in df.columns:
                df = df.merge(canon_df[join_cols].drop_duplicates("track_id"), on="track_id", how="left")
        meta_info = {
            "key": "fma_small_precomputed",
            "label_vi": f"FMA Small Precomputed ({len(df):,} bản nhạc · 518 đặc trưng tính sẵn)",
            "label_en": f"FMA Small Precomputed ({len(df):,} tracks · 518 precomputed features)",
            "is_synthetic": False,
            "is_metadata_only": False,
            "data_status": "REAL_PRECOMPUTED_FEATURES_AUDIO_MISSING",
            "source_dataset": "fma_small_precomputed",
            "filter_col": "primary_label" if "primary_label" in df.columns else None,
            "provenance_note_vi": "518 đặc trưng âm học tính sẵn từ FMA Small (audio MP3 thô chưa có trên đĩa; dùng cho phân tích thống kê đa nguồn ở chế độ features-only).",
            "provenance_note_en": "518 precomputed acoustic features from FMA Small (raw MP3 audio absent locally; features-only statistical analysis).",
        }
    elif dataset_key == "mtg_pilot_real":
        df, _, st_msg = get_feature_dataset_for_page(use_synthetic_preview=False)
        if df is None or df.empty:
            raise FileNotFoundError("MTG-Jamendo real Pilot audio features are currently blocked.")
        meta_info = {
            "key": "mtg_pilot_real",
            "label_vi": f"MTG-Jamendo Pilot ({len(df):,} bản nhạc thật)",
            "label_en": f"MTG-Jamendo Pilot ({len(df):,} real tracks)",
            "is_synthetic": False,
            "is_metadata_only": False,
            "data_status": st_msg,
            "source_dataset": "mtg_jamendo_pilot",
            "filter_col": None,
            "provenance_note_vi": "Đặc trưng trích xuất từ MTG-Jamendo Audio Pilot đã xác minh.",
            "provenance_note_en": "Features extracted from verified MTG-Jamendo Audio Pilot.",
        }
    elif dataset_key == "mtg_metadata":
        df, _ = load_unified_mtg_catalog_view(project_root=root, allow_legacy_fallback=project_root is not None)
        meta_info = {
            "key": "mtg_metadata",
            "label_vi": f"MTG-Jamendo Metadata ({len(df):,} bản nhạc · Chỉ biến Metadata)",
            "label_en": f"MTG-Jamendo Metadata ({len(df):,} tracks · Metadata Only)",
            "is_synthetic": False,
            "is_metadata_only": True,
            "data_status": "METADATA_ONLY_VERIFIED",
            "source_dataset": "mtg_jamendo_metadata",
            "filter_col": "license_category" if "license_category" in df.columns else None,
            "provenance_note_vi": "CHỈ LÀ SIÊU DỮ LIỆU (METADATA_ONLY): Phân tích hồi quy được thực hiện trên metadata/thông số danh mục (duration, tag counts), KHÔNG phải trực tiếp trên tín hiệu waveform.",
            "provenance_note_en": "METADATA_ONLY: Regression runs on catalog metadata variables (duration, tag counts), NOT directly on audio waveform features.",
        }
    elif dataset_key == "synthetic_demo":
        df = load_or_create_synthetic_demo()
        meta_info = {
            "key": "synthetic_demo",
            "label_vi": f"Dữ liệu Tổng hợp SYNTHETIC_DEMO ({len(df):,} mẫu · Chỉ kiểm thử)",
            "label_en": f"Synthetic Demo SYNTHETIC_DEMO ({len(df):,} tracks · Testing/UI Only)",
            "is_synthetic": True,
            "is_metadata_only": False,
            "data_status": "SYNTHETIC_DEMO",
            "source_dataset": "synthetic_demo",
            "filter_col": None,
            "provenance_note_vi": "CẢNH BÁO DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA): Kết quả hồi quy dưới đây chỉ dùng minh họa quy trình và kiểm thử giao diện, KHÔNG phải dữ liệu âm nhạc thật.",
            "provenance_note_en": "SYNTHETIC DATA WARNING: Regression output below illustrates methodology/UI on synthetic fixtures ONLY and must not be interpreted as real musical evidence.",
        }
    else:
        raise ValueError(f"Unknown dataset key for linear regression: {dataset_key!r}")

    numeric_cols = get_valid_numeric_columns(df)
    # Order standard 65 Librosa feature names first when present for ergonomic selectors
    priority_order = [c for c in FEATURE_NAMES if c in numeric_cols]
    remaining = [c for c in numeric_cols if c not in set(priority_order)]
    ordered_numeric = priority_order + remaining

    splits = (
        sorted(df["split"].dropna().astype(str).unique().tolist())
        if "split" in df.columns
        else []
    )
    fcol = meta_info["filter_col"]
    cat_vals = (
        sorted(df[fcol].dropna().astype(str).unique().tolist())
        if fcol and fcol in df.columns
        else []
    )

    return {
        "df": df,
        "numeric_columns": ordered_numeric,
        "suggested_pairs": get_suggested_pairs_for_columns(ordered_numeric),
        "unit_map": unit_map,
        "split_options": splits,
        "category_col": fcol,
        "category_options": cat_vals,
        "provenance": meta_info,
    }


def apply_regression_filters(
    df: pd.DataFrame,
    *,
    split_val: str = "ALL",
    category_col: str | None = None,
    category_val: str = "ALL",
) -> pd.DataFrame:
    """Filter DataFrame cleanly without mutating the source dataset."""
    out = df
    if split_val != "ALL" and "split" in out.columns:
        out = out[out["split"].astype(str) == str(split_val)]
    if category_col and category_val != "ALL" and category_col in out.columns:
        out = out[out[category_col].astype(str) == str(category_val)]
    return out.copy()
