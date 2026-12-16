"""Trang 14: Research Reports — Tự động hóa Báo cáo Khoa học & Pipeline Nghiên cứu 10 bước."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_empty_state, render_provenance_summary, render_synthetic_warning_banner
from src.i18n.vi import PAGE_TEXT, get_ui_status_meta
from src.services.research_report_generator import (
    REPORT_TYPES,
    run_reproducible_research_pipeline,
)

txt = PAGE_TEXT["14"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

st.info(
    "**Tác nhân Tự động hóa Báo cáo Nghiên cứu (`Reproducible Scientific Report Generator`):** "
    "Chuyển hóa các bảng phân tích đang có thành tài liệu học thuật 12 phần kèm chữ ký SHA-256 của dữ liệu, "
    "phiên bản phần mềm và quy trình 10 bước kiểm chứng độc lập (chỉ kích hoạt khi bạn nhấn nút bên dưới).",
    icon="🔬",
)

with st.expander("Danh mục 7 Loại Báo cáo Nghiên cứu Hỗ trợ & Chuẩn 12 Phần", expanded=False):
    catalog_rows = [
        {"Mã": k, "Tên báo cáo": v["label"], "Mục tiêu chính": v["objective"]}
        for k, v in REPORT_TYPES.items()
    ]
    st.dataframe(pd.DataFrame(catalog_rows), width="stretch", hide_index=True)

cfg1, cfg2, cfg3 = st.columns([2, 1.3, 0.7])
with cfg1:
    report_type = st.selectbox(
        "Chọn Loại Báo cáo Cần Tổng hợp",
        list(REPORT_TYPES.keys()),
        index=len(REPORT_TYPES) - 1,
        format_func=lambda k: REPORT_TYPES[k]["label"],
        key="rr_report_type",
    )
with cfg2:
    use_synth_preview = st.toggle(
        "Bật Mẫu 65 Đặc trưng Tổng hợp (Chỉ kiểm thử UI)",
        value=False,
        key="rr_use_synth",
        help="Khi tắt (mặc định), báo cáo chỉ dùng siêu dữ liệu MTG-Jamendo thật và giữ nguyên cờ cảnh báo dữ liệu thiếu.",
    )
with cfg3:
    seed_val = int(
        st.number_input("Seed tái lập", min_value=0, max_value=999999, value=42, step=1, key="rr_seed")
    )

if use_synth_preview:
    render_synthetic_warning_banner()

run_clicked = st.button(
    "Chạy Pipeline 10 Bước & Sinh Báo cáo Nghiên cứu",
    type="primary",
    width="stretch",
    key="rr_run_pipeline_btn",
)

if run_clicked:
    with st.spinner("Đang thực thi Pipeline Nghiên cứu 10 bước & kết xuất PDF/HTML/Markdown/CSV/JSON..."):
        st.session_state["phase7_report_run"] = run_reproducible_research_pipeline(
            report_type=report_type,
            use_synthetic_preview=use_synth_preview,
            random_seed=seed_val,
        )

run_result = st.session_state.get("phase7_report_run")

if not run_result:
    st.caption(
        "Nhấn nút **Chạy Pipeline 10 Bước & Sinh Báo cáo Nghiên cứu** để thực thi kiểm chứng dữ liệu, "
        "tính toán chỉ số, vẽ biểu đồ Matplotlib sắc nét và tải về cả 5 định dạng (`.md`, `.html`, `.pdf`, `.csv`, `.json`)."
    )
else:
    steps = run_result["steps"]
    bundle = run_result["report_bundle"]
    prov = bundle["provenance"]

    passed_count = sum(1 for s in steps if s["validation_passed"])
    k1, k2, k3, k4 = st.columns(4)
    render_kpi_card(k1, "Trạng thái Pipeline", run_result["pipeline_status"], f"{passed_count}/{len(steps)} bước đạt chuẩn")
    render_kpi_card(k2, "Cỡ mẫu Báo cáo", f"{prov['sample_size']:,}", prov["data_source"][:42])
    render_kpi_card(k3, "Số phần Học thuật", f"{len(bundle['sections'])} / 12", f"Phiên bản {prov['report_version']}")
    render_kpi_card(k4, "Dung lượng PDF", f"{len(bundle['pdf_bytes']) / 1024:.1f} KB", "Nhúng biểu đồ & Mục lục")

    if prov["data_status"] != "METADATA_ONLY_VERIFIED":
        st_lbl = get_ui_status_meta(str(prov["data_status"]), "vi")["label"]
        st.warning(f"Lưu ý Nguồn gốc Dữ liệu: {st_lbl}", icon="⚠️")

    st.markdown("### 1. Bảng Theo dõi Pipeline Nghiên cứu Tự động (10 Bước Tái lập)")
    steps_df = pd.DataFrame(steps).rename(
        columns={
            "step_no": "Bước",
            "name": "Giai đoạn",
            "input": "Đầu vào",
            "output": "Đầu ra",
            "status": "Trạng thái",
            "validation_passed": "Kiểm chứng Đạt",
            "error": "Lỗi (nếu có)",
        }
    )
    st.dataframe(steps_df, width="stretch", hide_index=True)

    st.markdown("### 2. Xuất Báo cáo Đa Định dạng (Giữ Nguyên Trạng thái Dữ liệu & Tiếng Việt UTF-8)")
    slug = f"musicscope_{bundle['report_type']}"
    d1, d2, d3, d4, d5 = st.columns(5)
    with d1:
        st.download_button(
            "Tải Markdown (.md)",
            data=bundle["markdown_bytes"],
            file_name=f"{slug}.md",
            mime="text/markdown",
            width="stretch",
        )
    with d2:
        st.download_button(
            "Tải HTML (.html)",
            data=bundle["html_bytes"],
            file_name=f"{slug}.html",
            mime="text/html",
            width="stretch",
        )
    with d3:
        st.download_button(
            "Tải PDF (.pdf)",
            data=bundle["pdf_bytes"],
            file_name=f"{slug}.pdf",
            mime="application/pdf",
            width="stretch",
        )
    with d4:
        st.download_button(
            "Tải Bảng CSV (.csv)",
            data=bundle["csv_bytes"] if bundle["csv_bytes"] else b"status\nNO_TABLE\n",
            file_name=f"{slug}_table.csv",
            mime="text/csv",
            width="stretch",
        )
    with d5:
        st.download_button(
            "Tải Provenance (.json)",
            data=bundle["json_bytes"],
            file_name=f"{slug}_provenance.json",
            mime="application/json",
            width="stretch",
        )

    tab_sec, tab_tbl, tab_prov = st.tabs(
        ["Nội dung 12 Phần Học thuật", "Bảng Số liệu Kèm theo", "Hồ sơ Provenance & SHA-256"]
    )
    with tab_sec:
        for sec_title, sec_body in bundle["sections"]:
            with st.expander(sec_title, expanded=True):
                st.markdown(sec_body)
    with tab_tbl:
        if bundle["table_df"].empty:
            render_empty_state("Không có bảng phụ trợ", "Loại báo cáo này chỉ xuất phần văn bản học thuật và biểu đồ tổng hợp.")
        else:
            st.dataframe(bundle["table_df"], width="stretch", hide_index=True)
    with tab_prov:
        render_provenance_summary(
            "Hồ sơ Nguồn gốc & Kiểm toàn SHA-256",
            prov,
            download_filename=f"{slug}_provenance.json",
            download_key="rr14_prov_dl",
        )
