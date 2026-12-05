"""Backend services for Streamlit dashboard, upload analyzer, and provenance exports."""

from __future__ import annotations

import csv
import json
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from src.config import (
    EXPORTS_DIR,
    MANIFESTS_DIR,
    PROJECT_ROOT,
    RAW_METADATA_DIR,
    SPLITS_DIR,
    TABLES_DIR,
    PlatformStatus,
    inspect_platform_status,
)
from src.feature_extraction.extractor import extract_features_from_file, get_feature_catalog_df
from src.ingestion.licenses import parse_audio_licenses
from src.preprocessing.dataset_builder import load_metadata_catalog, load_or_create_synthetic_demo
from src.reporting.generator import build_provenance_record
from src.observability.safe_logging import log_safe_exception

ALLOWED_UPLOAD_EXTENSIONS = {".wav", ".mp3", ".flac", ".ogg"}
MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB
MAX_UPLOAD_FILENAME_CHARS = 255


def get_status_snapshot() -> PlatformStatus:
    """Return current verified operational status."""
    return inspect_platform_status()


def get_verified_overview_metrics() -> dict[str, Any]:
    """Compute real overview metrics from verified metadata and manifests."""
    st = inspect_platform_status()
    df = load_metadata_catalog()
    split_counts = df["split"].value_counts().to_dict()
    return {
        "status": st,
        "total_metadata_tracks": len(df),
        "total_artists": int(df["artist_id"].nunique()),
        "genre_tag_count": int(df["genre_tags"].loc[df["genre_tags"] != ""].str.split("|").explode().nunique()),
        "instrument_tag_count": int(df["instrument_tags"].loc[df["instrument_tags"] != ""].str.split("|").explode().nunique()),
        "mood_tag_count": int(df["mood_theme_tags"].loc[df["mood_theme_tags"] != ""].str.split("|").explode().nunique()),
        "license_entries_total": st.license_entries_count,
        "eligible_license_count": st.license_eligible_count,
        "pilot_candidates_count": st.pilot_candidates_count,
        "locally_available_audio": st.local_audio_files_count,
        "successfully_decoded_audio": 0 if st.audio_status != "VERIFIED" else st.local_audio_files_count,
        "split_counts": split_counts,
        "multi_label_genre_tracks": int((df["n_genre_tags"] >= 2).sum()),
        "genre_tagged_tracks": int((df["n_genre_tags"] >= 1).sum()),
    }


def get_split_audit_dict() -> dict[str, Any]:
    """Load split_audit.json if present."""
    p = SPLITS_DIR / "split_audit.json"
    if not p.is_file():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def get_license_summary_dict() -> dict[str, int]:
    """Read real license counts from audio_licenses.csv, raw txt, or verified summary CSV."""
    lic_csv = MANIFESTS_DIR / "audio_licenses.csv"
    if lic_csv.is_file():
        s = pd.read_csv(lic_csv, usecols=["license_category"])["license_category"].value_counts().to_dict()
        return {str(k): int(v) for k, v in s.items()}
    lic_txt = RAW_METADATA_DIR / "audio_licenses.txt"
    if lic_txt.is_file():
        _, summary = parse_audio_licenses(lic_txt)
        return summary["category_counts"]
    verified_csv = TABLES_DIR / "verified_license_distribution.csv"
    if verified_csv.is_file():
        df_lic = pd.read_csv(verified_csv)
        return {str(r["license_category"]): int(r["track_count"]) for _, r in df_lic.iterrows()}
    cat_df = load_metadata_catalog()
    if not cat_df.empty and "license_category" in cat_df.columns:
        return {str(k): int(v) for k, v in cat_df["license_category"].value_counts().to_dict().items()}
    return {}


def filter_metadata_catalog(
    df: pd.DataFrame,
    genre: str = "ALL",
    artist_query: str = "",
    license_filter: str = "ALL",
    split_filter: str = "ALL",
    tag_category: str = "ALL",
) -> pd.DataFrame:
    """Apply UI filters on verified MTG-Jamendo metadata catalog."""
    out = df
    if split_filter != "ALL":
        out = out[out["split"] == split_filter]
    if license_filter == "ELIGIBLE_ONLY":
        out = out[out["eligibility_decision"] == "ELIGIBLE"]
    elif license_filter != "ALL":
        out = out[out["license_category"] == license_filter]
    if genre != "ALL":
        # Treat catalog tags as literal tokens, never as user-controlled regular expressions.
        out = out[out["genre_tags"].fillna("").map(lambda value: genre in value.split("|"))]
    if tag_category == "genre":
        out = out[out["n_genre_tags"] > 0]
    elif tag_category == "instrument":
        out = out[out["n_instrument_tags"] > 0]
    elif tag_category == "mood/theme":
        out = out[out["n_mood_theme_tags"] > 0]
    if artist_query.strip():
        q = artist_query.strip()
        if len(q) > 128:
            raise ValueError("Search query must not exceed 128 characters.")
        mask = (
            out["artist_id"].str.contains(q, case=False, regex=False, na=False)
            | out["artist_name"].str.contains(q, case=False, regex=False, na=False)
            | out["track_title"].str.contains(q, case=False, regex=False, na=False)
        )
        out = out[mask]
    return out


