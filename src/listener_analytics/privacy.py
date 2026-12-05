"""Kiểm soát quyền riêng tư (Privacy by Design), phát hiện PII và cơ chế rút lại dữ liệu người tham gia."""

from __future__ import annotations

import re
from typing import Iterable

import pandas as pd

FORBIDDEN_PII_COLUMNS: frozenset[str] = frozenset(
    {
        "name",
        "full_name",
        "first_name",
        "last_name",
        "ho_ten",
        "email",
        "e_mail",
        "email_address",
        "phone",
        "phone_number",
        "mobile",
        "so_dien_thoai",
        "address",
        "home_address",
        "street_address",
        "dia_chi",
        "ip_address",
        "mac_address",
        "device_id",
        "ssn",
        "citizen_id",
        "national_id",
        "cccd",
        "cmnd",
        "user_handle",
        "account_name",
        "password",
        "spotify_user_id",
        "spotify_token",
        "spotify_audio_features",
        "mental_health_diagnosis",
        "psychiatric_note",
    }
)

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){8,10}(?!\d)")

SURVEY_PRIVACY_NOTICE: str = (
    "**Thông báo Quyền riêng tư & Đồng thuận Tự nguyện (Privacy by Design):**\n"
    "1. **Mục đích sử dụng:** Chỉ tổng hợp xu hướng sở thích âm nhạc, thói quen khung giờ và ngữ cảnh nghe nhạc ở mức ẩn danh.\n"
    "2. **Thu thập tối thiểu & Tự nguyện:** Không thu thập họ tên, email, số điện thoại, địa chỉ, tài khoản bên ngoài hay thông tin nhận dạng nhạy cảm. "
    "Không bắt buộc trả lời toàn bộ trường thông tin ngoài mã ẩn danh, ngày khảo sát và xác nhận đồng thuận.\n"
    "3. **Không chẩn đoán tâm lý & Không Spotify:** Tâm trạng tự báo cáo là thông tin chủ quan; hệ thống không suy luận danh tính, sức khỏe tâm thần hay trích xuất lịch sử tài khoản ngoài.\n"
    "4. **Quyền rút lại dữ liệu:** Người tham gia có quyền yêu cầu xóa toàn bộ bản ghi theo `anonymous_listener_id` bất kỳ lúc nào."
)


def check_no_pii_or_spotify_leak(df: pd.DataFrame, columns_to_scan: Iterable[str] | None = None) -> list[str]:
    """Kiểm tra DataFrame không chứa cột định danh nhạy cảm (PII), email/SĐT thô hoặc trường Spotify."""
    issues: list[str] = []
    lowered = {str(c).strip().lower(): str(c) for c in df.columns}
    for low_col, orig_col in sorted(lowered.items()):
        if low_col in FORBIDDEN_PII_COLUMNS:
            issues.append(f"Phát hiện cột bị cấm theo nguyên tắc Privacy/No-Spotify: {orig_col!r}")
        elif "spotify" in low_col:
            issues.append(f"Phát hiện cột Spotify bị cấm: {orig_col!r}")

    scan_cols = list(columns_to_scan) if columns_to_scan is not None else [
        c for c in df.columns if df[c].dtype == object or str(df[c].dtype) in {"string", "str"}
    ]
    for col in scan_cols:
        if col not in df.columns:
            continue
        series = df[col].dropna().astype(str)
        if series.empty:
            continue
        if series.str.contains(_EMAIL_RE, regex=True).any():
            issues.append(f"Cột {col!r} chứa chuỗi dạng địa chỉ email (vi phạm ẩn danh).")
        if col != "survey_date" and col != "listening_timestamp" and series.str.contains(_PHONE_RE, regex=True).any():
            issues.append(f"Cột {col!r} chứa chuỗi dạng số điện thoại (vi phạm ẩn danh).")
    return issues


def delete_listener_records_by_id(
    survey_df: pd.DataFrame,
    sessions_df: pd.DataFrame,
    anonymous_listener_id: str,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int | str]]:
    """Xóa toàn bộ bản ghi khảo sát và phiên nghe gắn với `anonymous_listener_id` khi có yêu cầu rút dữ liệu."""
    target_id = str(anonymous_listener_id).strip()
    if not target_id:
        raise ValueError("Mã anonymous_listener_id không được để trống.")

    rem_survey = 0
    out_survey = survey_df.copy()
    if not out_survey.empty and "anonymous_listener_id" in out_survey.columns:
        mask = out_survey["anonymous_listener_id"].astype(str) == target_id
        rem_survey = int(mask.sum())
        out_survey = out_survey.loc[~mask].reset_index(drop=True)

    rem_sessions = 0
    out_sessions = sessions_df.copy()
    if not out_sessions.empty and "anonymous_listener_id" in out_sessions.columns:
        mask_s = out_sessions["anonymous_listener_id"].astype(str) == target_id
        rem_sessions = int(mask_s.sum())
        out_sessions = out_sessions.loc[~mask_s].reset_index(drop=True)

    receipt = {
        "anonymous_listener_id": target_id,
        "deleted_survey_records": rem_survey,
        "deleted_session_records": rem_sessions,
        "status": "DELETED" if (rem_survey + rem_sessions) > 0 else "NOT_FOUND",
    }
    return out_survey, out_sessions, receipt
