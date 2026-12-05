"""Deterministic application health checks with safe, path-free diagnostics."""

from __future__ import annotations

from typing import Any

from src.config import inspect_platform_status


def build_health_report() -> dict[str, Any]:
    """Return operational readiness without exposing local paths or exception messages.

    Metadata is the minimum capability for the research dashboard. Audio decoding and
    trained-model inference are downstream capabilities and may be unavailable while
    metadata exploration and explicitly labelled synthetic previews remain usable.
    """
    try:
        platform = inspect_platform_status()
    except Exception as error:  # Defensive boundary for the UI health panel.
        return {
            "overall": "UNAVAILABLE",
            "checks": [
                {
                    "component": "platform_status",
                    "status": "ERROR",
                    "detail": f"Không thể đọc trạng thái nền tảng ({type(error).__name__}).",
                }
            ],
            "data_mode": "UNKNOWN",
            "model_trained": False,
            "summary": "Không thể xác định mức độ sẵn sàng của ứng dụng.",
        }

    metadata_ok = bool(platform.metadata_available)
    audio_ok = platform.audio_status == "VERIFIED"
    model_ok = bool(platform.trained_model_available) and audio_ok

    checks = [
        {
            "component": "verified_metadata",
            "status": "PASS" if metadata_ok else "UNAVAILABLE",
            "detail": (
                f"Siêu dữ liệu đã xác minh: {platform.metadata_tracks_count:,} bản nhạc."
                if metadata_ok
                else "Không tìm thấy nguồn siêu dữ liệu đã xác minh."
            ),
        },
        {
            "component": "real_audio_pipeline",
            "status": "PASS" if audio_ok else "BLOCKED",
            "detail": (
                f"Audio cục bộ đã xác minh: {platform.local_audio_files_count} tệp."
                if audio_ok
                else "Audio MTG-Jamendo thật chưa sẵn sàng; không chạy phân tích trên dữ liệu giả."
            ),
        },
        {
            "component": "trained_model",
            "status": "PASS" if model_ok else "NOT_TRAINED",
            "detail": (
                "Có mô hình đã huấn luyện và audio đã xác minh."
                if model_ok
                else "Chưa có mô hình được xác minh; chức năng suy luận ML bị tắt."
            ),
        },
        {
            "component": "spotify_integration",
            "status": "DISABLED",
            "detail": "Tích hợp Spotify không được bật trong cấu hình hiện tại.",
        },
    ]

    if not metadata_ok:
        overall = "UNAVAILABLE"
        summary = "Chức năng khám phá dữ liệu bị hạn chế vì thiếu siêu dữ liệu đã xác minh."
    elif not audio_ok or not model_ok:
        overall = "DEGRADED"
        summary = "Dashboard siêu dữ liệu vẫn khả dụng; pipeline audio và/hoặc ML đang bị chặn."
    else:
        overall = "HEALTHY"
        summary = "Các thành phần dữ liệu, audio và mô hình đã vượt qua kiểm tra sẵn sàng."

    return {
        "overall": overall,
        "checks": checks,
        "data_mode": "REAL_METADATA_ONLY",
        "model_trained": model_ok,
        "summary": summary,
    }
