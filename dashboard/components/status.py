"""Centralized UI status banners, sanitized user error panels, empty states, and provenance views."""

from __future__ import annotations

import hashlib
import html
import json
import logging
import re
from typing import Any

import pandas as pd
import streamlit as st

from src.i18n.vi import COMMON, STATUS_TEXT, get_ui_status_meta
from src.services.analytics_service import get_status_snapshot

_LOGGER = logging.getLogger("musicscope.ui")

_PATH_RE = re.compile(r"(?:[A-Za-z]:\\[^\s'\")\]>]+|/(?:home|Users|tmp|var|opt|app|mnt)/[^\s'\")\]>]+)")
_SECRET_RE = re.compile(r"(?:AIza[0-9A-Za-z\-_]{10,}|sk-[0-9A-Za-z\-_]{10,}|ghp_[0-9A-Za-z]{10,}|hf_[0-9A-Za-z]{10,}|Bearer\s+[0-9A-Za-z\-_.]+)")

_LEVEL_STYLES: dict[str, tuple[str, str, str]] = {
    "success": ("#10B981", "rgba(16, 185, 129, 0.10)", "ms-pill-ok"),
    "poc": ("#22D3EE", "rgba(34, 211, 238, 0.10)", "ms-pill-info"),
    "info": ("#38BDF8", "rgba(56, 189, 248, 0.08)", "ms-pill-info"),
    "warning": ("#F59E0B", "rgba(245, 158, 11, 0.10)", "ms-pill-warn"),
    "error": ("#EF4444", "rgba(239, 68, 68, 0.10)", "ms-pill-block"),
}


def sanitize_user_message(raw_message: Any, *, preserve_dependency_hint: bool = False) -> str:
    """Strip internal filesystem paths, stack headers, and secret tokens from any message shown in the UI."""
    text = str(raw_message or "").strip()
    if not text:
        return ""
    if "Traceback (most recent call last)" in text:
        text = text.split("Traceback (most recent call last)")[0].strip()
    text = _PATH_RE.sub("[internal-path]", text)
    text = _SECRET_RE.sub("[redacted-credential]", text)
    text = re.sub(r"\s+", " ", text).strip()
    if preserve_dependency_hint and "Missing feature extractor dependency" in text:
        return text[:220]
    return text[:260]


def make_error_id(context_tag: str, message: str) -> str:
    """Generate a compact traceable support identifier without exposing internals."""
    digest = hashlib.sha256(f"{context_tag}:{message}".encode("utf-8", errors="ignore")).hexdigest()[:8].upper()
    return f"MS-{digest}"


def render_global_status_banner() -> None:
    """Render standardized Dark-Navy governance status bar across every MusicScope AI route."""
    st_info = get_status_snapshot()
    meta_cls = "ms-pill-ok" if st_info.metadata_available else "ms-pill-block"
    meta_label = get_ui_status_meta("AVAILABLE" if st_info.metadata_available else "NOT_AVAILABLE", "vi")["label"]
    meta_txt = f"{meta_label} · {STATUS_TEXT['METADATA_VERIFIED'] if st_info.metadata_available else STATUS_TEXT['METADATA_MISSING']}"

    aud_cls = "ms-pill-ok" if st_info.audio_status == "VERIFIED" else "ms-pill-warn"
    aud_label = get_ui_status_meta("AVAILABLE" if st_info.audio_status == "VERIFIED" else "AUDIO_MISSING", "vi")["label"]
    aud_txt = f"{aud_label} · Audio MTG-Jamendo"

    ml_cls = "ms-pill-ok" if st_info.ml_experiments_status == "VERIFIED" else "ms-pill-info"
    ml_label = get_ui_status_meta("AVAILABLE" if st_info.ml_experiments_status == "VERIFIED" else "NOT_TRAINED", "vi")["label"]
    ml_txt = f"{ml_label} · Mô hình đa nhãn sản xuất"

    sp_txt = f"Đã khóa · {STATUS_TEXT['SPOTIFY_PROHIBITED']}"

    html_banner = f"""
    <div class="ms-banner" role="status" aria-label="Trạng thái dữ liệu và mô hình">
        <span><strong>{html.escape(COMMON['banner_dataset'])}:</strong> <span class="ms-pill {meta_cls}">{html.escape(meta_txt)}</span></span>
        <span><strong>{html.escape(COMMON['banner_audio'])}:</strong> <span class="ms-pill {aud_cls}">{html.escape(aud_txt)}</span></span>
        <span><strong>{html.escape(COMMON['banner_ml'])}:</strong> <span class="ms-pill {ml_cls}">{html.escape(ml_txt)}</span></span>
        <span><strong>{html.escape(COMMON['banner_spotify'])}:</strong> <span class="ms-pill ms-pill-info">{html.escape(sp_txt)}</span></span>
    </div>
    """
    st.markdown(html_banner, unsafe_allow_html=True)


