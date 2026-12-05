"""Định nghĩa lược đồ (Schema) và bộ kiểm định dữ liệu khảo sát tự nguyện / phiên nghe ẩn danh."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.listener_analytics.privacy import check_no_pii_or_spotify_leak

VOLUNTARY_SURVEY_SCHEMA: dict[str, dict[str, Any]] = {
    "anonymous_listener_id": {"type": "string", "required": True, "description": "Mã người nghe ẩn danh ngẫu nhiên (không định danh cá nhân)"},
    "survey_date": {"type": "date (YYYY-MM-DD)", "required": True, "description": "Ngày tham gia khảo sát"},
    "preferred_genres": {"type": "string (phân tách bởi |)", "required": False, "description": "Các thể loại nhạc ưa thích tự chọn"},
    "listening_frequency": {"type": "category", "required": False, "description": "Tần suất nghe nhạc (ví dụ: Hàng ngày, Vài lần/tuần)"},
    "average_listening_duration": {"type": "float (phút/ngày)", "required": False, "description": "Thời lượng nghe trung bình tự báo cáo (phút)"},
    "preferred_listening_period": {"type": "category", "required": False, "description": "Khung giờ thường nghe (Sáng/Chiều/Tối/Đêm)"},
    "listening_context": {"type": "category", "required": False, "description": "Hoàn cảnh nghe (Học tập, Thư giãn, Di chuyển, Thể thao)"},
    "self_reported_mood": {"type": "category", "required": False, "description": "Tâm trạng tự báo cáo (chủ quan, không chẩn đoán y tế)"},
    "participant_group": {"type": "category", "required": False, "description": "Nhóm tham gia khảo sát ẩn danh phục vụ đối chiếu tổng hợp"},
    "consent_given": {"type": "bool", "required": True, "description": "Xác nhận đồng thuận tham gia tự nguyện"},
}

LISTENING_SESSION_SCHEMA: dict[str, dict[str, Any]] = {
    "anonymous_listener_id": {"type": "string", "required": True, "description": "Mã người nghe ẩn danh ngẫu nhiên"},
    "track_id": {"type": "string", "required": True, "description": "Mã bản nhạc tham chiếu"},
    "listening_timestamp": {"type": "datetime (ISO-8601)", "required": True, "description": "Dấu thời gian phiên nghe hợp lệ"},
    "listening_duration_seconds": {"type": "float (giây)", "required": True, "description": "Thời lượng nghe của phiên (>= 0 giây)"},
    "completion_ratio": {"type": "float ([0.0, 1.0])", "required": False, "description": "Tỷ lệ nghe hết bản nhạc từ 0.0 đến 1.0"},
    "context_category": {"type": "category", "required": False, "description": "Ngữ cảnh phiên nghe tự nguyện"},
}

SURVEY_REQUIRED_COLS = ("anonymous_listener_id", "survey_date", "consent_given")
SESSION_REQUIRED_COLS = ("anonymous_listener_id", "track_id", "listening_timestamp", "listening_duration_seconds")


def _coerce_strict_consent_bool(series: pd.Series) -> pd.Series:
    """Chuyển đổi nghiêm ngặt consent_given sang bool: từ chối chuỗi 'False', '0', 'no', '' và NaN."""
    true_tokens = {"true", "1", "yes", "y", "co", "có"}
    out: list[bool] = []
    for val in series:
        if pd.isna(val):
            out.append(False)
        elif isinstance(val, bool):
            out.append(val)
        elif isinstance(val, (int, float)):
            out.append(bool(val == 1))
        else:
            out.append(str(val).strip().lower() in true_tokens)
    return pd.Series(out, index=series.index, dtype=bool)


@dataclass(frozen=True)
class ListenerDataValidationResult:
    """Kết quả kiểm định schema, giá trị thiếu, trùng lặp, dấu thời gian và quyền riêng tư."""

    valid: bool
    record_count: int
    duplicate_count: int
    invalid_timestamp_count: int
    missing_optional_counts: dict[str, int]
    privacy_issues: tuple[str, ...]
    errors: tuple[str, ...]


def validate_survey_dataframe(df: pd.DataFrame) -> ListenerDataValidationResult:
    """Kiểm định DataFrame khảo sát tự nguyện (cho phép bỏ trống trường tùy chọn, bắt buộc ẩn danh & đồng thuận)."""
    errors: list[str] = []
    privacy_issues = tuple(check_no_pii_or_spotify_leak(df))
    if privacy_issues:
        errors.extend(privacy_issues)

    missing_req = [c for c in SURVEY_REQUIRED_COLS if c not in df.columns]
    if missing_req:
        errors.append(f"Thiếu cột bắt buộc của khảo sát: {missing_req}")
        return ListenerDataValidationResult(
            valid=False,
            record_count=len(df),
            duplicate_count=0,
            invalid_timestamp_count=0,
            missing_optional_counts={},
            privacy_issues=privacy_issues,
            errors=tuple(errors),
        )

    if df.empty:
        return ListenerDataValidationResult(
            valid=len(errors) == 0,
            record_count=0,
            duplicate_count=0,
            invalid_timestamp_count=0,
            missing_optional_counts={},
            privacy_issues=privacy_issues,
            errors=tuple(errors),
        )

    if df["anonymous_listener_id"].isna().any() or (df["anonymous_listener_id"].astype(str).str.strip() == "").any():
        errors.append("Tồn tại bản ghi thiếu anonymous_listener_id.")

    parsed_dates = pd.to_datetime(df["survey_date"], errors="coerce")
    invalid_ts = int(parsed_dates.isna().sum())
    if invalid_ts > 0:
        errors.append(f"Có {invalid_ts} bản ghi survey_date không đúng định dạng ngày hợp lệ.")

    consent_vals = _coerce_strict_consent_bool(df["consent_given"])
    non_consent = int((~consent_vals).sum())
    if non_consent > 0:
        errors.append(f"Có {non_consent} bản ghi chưa xác nhận đồng thuận (consent_given=False).")

    if "average_listening_duration" in df.columns:
        dur = pd.to_numeric(df["average_listening_duration"], errors="coerce").dropna()
        if ((dur < 0) | (dur > 1440)).any():
            errors.append("Thời lượng nghe trung bình hàng ngày phải nằm trong khoảng [0, 1440] phút.")

    dup_cnt = int(df.duplicated(subset=["anonymous_listener_id", "survey_date"]).sum())
    if dup_cnt > 0:
        errors.append(f"Phát hiện {dup_cnt} bản ghi khảo sát trùng (anonymous_listener_id, survey_date).")

    optional_cols = [c for c in VOLUNTARY_SURVEY_SCHEMA if c not in SURVEY_REQUIRED_COLS and c in df.columns]
    missing_opt = {c: int(df[c].isna().sum() + (df[c].astype(str).str.strip() == "").sum()) for c in optional_cols}

    return ListenerDataValidationResult(
        valid=len(errors) == 0,
        record_count=len(df),
        duplicate_count=dup_cnt,
        invalid_timestamp_count=invalid_ts,
        missing_optional_counts=missing_opt,
        privacy_issues=privacy_issues,
        errors=tuple(errors),
    )


def validate_session_dataframe(df: pd.DataFrame) -> ListenerDataValidationResult:
    """Kiểm định schema, dấu thời gian, tỷ lệ hoàn thành và trùng lặp của phiên nghe ẩn danh."""
    errors: list[str] = []
    privacy_issues = tuple(check_no_pii_or_spotify_leak(df))
    if privacy_issues:
        errors.extend(privacy_issues)

    missing_req = [c for c in SESSION_REQUIRED_COLS if c not in df.columns]
    if missing_req:
        errors.append(f"Thiếu cột bắt buộc của phiên nghe: {missing_req}")
        return ListenerDataValidationResult(
            valid=False,
            record_count=len(df),
            duplicate_count=0,
            invalid_timestamp_count=0,
            missing_optional_counts={},
            privacy_issues=privacy_issues,
            errors=tuple(errors),
        )

    if df.empty:
        return ListenerDataValidationResult(
            valid=len(errors) == 0,
            record_count=0,
            duplicate_count=0,
            invalid_timestamp_count=0,
            missing_optional_counts={},
            privacy_issues=privacy_issues,
            errors=tuple(errors),
        )

    parsed_ts = pd.to_datetime(df["listening_timestamp"], errors="coerce")
    invalid_ts = int(parsed_ts.isna().sum())
    if invalid_ts > 0:
        errors.append(f"Có {invalid_ts} phiên nghe có listening_timestamp không hợp lệ.")

    durs = pd.to_numeric(df["listening_duration_seconds"], errors="coerce")
    if durs.isna().any() or (durs < 0).any() or (durs > 86400).any():
        errors.append("listening_duration_seconds phải là số hợp lệ trong khoảng [0, 86400] giây.")

    if "completion_ratio" in df.columns:
        comp = pd.to_numeric(df["completion_ratio"], errors="coerce").dropna()
        if ((comp < 0.0) | (comp > 1.0)).any():
            errors.append("completion_ratio phải nằm trong khoảng [0.0, 1.0].")

    dup_cnt = int(df.duplicated(subset=["anonymous_listener_id", "track_id", "listening_timestamp"]).sum())
    if dup_cnt > 0:
        errors.append(f"Phát hiện {dup_cnt} phiên nghe trùng lặp (anonymous_listener_id, track_id, listening_timestamp).")

    optional_cols = [c for c in LISTENING_SESSION_SCHEMA if c not in SESSION_REQUIRED_COLS and c in df.columns]
    missing_opt = {c: int(df[c].isna().sum()) for c in optional_cols}

    return ListenerDataValidationResult(
        valid=len(errors) == 0,
        record_count=len(df),
        duplicate_count=dup_cnt,
        invalid_timestamp_count=invalid_ts,
        missing_optional_counts=missing_opt,
        privacy_issues=privacy_issues,
        errors=tuple(errors),
    )
