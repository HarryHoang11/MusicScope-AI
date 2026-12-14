"""Các thành phần giao diện Streamlit tiếng Việt cho tập dữ liệu dự phòng đã kiểm toán."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.metrics import render_kpi_card
from src.feature_extraction.extractor import FEATURE_NAMES
from src.i18n.vi import get_ui_status_meta
from src.services.backup_dataset_service import (
    CANONICAL_GTZAN_POC_MODEL,
    get_backup_benchmark_report,
    get_backup_feature_status_map,
    get_canonical_poc_model_status,
    get_dataset_status_bundle,
    get_ml_backend_availability,
    get_unified_canonical_governance_summary,
    get_v2_pipeline_governance_summary,
    load_failed_tracks_log,
    load_real_cached_features,
)
from src.services.unified_data_service import compute_dataset_reconciliation_table, get_unified_dataset_registry
from src.visualization.plotly_charts import apply_scientific_theme, bar_distribution

_STATUS_VI_MAP = {
    "VERIFIED_AUDIO_AND_METADATA": "ĐÃ XÁC MINH AUDIO & SIÊU DỮ LIỆU",
    "METADATA_VERIFIED_AUDIO_BLOCKED": "SIÊU DỮ LIỆU XÁC MINH · AUDIO BỊ CHẶN",
    "METADATA_VERIFIED_AUDIO_MISSING": "SIÊU DỮ LIỆU XÁC MINH · CHƯA TẢI AUDIO",
    "ARCHIVE_CORRUPT": "LỖI TỆP NÉN / AUDIO HỎNG",
    "NOT_DOWNLOADED": "CHƯA TẢI XUỐNG",
}

_LICENSE_VI_MAP = {
    "TRACK_LEVEL_CC": "Creative Commons theo từng bản nhạc",
    "RESEARCH_ONLY_ATTRIBUTION": "Nghiên cứu học thuật (ghi nguồn ISMIR)",
    "RESEARCH_ONLY_UNCLEAR_COPYRIGHT": "Chỉ benchmark học thuật (không có giấy phép mở chính thức)",
}


@st.cache_data(ttl=15)
def _cached_reconciliation_table() -> pd.DataFrame:
    return compute_dataset_reconciliation_table()


@st.cache_data(ttl=15)
def _cached_dataset_registry() -> list[dict[str, Any]]:
    return get_unified_dataset_registry()


@st.cache_data(ttl=15)
def _cached_dataset_overview_payload() -> dict[str, Any]:
    bundle = get_dataset_status_bundle()
    return {
        "dataset_ids": bundle["dataset_ids"],
        "summary_records": bundle["summary_df"].to_dict(orient="records"),
        "descriptors": {
            k: {
                "display_name": v.display_name,
                "role": v.role,
                "task_type": v.task_type,
                "taxonomy_name": v.taxonomy_name,
                "license_name": v.license_name,
                "license_status": v.license_status,
                "license_notes": v.license_notes,
                "known_caveats": list(v.known_caveats),
            }
            for k, v in bundle["descriptors"].items()
        },
        "manifests": {k: m.to_dict() for k, m in bundle["manifests"].items()},
        "capabilities": bundle.get("capabilities", {}),
        "poc_model_status": bundle.get("poc_model_status", {}),
    }


def _render_plotly(fig: Any, key: str, alt: str) -> None:
    st.plotly_chart(fig, width="stretch", key=key, alt=alt)


def render_backup_datasets_overview() -> None:
    """Hiển thị Trạng thái Tập dữ liệu Chính & Dự phòng và So sánh Hệ phân loại Độc lập."""
    payload = _cached_dataset_overview_payload()
    st.divider()
    st.subheader("Trạng thái Tập dữ liệu Nghiên cứu Chính & Dự phòng (Dataset Status & Comparison)")
    st.caption(
        "Mỗi tập dữ liệu dự phòng được tích hợp qua adapter độc lập nhằm duy trì tính toàn vẹn bản quyền, "
        "tách biệt rõ ràng giữa trạng thái chỉ có siêu dữ liệu và trạng thái đã xác minh audio thật trên đĩa."
    )

    cols = st.columns(len(payload["dataset_ids"]))
    caps_map = payload.get("capabilities", {})
    for col, ds_id in zip(cols, payload["dataset_ids"]):
        desc = payload["descriptors"][ds_id]
        man = payload["manifests"][ds_id]
        cap = caps_map.get(ds_id, {})
        status_label = _STATUS_VI_MAP.get(man["overall_status"], man["overall_status"])
        if man["audio_available"]:
            audio_info = f"{man['audio_files_valid']:,}/{man['audio_files_total']:,} tệp hợp lệ"
        elif cap.get("features_available"):
            audio_info = "0 WAV trên Cloud · Có cache 65F"
        else:
            audio_info = "0 tệp audio cục bộ"
        render_kpi_card(
            col,
            desc["display_name"],
            f"{man['track_count_usable']:,} bản nhạc",
            f"{status_label} · {audio_info}",
        )

    st.warning(
        "Không thể so sánh trực tiếp điểm Accuracy hoặc F1 giữa các tập dữ liệu có hệ phân loại nhãn khác nhau "
        "(MTG-Jamendo đa nhãn ~87–95 thể loại, MagnaTagATune đa nhãn 188 thẻ, GTZAN đơn nhãn 10 thể loại, "
        "FMA Small đơn nhãn 8 thể loại).",
        title="Lưu ý khoa học về khác biệt hệ phân loại (Cross-Taxonomy Caveat)",
    )

    comp_rows = []
    for rec in payload["summary_records"]:
        ds_id = rec["dataset_id"]
        desc = payload["descriptors"][ds_id]
        man = payload["manifests"][ds_id]
        cap = caps_map.get(ds_id, {})
        comp_rows.append(
            {
                "Tập dữ liệu": rec["display_name"],
                "Ưu tiên": rec["priority"],
                "Bài toán": "Đa nhãn (Multi-label)" if rec["task_type"] == "multi_label" else "Đơn nhãn (Single-label)",
                "Hệ phân loại gốc": rec["taxonomy_name"],
                "Số nhãn": rec["tag_count"],
                "Bản nhạc khả dụng": rec["track_count_usable"],
                "Siêu dữ liệu": "Có" if cap.get("metadata_available", man["metadata_available"]) else "Không",
                "Audio xác minh": f"{man['audio_files_valid']:,}",
                "Đặc trưng Cache": "Có (984)" if cap.get("features_available") else "Không",
                "Mô hình POC": CANONICAL_GTZAN_POC_MODEL if cap.get("model_available") else "Không khả dụng",
                "Dữ liệu tổng hợp": f"{cap.get('synthetic_records', 0)} (Tách biệt)",
                "Audio lỗi": man["audio_files_corrupted"],
                "Trạng thái hiện tại": _STATUS_VI_MAP.get(rec["overall_status"], rec["overall_status"]),
                "Giấy phép": _LICENSE_VI_MAP.get(desc["license_status"], desc["license_status"]),
            }
        )
    st.dataframe(
        pd.DataFrame(comp_rows),
        width="stretch",
        hide_index=True,
        alt="Bảng so sánh trạng thái và hệ phân loại giữa MTG-Jamendo và các tập dữ liệu dự phòng",
    )

    selected_audit = st.segmented_control(
        "Chọn tập dữ liệu để xem nhật ký kiểm toán bản quyền, tệp lỗi và rò rỉ dữ liệu",
        options=payload["dataset_ids"],
        default="gtzan",
        format_func=lambda k: payload["descriptors"][k]["display_name"],
        key="ov_backup_audit_sel",
    )
    if selected_audit:
        man = payload["manifests"][selected_audit]
        desc = payload["descriptors"][selected_audit]
        with st.container(border=True):
            st.markdown(f"**Chi tiết Kiểm toán: {desc['display_name']}** (`{selected_audit}`)")
            st.markdown(f"- **Giấy phép:** {desc['license_name']} — {desc['license_notes']}")
            st.markdown(f"- **Số nghệ sĩ / nhóm định danh:** `{man['artist_count'] if man['artist_count'] is not None else 'Không có trong metadata'}`")
            st.markdown(f"- **Số tệp trùng lặp SHA-256 phát hiện:** `{man['duplicate_files_count']}`")
            if man["leakage_warnings"]:
                for warn in man["leakage_warnings"]:
                    st.warning(warn, title="Cảnh báo Rò rỉ & Bản quyền")
            if man["corrupted_files"]:
                st.error(
                    f"Phát hiện {len(man['corrupted_files'])} tệp audio lỗi khi decode SoundFile/Librosa và đã loại khỏi tập huấn luyện sạch:",
                    title="Nhật ký Tệp Audio Lỗi",
                )
                st.dataframe(
                    pd.DataFrame(man["corrupted_files"]),
                    width="stretch",
                    hide_index=True,
                    alt="Danh sách tệp audio lỗi bị loại trừ",
                )
            for note in man["notes"]:
                st.caption(f"• {note}")
            gov_ov = get_v2_pipeline_governance_summary(selected_audit)
            mig_ov = gov_ov.get("migration_manifest") or {}
            spl_ov = gov_ov.get("split_manifest") or {}
            if mig_ov.get("reconciliation"):
                rec_ov = mig_ov["reconciliation"]
                spl_sz = spl_ov.get("split_sizes", {})
                if selected_audit == "gtzan":
                    st.caption(
                        f"• **Đối soát Schema v2 (sau lọc trùng SHA-256):** `{rec_ov.get('discovered', 0):,}` WAV → "
                        f"`{rec_ov.get('eligible', 0):,}` bản ghi sạch duy nhất / `{rec_ov.get('rejected', 0)}` bản trùng lặp / "
                        f"`{rec_ov.get('quarantined', 0)}` cách ly (`{mig_ov.get('policy_disposition', 'INTERNAL_POC_ONLY')}`). "
                        f"Phân chia: Train `{spl_sz.get('train', 0)}` / Val `{spl_sz.get('validation', 0)}` / Test `{spl_sz.get('test', 0)}`."
                    )
                else:
                    st.caption(
                        f"• **Đối soát Schema v2 Metadata-only:** `{rec_ov.get('discovered', 0):,}` bản ghi metadata → "
                        f"audio cục bộ khả dụng: `{rec_ov.get('audio_available', 0):,}` / đủ điều kiện huấn luyện: `{rec_ov.get('eligible', 0):,}` "
                        f"(`{mig_ov.get('policy_disposition', 'AUDIO_NOT_AVAILABLE')}`)."
                    )
    render_unified_canonical_panel()


def render_unified_canonical_panel() -> None:
    """Hiển thị tóm tắt hợp nhất Canonical Schema v2 đa nguồn (không gộp chéo audio giả hay dữ liệu tổng hợp)."""
    uni = get_unified_canonical_governance_summary()
    if not uni:
        return
    man = uni.get("dataset_manifest") or {}
    qual = uni.get("quality_report") or {}
    fma_full = (uni.get("fma_full_manifest") or {}).get("reconciliation") or {}

    with st.expander("Đối soát Canonical Schema v2 Hợp nhất & Migration Đa nguồn (Phase 12)", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        render_kpi_card(
            c1,
            "Tổng Bản ghi Schema v2",
            f"{man.get('total_canonical_records', 0):,}",
            "4 nguồn thật (0 synthetic, 0 Spotify)",
        )
        render_kpi_card(
            c2,
            "Audio Đủ điều kiện (POC)",
            f"{man.get('eligible_poc_audio_records', 0):,}",
            "Chỉ GTZAN INTERNAL_POC_ONLY",
        )
        render_kpi_card(
            c3,
            "FMA Full Metadata (Chunked)",
            f"{fma_full.get('tracks_csv_unique_ids', 0):,}",
            f"0 MP3 cục bộ · Loại {fma_full.get('raw_only_excluded_count', 0):,} raw-only",
        )
        render_kpi_card(
            c4,
            "Cảnh báo Trùng chéo Nguồn",
            f"{qual.get('cross_source_artist_title_overlap_candidates', 0):,}",
            "Cặp ứng viên (artist, title) gắn cờ",
        )

        rec_df = _cached_reconciliation_table()
        reg_rows = _cached_dataset_registry()
        tier_map = {r["dataset_id"]: r["dataset_tier"] for r in reg_rows}
        if not rec_df.empty:
            disp_rec = rec_df[
                [
                    "dataset_id",
                    "dataset_name",
                    "total_metadata",
                    "audio_available",
                    "audio_valid",
                    "features_valid",
                    "eligible_for_training",
                    "status_code",
                ]
            ].copy()
            disp_rec["Tầng dữ liệu"] = disp_rec["dataset_id"].map(lambda d: tier_map.get(str(d), "TIER_1_PRODUCTION_BLOCKED"))
            disp_rec["Trạng thái chuẩn hóa"] = disp_rec["status_code"].map(lambda c: get_ui_status_meta(str(c), "vi")["label"])
            disp_rec = disp_rec.drop(columns=["dataset_id", "status_code"]).rename(
                columns={
                    "dataset_name": "Tập nguồn",
                    "total_metadata": "Tổng Metadata",
                    "audio_available": "Audio trên đĩa",
                    "audio_valid": "Audio giải mã đạt",
                    "features_valid": "Đặc trưng hợp lệ",
                    "eligible_for_training": "Đủ điều kiện (POC/Train)",
                }
            )
            st.dataframe(disp_rec, width="stretch", hide_index=True, alt="Bảng đối soát toàn diện 5 nguồn dữ liệu MusicScope AI")
        else:
            ds_counts = qual.get("counts_by_dataset") or {}
            rows = [
                {"Tập nguồn": "MTG-Jamendo", "Số bản ghi Canonical": ds_counts.get("mtg_jamendo", 0), "Audio thật khả dụng": 0, "Trạng thái": get_ui_status_meta("AUDIO_MISSING", "vi")["label"]},
                {"Tập nguồn": "MagnaTagATune", "Số bản ghi Canonical": ds_counts.get("magnatagatune", 0), "Audio thật khả dụng": 0, "Trạng thái": get_ui_status_meta("BLOCKED_BY_LICENSE", "vi")["label"]},
                {"Tập nguồn": "FMA Small (8k Subset)", "Số bản ghi Canonical": ds_counts.get("fma_small", 0), "Audio thật khả dụng": 0, "Trạng thái": get_ui_status_meta("AUDIO_MISSING", "vi")["label"]},
                {"Tập nguồn": "GTZAN (Clean POC)", "Số bản ghi Canonical": ds_counts.get("gtzan", 0), "Audio thật khả dụng": man.get("eligible_poc_audio_records", 0), "Trạng thái": get_ui_status_meta("INTERNAL_POC_ONLY", "vi")["label"]},
            ]
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, alt="Bảng đối soát Canonical Schema v2 hợp nhất 4 nguồn")
        train_ready_txt = "Sẵn sàng" if man.get("multi_dataset_training_ready", False) else "Chưa sẵn sàng (chỉ GTZAN dùng nội bộ POC)"
        prod_txt = "Đã phê duyệt" if man.get("production_approved", False) else "Chưa phê duyệt triển khai sản xuất"
        st.caption(f"Đào tạo đa nguồn: {train_ready_txt} · Phê duyệt sản xuất: {prod_txt}.")


def render_backup_feature_cache_section() -> None:
    """Hiển thị trạng thái trích xuất đặc trưng và phân tích âm thanh thật trên tập dữ liệu dự phòng."""
    st.divider()
    st.subheader("Trạng thái Trích xuất Đặc trưng Audio Thực tế (Tập Dự phòng)")
    st.caption(
        "Hiển thị kết quả trích xuất 65 đặc trưng Librosa + bộ nhớ đệm Log-Mel Spectrogram trực tiếp từ "
        "tệp audio đã xác minh trên đĩa (tách biệt hoàn toàn với MTG-Jamendo đang bị chặn và dữ liệu tổng hợp)."
    )

    status_map = get_backup_feature_status_map()
    backup_ids = [k for k in status_map if k != "mtg_jamendo"]
    default_ds = next((k for k in backup_ids if status_map[k].get("cache_available")), "gtzan")

    sel_ds = st.segmented_control(
        "Chọn tập dữ liệu dự phòng cần kiểm tra bộ nhớ đệm đặc trưng",
        options=backup_ids,
        default=default_ds,
        format_func=lambda k: k.upper(),
        key="af_backup_cache_sel",
    )
    if not sel_ds:
        return

    st_cache = status_map[sel_ds]
    if not st_cache.get("cache_available"):
        st.info(
            f"Tập dữ liệu `{sel_ds}` hiện chưa có bộ nhớ đệm đặc trưng audio thật tại địa phương (`{st_cache.get('status')}`). "
            "Hệ thống không sinh dữ liệu giả thay thế.",
            title="Chưa có Bộ nhớ đệm Đặc trưng Thực tế",
        )
        return

    df_real = load_real_cached_features(sel_ds)
    if df_real is None or df_real.empty:
        st.warning("Tệp Parquet bộ nhớ đệm đặc trưng rỗng hoặc không đọc được.")
        return

    st.success(
        f"REAL DATA — {sel_ds.upper()} — INTERNAL POC ONLY · DỮ LIỆU THẬT ĐÃ XÁC MINH — "
        "Toàn bộ vector đặc trưng và Mel-Spectrogram dưới đây được trích xuất từ sóng âm thật trên đĩa.",
        title="Nguồn gốc Đặc trưng Audio Thật",
    )

    c1, c2, c3, c4 = st.columns(4)
    render_kpi_card(c1, "Bản nhạc Trích xuất Thành công", f"{st_cache['extracted_count']:,}", f"Từ {st_cache['input_candidates']:,} ứng viên")
    render_kpi_card(c2, "Tệp Audio Lỗi Bị Loại", f"{st_cache['failed_count']:,}", "Đã ghi nhận trong failed_tracks.csv")
    render_kpi_card(c3, "Tần số Lấy mẫu Chuẩn hóa", f"{st_cache['target_sample_rate_hz']:,} Hz", f"{st_cache['feature_count']} đặc trưng Librosa")
    mel_txt = f"Có ({st_cache['mel_shape'][0]}×{st_cache['mel_shape'][1]})" if st_cache.get("mel_cached") else "Chưa bật"
    render_kpi_card(c4, "Bộ nhớ đệm Mel-Spectrogram", mel_txt, f"Tempo ổn định: {st_cache.get('tempo_reliable_count', 0):,} bài")

    if st_cache.get("schema_v2_acoustic_cache"):
        gov = get_v2_pipeline_governance_summary(sel_ds)
        mig_man = gov.get("migration_manifest") or {}
        mig_counts = mig_man.get("reconciliation", {})
        st.caption(
            f"**Schema v2 Acoustic Cache (`decoupled_acoustic_only=True`)** · "
            f"`extractor_fingerprint`: `{str(st_cache.get('extractor_fingerprint', ''))[:16]}...` · "
            f"Đối soát Migration: `{mig_counts.get('discovered', 0):,}` WAV → "
            f"`{mig_counts.get('eligible', st_cache['extracted_count']):,}` hợp lệ sạch / "
            f"`{mig_counts.get('rejected', 0)}` trùng lặp / `{mig_counts.get('quarantined', 0)}` cách ly."
        )

    df_failed = load_failed_tracks_log(sel_ds)
    if not df_failed.empty:
        with st.container(border=True):
            st.markdown(f"**Nhật ký Lỗi Trích xuất (`failed_tracks.csv` — {len(df_failed)} bản nhạc)**")
            st.dataframe(df_failed, width="stretch", hide_index=True, alt="Nhật ký tệp audio lỗi khi trích xuất đặc trưng")

    avail_feats = [f for f in FEATURE_NAMES if f in df_real.columns]
    if avail_feats and "primary_label" in df_real.columns:
        feat_choice = st.selectbox("Chọn Đặc trưng Âm thanh Thật để Khảo sát theo Nhãn gốc", avail_feats, index=0, key="af_backup_feat_pick")
        fig = px.box(
            df_real,
            x="primary_label",
            y=feat_choice,
            color="primary_label",
            labels={"primary_label": f"Nhãn gốc ({sel_ds.upper()})", feat_choice: feat_choice},
        )
        fig.update_layout(showlegend=False)
        _render_plotly(
            apply_scientific_theme(
                fig,
                f"Phân bố Thực tế của {feat_choice} trên Tập Dự phòng {sel_ds.upper()}",
                f"Nguồn: {len(df_real):,} bản nhạc audio thật (KHÔNG PHẢI MTG-Jamendo)",
            ),
            key="af_backup_box",
            alt=f"Biểu đồ hộp phân bố đặc trưng {feat_choice} trên dữ liệu audio thật {sel_ds}",
        )


def _render_schema_v2_reproducibility_panel(sel_ds: str, report: dict[str, Any]) -> None:
    """Hiển thị kiểm chứng CV, 95% Bootstrap CI, số dự đoán đúng trên tập Test và provenance Schema v2."""
    cv_tv = report.get("cv_train_val_only")
    ci95 = report.get("test_bootstrap_95ci")
    base_cmp = report.get("baseline_comparison")
    prov_v2 = report.get("provenance_v2")
    err_v2 = report.get("error_analysis_v2") or {}
    splits = report.get("split_sizes") or {}
    if not (cv_tv and ci95):
        return

    with st.container(border=True):
        st.markdown(
            f"**Kiểm chứng Tái lập Schema v2 · `REAL DATA — {sel_ds.upper()} — INTERNAL POC ONLY` · "
            "Cross-Validation & Khoảng Tin cậy Bootstrap 95%**"
        )
        g1, g2, g3, g4 = st.columns(4)
        render_kpi_card(
            g1,
            f"CV {cv_tv['n_splits']}-Fold (Train+Val)",
            f"{cv_tv['cv_accuracy_mean']:.4f} ± {cv_tv['cv_accuracy_std']:.4f}",
            f"Macro-F1: {cv_tv['cv_macro_f1_mean']:.4f} ± {cv_tv['cv_macro_f1_std']:.4f} (n={cv_tv['n_samples']}, zero test leak)",
        )
        acc_ci = ci95["accuracy"]
        f1_ci = ci95["macro_f1"]
        acc_val = base_cmp["best_test_accuracy"] if base_cmp else acc_ci["median"]
        f1_val = base_cmp["best_test_macro_f1"] if base_cmp else f1_ci["median"]
        test_tot = err_v2.get("test_total", splits.get("test", 0))
        test_ok = err_v2.get("test_correct")
        ok_txt = f" · {test_ok}/{test_tot} đúng" if test_ok is not None and test_tot else ""
        render_kpi_card(
            g2,
            f"Accuracy Test (n={test_tot}) & 95% CI",
            f"{acc_val:.4f}",
            f"CI [{acc_ci['lower']:.4f}, {acc_ci['upper']:.4f}]{ok_txt}",
        )
        render_kpi_card(
            g3,
            "Macro-F1 Test & 95% CI",
            f"{f1_val:.4f}",
            f"CI [{f1_ci['lower']:.4f}, {f1_ci['upper']:.4f}] (1,000 resamples)",
        )
        if base_cmp:
            d_log = base_cmp.get("delta_vs_logistic_65f", {})
            render_kpi_card(
                g4,
                "Chênh lệch vs Baseline 65F",
                f"+{d_log.get('accuracy', 0.0):.4f} Acc",
                f"+{d_log.get('macro_f1', 0.0):.4f} F1 vs LogReg_65f",
            )
        gov = get_v2_pipeline_governance_summary(sel_ds)
        spl_man = gov.get("split_manifest") or {}
        l2 = spl_man.get("layer_2_near_duplicate_scan", {})
        l3 = spl_man.get("layer_3_artist_grouping", {})
        sha_short = str((prov_v2 or {}).get("model_sha256", ""))[:16]
        artist_sep_note = (
            "Đã xác minh phân tách nghệ sĩ"
            if l3.get("artist_disjoint_verified", False)
            else "Chưa xác minh tách biệt nghệ sĩ (nguồn gốc không cung cấp artist_id)"
        )
        st.caption(
            f"Phân chia tách biệt: Train `{splits.get('train', 0)}` / Validation `{splits.get('validation', 0)}` / Test `{splits.get('test', 0)}` · "
            f"Model SHA-256: `{sha_short}...` · Trạng thái tách tập: `{spl_man.get('split_status', 'N/A')}` "
            f"({artist_sep_note}) · "
            f"Cảnh báo cận trùng Layer-2 cắt chéo: `{l2.get('cross_split_candidate_pairs', 0)}` cặp (chỉ ghi nhận minh bạch, không xóa âm thầm)."
        )


def render_backup_ml_section(mode: str = "classification") -> None:
    """Hiển thị bảng xếp hạng mô hình, đánh giá nghiên cứu và ma trận nhầm lẫn cho tập dữ liệu dự phòng."""
    st.divider()
    header = (
        "Thực nghiệm Phân loại Âm nhạc Thật trên Tập Dự phòng (Backup Dataset Benchmarks)"
        if mode == "classification"
        else "Báo cáo Đánh giá Nghiên cứu & Ma trận Nhầm lẫn trên Dữ liệu Audio Thật"
    )
    st.subheader(header)

    bundle = _cached_dataset_overview_payload()
    backup_ids = [k for k in bundle["dataset_ids"] if k != "mtg_jamendo"]
    default_ds = next((k for k in backup_ids if get_backup_benchmark_report(k) is not None), "gtzan")

    sel_ds = st.segmented_control(
        "Chọn tập dữ liệu dự phòng để xem kết quả huấn luyện & đánh giá độc lập",
        options=backup_ids,
        default=default_ds,
        format_func=lambda k: bundle["descriptors"][k]["display_name"],
        key=f"ml_backup_ds_{mode}",
    )
    if not sel_ds:
        return

    report = get_backup_benchmark_report(sel_ds)
    backends = get_ml_backend_availability()

    with st.container(border=True):
        st.markdown("**Trạng thái Backend Thuật toán trong Môi trường Thực thi**")
        b_rows = [
            {
                "Thư viện / Backend": name,
                "Khả dụng": get_ui_status_meta("AVAILABLE" if info["available"] else "NOT_AVAILABLE", "vi")["label"],
                "Phiên bản": info["version"] or "Chưa cài đặt",
                "Ghi chú": info.get("reason") or "Đang hoạt động",
            }
            for name, info in backends.items()
        ]
        st.dataframe(pd.DataFrame(b_rows), width="stretch", hide_index=True, alt="Trạng thái cài đặt các thư viện học máy")

    if report is None or not report.get("verified_real_data"):
        if sel_ds == "gtzan":
            poc_st = get_canonical_poc_model_status("gtzan")
            st.warning(
                f"**{poc_st.get('model_status_code', 'MODEL_NOT_PACKAGED')} · MÔ HÌNH CHUẨN `{poc_st['canonical_model_id']}` (`{poc_st['policy_disposition']}`) HIỆN KHÔNG KHẢ DỤNG** — "
                f"{poc_st['reason']} "
                "Hệ thống tuyệt đối không giả lập kết quả và không fallback sang mô hình cũ.",
                title=f"Mô hình GTZAN v2 ({poc_st.get('model_status_code', 'MODEL_NOT_PACKAGED')})",
            )
            return
        st.warning(
            f"CHƯA CÓ MÔ HÌNH ĐƯỢC HUẤN LUYỆN CHO `{sel_ds.upper()}` — "
            "Hệ thống chỉ hiển thị mô hình khi tồn tại tệp evaluation_report.json và artifact huấn luyện từ audio thật.",
            title="Mô hình Chưa Sẵn sàng (Không giả lập kết quả)",
        )
        return

    poc_st = report.get("poc_model_status") or {}
    if poc_st and not poc_st.get("sklearn_compatible", True):
        st.warning(poc_st["reason"], title="Cảnh báo Tương thích Phiên bản scikit-learn")

    st.success(
        f"REAL DATA — {sel_ds.upper()} — {report.get('policy_disposition', 'INTERNAL_POC_ONLY')} · "
        f"KẾT QUẢ HUẤN LUYỆN TRÊN AUDIO THẬT (`{report['taxonomy_name']}`) · "
        f"Random Seed `{report['random_seed']}` · Mô hình tốt nhất (chọn qua Validation): `{report['best_model']}`",
        title="Xác minh Thực nghiệm Học máy Độc lập",
    )
    st.info(
        report.get(
            "cross_taxonomy_caveat",
            "Phạm vi nhãn của tập dự phòng độc lập hoàn toàn với MTG-Jamendo.",
        ),
        title="Phạm vi Hợp lệ Khoa học",
    )

    for warn in report.get("leakage_warnings", []):
        st.warning(warn, title="Kiểm toán Tách dữ liệu & Trùng lặp")

    leader_df = pd.DataFrame(report["leaderboard"])
    if mode == "classification":
        splits = report["split_sizes"]
        dedup = report.get("deduplication_audit", {})
        c1, c2, c3, c4 = st.columns(4)
        render_kpi_card(c1, "Mô hình Tốt nhất", report["best_model"], f"Chọn trên Validation ({splits['validation']:,} bài)")
        render_kpi_card(c2, "Kích thước Train / Test", f"{splits['train']:,} / {splits['test']:,}", f"Tổng sạch sau lọc trùng: {dedup.get('unique_tracks_evaluated', sum(splits.values())):,}")
        render_kpi_card(c3, "Số lớp Nhãn Độc lập", f"{report['num_classes']}", report["task_type"])
        render_kpi_card(c4, "Mel-Spectrogram 64-band", "Đã kích hoạt" if report.get("mel_spectrogram_used") else "Không dùng", f"65 đặc trưng Librosa · Seed {report['random_seed']}")

        st.markdown("#### Bảng Xếp hạng Mô hình trên Tập Kiểm thử Độc lập (Test)")
        st.dataframe(leader_df, width="stretch", hide_index=True, alt="Bảng xếp hạng các mô hình học máy trên tập kiểm thử")

        metric_cols = [c for c in ("test_macro_f1", "test_micro_f1", "test_map", "test_accuracy") if c in leader_df.columns]
        melted = leader_df.melt(id_vars=["model"], value_vars=metric_cols, var_name="chỉ số", value_name="giá trị")
        fig = px.bar(
            melted,
            x="model",
            y="giá trị",
            color="chỉ số",
            barmode="group",
            text_auto=".3f",
            labels={"model": "Mô hình", "giá trị": "Điểm số Test", "chỉ số": "Chỉ số"},
        )
        fig.update_yaxes(range=[0, 1.15])
        _render_plotly(
            apply_scientific_theme(fig, f"So sánh Hiệu năng Học máy — {sel_ds.upper()} (Dữ liệu Thật)", f"Hệ phân loại: {report['taxonomy_name']}"),
            key=f"ml_leader_{sel_ds}",
            alt=f"Biểu đồ cột so sánh chỉ số các mô hình trên tập kiểm thử {sel_ds}",
        )
        _render_schema_v2_reproducibility_panel(sel_ds, report)
    else:
        model_names = list(report["models"].keys())
        default_idx = model_names.index(report["best_model"]) if report["best_model"] in model_names else 0
        sel_model = st.selectbox("Chọn Mô hình để Phân tích Lỗi Chi tiết", model_names, index=default_idx, key=f"eval_model_pick_{sel_ds}")
        m_res = report["models"][sel_model]
        agg = m_res["test_aggregate"]
        splits = report.get("split_sizes") or {}
        cm_raw = m_res.get("confusion_matrix")
        test_total = int(sum(sum(r) for r in cm_raw)) if cm_raw else int(splits.get("test", 0))
        correct_cnt = int(sum(cm_raw[i][i] for i in range(len(cm_raw)))) if cm_raw else None

        k1, k2, k3, k4, k5 = st.columns(5)
        render_kpi_card(k1, "Macro-F1 (Test)", f"{agg['macro_f1']:.4f}", f"Val Macro-F1: {m_res['validation_aggregate']['macro_f1']:.4f}")
        bal_acc = agg.get("balanced_accuracy")
        bal_sub = f"Balanced Acc: {bal_acc:.4f}" if bal_acc is not None else f"Precision Macro: {agg['macro_precision']:.4f}"
        render_kpi_card(k2, "Micro-F1 (Test)", f"{agg['micro_f1']:.4f}", bal_sub)
        render_kpi_card(k3, "Weighted-F1 (Test)", f"{agg['weighted_f1']:.4f}", f"Recall Macro: {agg['macro_recall']:.4f}")
        ap_txt = f"{agg['map']:.4f}" if agg.get("map") is not None else "N/A"
        render_kpi_card(k4, "mAP (Mean Avg Prec)", ap_txt, f"Input: {m_res['feature_input']}")
        acc_val = agg.get("accuracy")
        acc_sub = (
            f"Test: {correct_cnt}/{test_total} đúng (Train {splits.get('train', 0)} / Val {splits.get('validation', 0)})"
            if correct_cnt is not None and test_total
            else f"Tập Test độc lập (n={test_total})"
        )
        render_kpi_card(k5, "Accuracy (Đơn nhãn)" if acc_val is not None else "Hamming Loss", f"{acc_val:.4f}" if acc_val is not None else f"{agg.get('hamming_loss', 0.0):.4f}", acc_sub)
        _render_schema_v2_reproducibility_panel(sel_ds, report)

        per_cls_df = pd.DataFrame(m_res["test_per_class"])
        per_cls_view = per_cls_df.copy()
        for num_col in ("precision", "recall", "f1", "average_precision"):
            if num_col in per_cls_view.columns:
                per_cls_view[num_col] = per_cls_view[num_col].astype(float).round(4)

        st.markdown("#### Hiệu năng Từng Thể loại (Per-Class F1 / Precision / Recall)")
        st.dataframe(per_cls_view, width="stretch", hide_index=True, alt="Bảng chỉ số đánh giá cho từng thể loại nhạc")

        c1, c2 = st.columns([1, 1.15])
        with c1:
            fig_f1 = bar_distribution(
                per_cls_view.sort_values("f1", ascending=True),
                x_col="label",
                y_col="f1",
                title=f"Điểm F1 Theo Lớp — {sel_model}",
                x_label="Nhãn / Thể loại",
                y_label="F1 Score (Test)",
                horizontal=True,
            )
            fig_f1.update_xaxes(range=[0, 1.15])
            _render_plotly(fig_f1, key=f"eval_per_f1_{sel_ds}_{sel_model}", alt="Biểu đồ F1 cho từng thể loại nhạc")
        with c2:
            if "confusion_matrix" in m_res:
                cm = m_res["confusion_matrix"]
                classes = m_res["class_names"]
                cm_fig = px.imshow(
                    cm,
                    x=classes,
                    y=classes,
                    text_auto=True,
                    color_continuous_scale="Teal",
                    labels=dict(x="Nhãn Dự đoán", y="Nhãn Thực tế", color="Số bài"),
                )
                cm_fig.update_layout(height=480)
                _render_plotly(
                    apply_scientific_theme(cm_fig, f"Ma trận Nhầm lẫn — {sel_model}", f"Tập kiểm thử {sel_ds.upper()} (n={test_total})"),
                    key=f"eval_cm_{sel_ds}_{sel_model}",
                    alt=f"Ma trận nhầm lẫn cho mô hình {sel_model} trên tập kiểm thử {sel_ds}",
                )
            else:
                st.info("Ma trận nhầm lẫn dạng C×C chỉ áp dụng cho bài toán đơn nhãn; với đa nhãn xem Precision/Recall từng nhãn ở bảng trên.")

        report_json_bytes = json.dumps(report, indent=2, ensure_ascii=False).encode("utf-8")
        st.download_button(
            "Tải xuống Báo cáo Đánh giá JSON Đầy đủ",
            data=report_json_bytes,
            file_name=f"{sel_ds}_evaluation_report.json",
            mime="application/json",
            width="content",
        )