def paginate_dataframe(df: pd.DataFrame, page: int, page_size: int = 50) -> tuple[pd.DataFrame, int]:
    """Return requested page slice and total page count."""
    total_pages = max(1, (len(df) + page_size - 1) // page_size)
    safe_page = max(1, min(page, total_pages))
    start = (safe_page - 1) * page_size
    return df.iloc[start : start + page_size], total_pages


def get_feature_dataset_for_page(use_synthetic_preview: bool = False) -> tuple[pd.DataFrame | None, bool, str]:
    """Return real extracted feature table if verified, or labeled synthetic fixture if requested."""
    st = inspect_platform_status()
    real_parquet = PROJECT_ROOT / "data" / "processed" / "music_features.parquet"
    if st.audio_status == "VERIFIED" and real_parquet.is_file():
        return pd.read_parquet(real_parquet), False, "MTG_JAMENDO_VERIFIED_PILOT"
    if use_synthetic_preview:
        return load_or_create_synthetic_demo(), True, "SYNTHETIC DATA — FOR UI/TESTING ONLY"
    return None, False, "BLOCKED_NO_REAL_AUDIO"


def analyze_uploaded_audio_bytes(file_bytes: bytes, filename: str) -> dict[str, Any]:
    """Validate and extract Librosa signal descriptors ephemerally from uploaded audio bytes."""
    if not isinstance(filename, str) or not filename or len(filename) > MAX_UPLOAD_FILENAME_CHARS:
        raise ValueError("Invalid audio filename.")
    normalized_name = filename.replace("\\", "/").rsplit("/", 1)[-1]
    if not normalized_name or any(ord(char) < 32 or ord(char) == 127 for char in normalized_name):
        raise ValueError("Invalid audio filename.")
    ext = Path(normalized_name).suffix.lower()
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        raise ValueError(f"Unsupported audio format {ext!r}. Allowed: {sorted(ALLOWED_UPLOAD_EXTENSIONS)}")
    if not isinstance(file_bytes, (bytes, bytearray, memoryview)):
        raise ValueError("Uploaded audio must be provided as bytes.")
    if not file_bytes:
        raise ValueError("Uploaded file is empty (0 bytes).")
    if len(file_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError(f"Uploaded file exceeds 50 MB limit ({len(file_bytes):,} bytes).")

    st = inspect_platform_status()
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
            # Capture the path before writing so a partial-write failure is still cleaned up.
            tmp_path = Path(tmp.name)
            tmp.write(file_bytes)
        extracted = extract_features_from_file(tmp_path)
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError as cleanup_error:
                # A cleanup failure must never hide the original extraction error.
                log_safe_exception("audio_temp_cleanup_failed", cleanup_error)

    return {
        "filename": normalized_name,
        "validation": extracted["validation"],
        "waveform": extracted["waveform"],
        "sample_rate_hz": extracted["sample_rate_hz"],
        "features": extracted["features"],
        "feature_catalog": get_feature_catalog_df(),
        "classification_available": st.trained_model_available,
        "classification_notice": (
            "MÔ HÌNH PHÂN LOẠI CHƯA KHẢ DỤNG — Quá trình huấn luyện trên audio MTG-Jamendo thật đang bị chặn."
            if not st.trained_model_available
            else "Đã có mô hình phân loại xác minh"
        ),
    }


def export_table_with_provenance(
    df: pd.DataFrame,
    export_stem: str,
    data_status: str,
    source_dataset: str,
) -> tuple[bytes, dict[str, Any], Path, Path]:
    """Write CSV + provenance JSON sidecar under outputs/exports/ and return download bytes."""
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    prov = build_provenance_record(
        artifact_name=f"{export_stem}.csv",
        data_status=data_status,
        source_dataset=source_dataset,
        config_snapshot={"row_count": len(df), "columns": list(df.columns)},
    )

    target_dir = EXPORTS_DIR
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        csv_path = target_dir / f"{export_stem}.csv"
        prov_path = target_dir / f"{export_stem}_provenance.json"
        csv_path.write_bytes(csv_bytes)
        prov_path.write_text(json.dumps(prov, indent=2), encoding="utf-8")
    except OSError:
        target_dir = Path(tempfile.gettempdir()) / "musicscope_exports"
        target_dir.mkdir(parents=True, exist_ok=True)
        csv_path = target_dir / f"{export_stem}.csv"
        prov_path = target_dir / f"{export_stem}_provenance.json"
        csv_path.write_bytes(csv_bytes)
        prov_path.write_text(json.dumps(prov, indent=2), encoding="utf-8")

    return csv_bytes, prov, csv_path, prov_path


def build_ephemeral_audio_export(
    df: pd.DataFrame,
    data_status: str,
) -> tuple[bytes, dict[str, Any]]:
    """Build downloadable audio features and provenance in memory without persisting upload-derived data."""
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    provenance = build_provenance_record(
        artifact_name="ephemeral_audio_features.csv",
        data_status=data_status,
        source_dataset="USER_UPLOADED_AUDIO_EPHEMERAL",
        config_snapshot={"row_count": len(df), "columns": list(df.columns)},
    )
    return csv_bytes, provenance