def render_synthetic_warning_banner(extra_origin: str | None = None) -> None:
    """Render prominent synthetic-data warning banner whenever isolated demo data is enabled."""
    text = f"{extra_origin} · {STATUS_TEXT['SYNTHETIC_BANNER']}" if extra_origin else STATUS_TEXT["SYNTHETIC_BANNER"]
    st.markdown(
        f'<div class="ms-synth-banner" role="alert">⚠️ {html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Render standardized Dark-Navy page hero header and governance ribbon."""
    st.markdown(
        f'<div class="ms-hero"><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>',
        unsafe_allow_html=True,
    )
    render_global_status_banner()


def render_status_panel(
    status_code: str,
    title: str,
    detail: str,
    *,
    lang: str = "vi",
    technical_badge: str | None = None,
) -> None:
    """Render structured Dark-Navy status panel mapping internal codes cleanly to human labels."""
    meta = get_ui_status_meta(status_code, lang=lang)
    border, bg, pill_cls = _LEVEL_STYLES.get(meta["level"], _LEVEL_STYLES["info"])
    badge_text = f"{meta['label']}" if not technical_badge else f"{meta['label']} ({technical_badge})"
    html_card = f"""
    <div style="background:{bg}; border:1px solid {border}; border-left:4px solid {border}; border-radius:10px; padding:0.9rem 1.05rem; margin:0.65rem 0;">
        <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:0.5rem; margin-bottom:0.35rem;">
            <strong style="color:#F8FAFC; font-size:0.98rem;">{html.escape(title)}</strong>
            <span class="ms-pill {pill_cls}">{html.escape(badge_text)}</span>
        </div>
        <div style="color:#E2E8F0; font-size:0.90rem; line-height:1.5;">{html.escape(detail)}</div>
    </div>
    """
    st.markdown(html_card, unsafe_allow_html=True)


def render_empty_state(
    title: str,
    detail: str,
    *,
    action_hint: str | None = None,
    lang: str = "vi",
) -> None:
    """Render structured empty or unconfigured selection state without harsh error styling."""
    hint = action_hint or (
        "Điều chỉnh bộ lọc hoặc chọn đủ biến hợp lệ ở bảng điều khiển bên trái."
        if lang == "vi"
        else "Adjust the filters or select valid inputs in the control panel."
    )
    html_empty = f"""
    <div style="background:rgba(15, 23, 42, 0.72); border:1px dashed #334155; border-radius:10px; padding:1rem 1.15rem; margin:0.75rem 0;">
        <div style="font-weight:700; color:#38BDF8; font-size:0.96rem; margin-bottom:0.25rem;">ℹ️ {html.escape(title)}</div>
        <div style="color:#E2E8F0; font-size:0.90rem; margin-bottom:0.3rem;">{html.escape(detail)}</div>
        <div style="color:#94A3B8; font-size:0.84rem;">{html.escape(hint)}</div>
    </div>
    """
    st.markdown(html_empty, unsafe_allow_html=True)


def render_user_error(
    title: str,
    user_message: str,
    exc: BaseException | None = None,
    *,
    recovery_steps: list[str] | None = None,
    lang: str = "vi",
    context_tag: str = "ui",
    preserve_dependency_hint: bool = False,
    use_alert_box: bool = True,
) -> str:
    """Log technical traceback server-side and render sanitized human-readable error box with support ID."""
    raw_exc_str = str(exc) if exc is not None else ""
    if exc is not None:
        _LOGGER.exception("[%s] %s: %s", context_tag, title, raw_exc_str)
    else:
        _LOGGER.warning("[%s] %s: %s", context_tag, title, user_message)

    err_id = make_error_id(context_tag, f"{title}:{raw_exc_str or user_message}")
    safe_msg = sanitize_user_message(user_message, preserve_dependency_hint=preserve_dependency_hint)
    safe_diag = sanitize_user_message(raw_exc_str, preserve_dependency_hint=preserve_dependency_hint) if preserve_dependency_hint and raw_exc_str else ""

    lines: list[str] = [f"**{title}** — {safe_msg}"]
    if safe_diag and safe_diag not in safe_msg:
        lines.append(f"Chi tiết chẩn đoán ({'Support ID' if lang == 'en' else 'Mã lỗi'}: `{err_id}`): {safe_diag}")
    else:
        lines.append(f"{'Support ID' if lang == 'en' else 'Mã tra cứu'}: `{err_id}`")

    if recovery_steps:
        step_hdr = "Next steps:" if lang == "en" else "Hướng dẫn xử lý:"
        lines.append(step_hdr + " " + " | ".join(sanitize_user_message(s) for s in recovery_steps))

    body = "\n\n".join(lines)
    if use_alert_box:
        st.error(body, icon="⚠️")
    else:
        render_status_panel("VALIDATION_FAILED", f"{title} (`{err_id}`)", safe_msg, lang=lang)
    return err_id


def render_scientific_metrics(
    title: str,
    rows: list[dict[str, Any]],
    *,
    caption: str | None = None,
) -> None:
    """Render structured scientific summary rows cleanly as a Dark-Navy table (never raw st.json)."""
    if title:
        st.markdown(f"**{title}**")
    if rows:
        df = pd.DataFrame(rows)
        st.dataframe(df, width="stretch", hide_index=True)
    if caption:
        st.caption(caption)


def _format_provenance_value(val: Any) -> str:
    if isinstance(val, bool):
        return "Có (True)" if val else "Không (False)"
    if isinstance(val, float):
        return f"{val:.6g}"
    if isinstance(val, (list, tuple)):
        if not val:
            return "Không có"
        return "; ".join(sanitize_user_message(v) for v in val[:6])
    if isinstance(val, dict):
        parts = [f"{k}: {sanitize_user_message(v)}" for k, v in list(val.items())[:8]]
        return " | ".join(parts) if parts else "Trống"
    s = sanitize_user_message(str(val))
    if len(s) == 64 and all(c in "0123456789abcdefABCDEF" for c in s):
        return f"{s[:16]}…{s[-8:]}"
    return s or "—"


def render_provenance_summary(
    title: str,
    provenance: dict[str, Any],
    *,
    lang: str = "vi",
    label_map: dict[str, str] | None = None,
    download_filename: str | None = None,
    download_key: str | None = None,
) -> None:
    """Display human-readable provenance summary card & table without raw st.json() dumps."""
    default_labels_vi = {
        "dataset_key": "Mã nguồn dữ liệu",
        "source_dataset": "Tập dữ liệu nguồn",
        "data_source": "Tập dữ liệu nguồn",
        "data_status": "Trạng thái dữ liệu",
        "source_pipeline": "Chuỗi xử lý dữ liệu",
        "is_synthetic": "Dữ liệu mô phỏng",
        "is_metadata_only": "Chỉ dùng siêu dữ liệu",
        "evaluation_mode": "Chế độ đánh giá",
        "random_state": "Seed tái lập",
        "random_seed": "Seed tái lập",
        "x_col": "Biến độc lập X",
        "y_col": "Biến phụ thuộc Y",
        "fit_n": "Số mẫu khớp (fit)",
        "eval_n": "Số mẫu đánh giá (eval)",
        "pearson_r": "Hệ số Pearson r",
        "pearson_p": "Giá trị p (Pearson)",
        "report_type": "Loại báo cáo",
        "report_version": "Phiên bản báo cáo",
        "execution_timestamp_utc": "Thời điểm tạo (UTC)",
        "dataset_version": "Phiên bản dữ liệu nguồn",
        "sample_size": "Quy mô mẫu",
        "analysis_method": "Phương pháp phân tích",
        "spotify_data_used": "Sử dụng dữ liệu Spotify",
        "pii_excluded": "Loại bỏ dữ liệu định danh cá nhân (PII)",
        "secrets_present": "Chứa bí mật / API key",
        "status": "Trạng thái kiểm định",
        "track_id": "Mã bản nhạc ẩn danh",
        "synthetic": "Đánh dấu mô phỏng",
        "dataset": "Nguồn dữ liệu",
        "records": "Số dòng đã xuất",
        "sha256": "Mã kiểm toàn vẹn SHA-256",
        "generated_at_utc": "Thời điểm xuất (UTC)",
    }
    labels = {**default_labels_vi, **(label_map or {})}

    status_raw = provenance.get("data_status") or provenance.get("status")
    st_meta = get_ui_status_meta(str(status_raw), lang=lang) if status_raw else None

    rows: list[dict[str, str]] = []
    field_hdr = "Hạng mục" if lang == "vi" else "Field"
    val_hdr = "Giá trị" if lang == "vi" else "Value"
    for k, v in provenance.items():
        if k in {"dataset_fingerprint_sha256", "software_versions", "analysis_configuration", "pairwise_checks"} and isinstance(v, dict):
            continue
        display_k = labels.get(k, str(k).replace("_", " ").title())
        if k == "data_status" and st_meta is not None:
            display_v = f"{st_meta['label']} ({v})"
        else:
            display_v = _format_provenance_value(v)
        rows.append({field_hdr: display_k, val_hdr: display_v})

    st.markdown(f"**{title}**")
    if st_meta is not None:
        render_status_panel(
            str(status_raw),
            title,
            st_meta["detail"],
            lang=lang,
            technical_badge=str(status_raw),
        )
    if rows:
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    # Render optional SHA-256 fingerprint or software version sub-tables cleanly
    fp_dict = provenance.get("dataset_fingerprint_sha256")
    if isinstance(fp_dict, dict) and fp_dict:
        fp_rows = [
            {
                "Tài nguyên" if lang == "vi" else "Artifact": str(fk),
                "Mã băm SHA-256" if lang == "vi" else "SHA-256 Digest": _format_provenance_value(fv),
            }
            for fk, fv in fp_dict.items()
        ]
        st.dataframe(pd.DataFrame(fp_rows), width="stretch", hide_index=True)

    if download_filename:
        json_payload = json.dumps(provenance, ensure_ascii=False, indent=2, default=str).encode("utf-8")
        st.download_button(
            "Tải hồ sơ kỹ thuật (JSON)" if lang == "vi" else "Download Technical Provenance (JSON)",
            data=json_payload,
            file_name=download_filename,
            mime="application/json",
            key=download_key or f"prov_dl_{abs(hash(download_filename)) % 100000}",
        )
