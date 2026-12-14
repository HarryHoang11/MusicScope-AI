"""Trang Research & FAQ: Câu hỏi Định tính, Định lượng, Nguồn Dữ liệu MTG-Jamendo và Quy trình Nghiên cứu."""

from __future__ import annotations

import html
import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_empty_state, render_status_panel, render_synthetic_warning_banner
from src.i18n.vi import PAGE_TEXT, get_ui_status_meta, translate_runtime_status
from src.services.analytics_service import get_license_summary_dict, get_verified_overview_metrics
from src.services.backup_dataset_service import get_canonical_poc_model_status
from src.services.research_faq_content import (
    AUDIO_ACCESS_ROWS,
    DATA_SOURCE_FACTS,
    LICENSE_POLICY_ROWS,
    QUALITATIVE_QUESTIONS,
    QUANTITATIVE_QUESTIONS,
    REFERENCE_BY_ID,
    REFERENCE_SOURCES,
    RESEARCH_PIPELINE_STAGES,
)
from src.visualization.plotly_charts import apply_scientific_theme, bar_distribution, research_pipeline_diagram

txt = PAGE_TEXT["11"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])


def _render_citations(citation_ids: tuple[str, ...]) -> None:
    """Hiển thị trích dẫn nguồn xác thực ngay dưới mỗi câu trả lời hoặc mục dữ liệu."""
    links: list[str] = []
    for cid in citation_ids:
        ref = REFERENCE_BY_ID.get(cid)
        if ref is not None:
            safe_title = html.escape(ref.title)
            safe_url = html.escape(ref.url, quote=True)
            links.append(f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{safe_title}</a>')
    if links:
        joined = " · ".join(links)
        st.markdown(f'<div class="ms-cite-box"><strong>Nguồn tham chiếu:</strong> {joined}</div>', unsafe_allow_html=True)


def _render_back_to_top() -> None:
    """Hiển thị liên kết quay lại đầu trang."""
    st.markdown('<a class="ms-back-top" href="#top-research-faq">⬆️ Quay lại đầu trang</a>', unsafe_allow_html=True)


st.markdown('<div id="top-research-faq"></div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="ms-toc-bar">
        <span class="ms-toc-label">Mục lục nhanh</span>
        <a class="ms-toc-link" href="#phan-a">Phần A · Định tính</a>
        <a class="ms-toc-link" href="#phan-b">Phần B · Định lượng</a>
        <a class="ms-toc-link" href="#phan-c">Phần C · Nguồn dữ liệu</a>
        <a class="ms-toc-link" href="#phan-d">Phần D · Quy trình 10 bước</a>
        <a class="ms-toc-link" href="#phan-e">Phần E · Tài liệu tham khảo</a>
    </div>
    """,
    unsafe_allow_html=True,
)

ov = get_verified_overview_metrics()
st_info = ov["status"]
lic_summary = get_license_summary_dict()

k1, k2, k3, k4 = st.columns(4)
render_kpi_card(
    k1,
    "Bản nhạc Clean-Tags (Đã xác minh)",
    f"{ov['total_metadata_tracks']:,}",
    f"{ov['total_artists']:,} nghệ sĩ · 195 nhãn (MTG-Jamendo)",
)
render_kpi_card(
    k2,
    "Giấy phép Hợp lệ vs Giao Clean-Tags",
    f"{ov['eligible_license_count']:,} / 36,664",
    f"Tổng {ov['license_entries_total']:,} bản ghi giấy phép · chênh 64 IDs ngoài clean-tags",
)
render_kpi_card(
    k3,
    "Ứng viên Pilot (Bucket 10)",
    f"{ov['pilot_candidates_count']}",
    "Train 211 · Validation 61 · Test 77 (chưa có tệp .tar)",
)
render_kpi_card(
    k4,
    "Audio Giải mã & Mô hình MTG",
    f"{ov['successfully_decoded_audio']}",
    f"MTG Audio: {get_ui_status_meta(st_info.audio_status, 'vi')['label']} · Mô hình Production: {get_ui_status_meta('NOT_TRAINED', 'vi')['label']}",
)

ctrl_l, ctrl_r = st.columns([3, 2])
with ctrl_l:
    search_query = st.text_input(
        "Tìm nhanh câu hỏi theo từ khóa (ví dụ: timbre, MFCC, PCA, K-Means, F1, license...)",
        value="",
        key="faq_search_input",
    ).strip().lower()
with ctrl_r:
    st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
    expand_all = st.toggle("Mở rộng toàn bộ câu hỏi Phần A & B", value=False, key="faq_expand_all")

# ==============================================================================
# PHẦN A — CÂU HỎI ĐỊNH TÍNH
# ==============================================================================
st.markdown('<div id="phan-a"></div>', unsafe_allow_html=True)
st.markdown("## Phần A — Câu hỏi Định tính (Qualitative Analysis)")
st.info(
    "Phần này giải thích bản chất diễn giải, cảm nhận âm nhạc và ngữ cảnh nghệ thuật. "
    "Các nhận xét định tính được tách bạch rõ ràng khỏi bằng chứng thống kê định lượng nhằm tránh suy diễn chủ quan tuyệt đối.",
    icon="🎼",
)

qual_filtered = [
    q
    for q in QUALITATIVE_QUESTIONS
    if not search_query
    or search_query in f"{q.question} {q.answer} {q.example} {q.evidence_distinction}".lower()
]
if not qual_filtered:
    render_empty_state("Không tìm thấy câu hỏi phù hợp", "Không có câu hỏi định tính nào khớp với từ khóa đang lọc.", action_hint="Thử từ khóa ngắn hơn hoặc xóa bộ lọc tìm kiếm.")
else:
    for idx, q in enumerate(qual_filtered):
        with st.expander(f"[{q.qid}] {q.question}", expanded=expand_all or idx == 0):
            st.markdown(q.answer)
            st.markdown(f"**Ví dụ minh họa thực tế:** {q.example}")
            st.markdown(f"**Phân biệt định tính & bằng chứng định lượng:** {q.evidence_distinction}")
            _render_citations(q.citation_ids)

_render_back_to_top()
st.divider()

# ==============================================================================
# PHẦN B — CÂU HỎI ĐỊNH LƯỢNG
# ==============================================================================
st.markdown('<div id="phan-b"></div>', unsafe_allow_html=True)
st.markdown("## Phần B — Câu hỏi Định lượng (Quantitative Analysis)")
st.info(
    "Mỗi khái niệm định lượng bên dưới đi kèm công thức toán học chính xác, giải thích đầy đủ từng biến số, "
    "liên kết trực tiếp tới mã nguồn MusicScope AI và ghi chú rõ giới hạn hiện hành (chưa có huấn luyện hay đánh giá trên audio MTG-Jamendo thật).",
    icon="📐",
)

quant_filtered = [
    q
    for q in QUANTITATIVE_QUESTIONS
    if not search_query
    or search_query in f"{q.question} {q.answer} {q.module_link} {q.evidence_note}".lower()
]
if not quant_filtered:
    render_empty_state("Không tìm thấy câu hỏi phù hợp", "Không có câu hỏi định lượng nào khớp với từ khóa đang lọc.", action_hint="Thử từ khóa ngắn hơn hoặc xóa bộ lọc tìm kiếm.")
else:
    for idx, q in enumerate(quant_filtered):
        with st.expander(f"[{q.qid}] {q.question}", expanded=expand_all or idx == 0):
            st.markdown(q.answer)
            st.markdown("**Công thức toán học:**")
            st.latex(q.latex_formula)
            st.markdown("**Ý nghĩa các biến trong công thức:**")
            var_lines = "\n".join(f"- ${var_sym}$: {var_desc}" for var_sym, var_desc in q.variables_explanation)
            st.markdown(var_lines)
            st.markdown(f"**Mô-đun & trang liên quan trong MusicScope AI:** `{q.module_link}`")
            st.caption(f"Trạng thái bằng chứng hiện tại: {q.evidence_note}")
            _render_citations(q.citation_ids)

_render_back_to_top()
st.divider()

# ==============================================================================
# PHẦN C — NGUỒN DỮ LIỆU NGHIÊN CỨU
# ==============================================================================
st.markdown('<div id="phan-c"></div>', unsafe_allow_html=True)
st.markdown("## Phần C — Nguồn Dữ liệu Nghiên cứu, Giấy phép & Giới hạn Truy cập")

tab_meta, tab_lic, tab_audio, tab_synth = st.tabs(
    [
        "1. MTG-Jamendo & Đối chiếu Số lượng",
        "2. Giấy phép Creative Commons",
        "3. Tình trạng Truy cập Audio (BLOCKED)",
        "4. Giới hạn Dữ liệu Tổng hợp",
    ]
)

with tab_meta:
    st.markdown(
        f"""
        **Nguồn chính thức:** Tập dữ liệu **MTG-Jamendo** do **{DATA_SOURCE_FACTS['developer_unit']}**,
        **{DATA_SOURCE_FACTS['university']}** ({DATA_SOURCE_FACTS['location']}) phát triển và công bố tại
        [`{DATA_SOURCE_FACTS['official_repo']}`]({DATA_SOURCE_FACTS['official_repo']})
        (phiên bản đối chiếu commit `{DATA_SOURCE_FACTS['pinned_commit']}`).

        - **Siêu dữ liệu clean-tags (`raw_30s_cleantags_50artists.tsv`):** `55.609` tracks, `3.565` nghệ sĩ duy nhất, `195` tags (`95` genre, `41` instrument, `59` mood/theme).
        - **Hồ sơ giấy phép (`audio_licenses.txt`):** `55.701` audio license records tổng cộng, trong đó **`36.728`** bản ghi đủ điều kiện theo bộ lọc giấy phép phi thương mại (`ELIGIBLE`).
        - **Giao giữa giấy phép hợp lệ và clean-tags metadata:** **`36.664`** track IDs đủ điều kiện xuất hiện trong tập `55.609` tracks.
        """
    )
    st.success(
        "**Giải thích chính xác chênh lệch 64 track IDs (`36.728` vs `36.664`):** "
        "`36.728` là số bản ghi giấy phép đủ điều kiện trên toàn bộ `55.701` audio-license records trong `audio_licenses.txt`, "
        "còn `36.664` là số track đủ điều kiện đồng thời nằm trong bảng `raw_30s_cleantags_50artists.tsv` gồm `55.609` tracks "
        "(có `92` track IDs trong `audio_licenses.txt` không thuộc tập `clean-tags`, gồm `64` track mang giấy phép hợp lệ và `28` track không đạt bộ lọc giấy phép). "
        "Sự chênh lệch `64` track IDs là hệ quả tự nhiên của hai phạm vi lọc khác nhau, **không phải lỗi dữ liệu**.",
        icon="✅",
    )

    scope_df = pd.DataFrame(
        [
            {"Mốc đối chiếu": "1. Tổng bản ghi audio_licenses.txt", "Số lượng": int(DATA_SOURCE_FACTS["total_license_records"])},
            {"Mốc đối chiếu": "2. Tracks clean-tags (50artists)", "Số lượng": int(DATA_SOURCE_FACTS["total_cleantags_tracks"])},
            {"Mốc đối chiếu": "3. Bản ghi giấy phép đủ điều kiện", "Số lượng": int(DATA_SOURCE_FACTS["eligible_license_records"])},
            {"Mốc đối chiếu": "4. Đủ điều kiện giao clean-tags", "Số lượng": int(DATA_SOURCE_FACTS["eligible_clean_tracks"])},
            {"Mốc đối chiếu": "5. Ứng viên Pilot (Bucket 10)", "Số lượng": int(DATA_SOURCE_FACTS["pilot_candidates"])},
            {"Mốc đối chiếu": "6. Audio thật đã giải mã cục bộ", "Số lượng": int(DATA_SOURCE_FACTS["verified_audio_tracks"])},
        ]
    )
    render_plotly_chart(
        bar_distribution(
            scope_df,
            "Mốc đối chiếu",
            "Số lượng",
            "Đối chiếu Phạm vi Siêu dữ liệu, Giấy phép Hợp lệ & Khả dụng Audio",
            "Mốc kiểm toán MTG-Jamendo",
            "Số lượng bản ghi / bản nhạc",
            caption="Số liệu kiểm chứng trực tiếp từ reports/license_audit.md và reports/metadata_audit.md",
            horizontal=True,
        ),
        key="faq_scope_chart",
    )
    _render_citations(("mtg_repo", "upf_mtg", "mtg_pages"))

with tab_lic:
    st.markdown(
        """
        Không được mặc định toàn bộ MTG-Jamendo là miễn phí sử dụng không điều kiện. Siêu dữ liệu công bố theo **CC BY-NC-SA 4.0**,
        còn từng bản nhạc tuân theo giấy phép Creative Commons riêng trong `audio_licenses.txt`:
        - **Nhóm đủ điều kiện nghiên cứu (`ELIGIBLE` — 36.728 bản ghi / 65,94%):** `CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA`.
        - **Nhóm bị loại theo chính sách thận trọng (`EXCLUDED / REQUIRES_REVIEW` — 18.973 bản ghi / 34,06%):** `CC BY-NC-ND` (15.584), `CC BY-ND` (3.303) và `Other / License Art Libre` (86).
        - **Nghĩa vụ bắt buộc:** Luôn ghi công tác giả/bài hát (**Attribution**), tôn trọng điều kiện **ShareAlike** khi áp dụng, và giới hạn ở nghiên cứu học thuật **phi thương mại** với các giấy phép `NC`.
        """
    )

    if lic_summary:
        lic_rows = []
        eligible_cats = {"CC BY", "CC BY-SA", "CC BY-NC", "CC BY-NC-SA"}
        for cat, cnt in lic_summary.items():
            lic_rows.append(
                {
                    "Giấy phép": cat,
                    "Số bản ghi": int(cnt),
                    "Quyết định": "HỢP LỆ (ELIGIBLE)" if cat in eligible_cats else "LOẠI / CẦN RÀ SOÁT (ND/Other)",
                }
            )
        lic_chart_df = pd.DataFrame(lic_rows).sort_values("Số bản ghi", ascending=True)
        fig_lic = px.bar(
            lic_chart_df,
            x="Số bản ghi",
            y="Giấy phép",
            color="Quyết định",
            orientation="h",
            text_auto=True,
            color_discrete_map={
                "HỢP LỆ (ELIGIBLE)": "#14B8A6",
                "LOẠI / CẦN RÀ SOÁT (ND/Other)": "#FB7185",
            },
        )
        fig_lic.update_xaxes(title_text="Số lượng bản ghi trong audio_licenses.txt")
        fig_lic.update_yaxes(title_text="Loại giấy phép Creative Commons")
        apply_scientific_theme(
            fig_lic,
            "Phân bố Giấy phép Creative Commons Theo Chính sách Lọc Dự án",
            "Tổng 55.701 bản ghi (36.728 Hợp lệ; 18.973 Loại bỏ điều khoản ND & Khác)",
        )
        render_plotly_chart(fig_lic, key="faq_license_chart")

    st.dataframe(pd.DataFrame(LICENSE_POLICY_ROWS), width="stretch", hide_index=True)
    _render_citations(("cc_by_nc_sa", "mtg_repo"))

with tab_audio:
    render_status_panel(
        "AUDIO_MISSING",
        "AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS",
        "Siêu dữ liệu MTG-Jamendo đã được xác minh đầy đủ, nhưng kho âm thanh gốc phục vụ Pilot hiện chưa tải được cục bộ.",
        technical_badge=get_ui_status_meta("AUDIO_MISSING", "vi")["label"],
    )
    a1, a2, a3, a4 = st.columns(4)
    render_kpi_card(a1, "Ứng viên Pilot Đề xuất", "349", "Train 211 · Val 61 · Test 77")
    render_kpi_card(a2, "Audio Files Đã Giải nén", "0", "Archive .tar chưa có trên đĩa")
    render_kpi_card(a3, "Track Audio MTG Xác minh", "0", "MTG audio decoding: Chưa thực hiện")
    render_kpi_card(a4, "Huấn luyện Production (MTG)", "Chưa thực hiện", "models/trained/ hoàn toàn trống")

    poc_st = get_canonical_poc_model_status("gtzan")
    poc_runtime_vi = (
        "đang khả dụng cục bộ cho Trang `08`, `09`, `10`"
        if poc_st["available"]
        else "hiện **CHƯA KÈM TRONG BẢN TRIỂN KHAI NÀY** (bị loại khỏi Git công khai theo `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`; hệ thống giữ nguyên trạng thái không khả dụng và không fallback về mô hình cũ)"
    )
    st.markdown(
        f"""
        Các rào cản truy cập thực tế đã được ghi nhận tại `reports/PHASE2_FINAL_REPORT.md`, `PHASE2_1_FINAL_REPORT.md` và `PHASE2_2_FINAL_REPORT.md`:
        1. **Các đường dẫn CDN chính thức** (`cdn.freesound.org` và chuyển hướng từ `essentia.upf.edu`) trả về **`HTTP 403`**.
        2. **Google Drive IDs trong tệp chính thức (`_gids.txt`)** trả về **`HTTP 404`**, và kho MTG đã tắt tùy chọn `--from gdrive`.
        3. **Zenodo record `10.5281/zenodo.3826813`** chỉ cung cấp `data.zip` (`34,9 MB` metadata archive), **không chứa archive âm thanh cần thiết**.
        4. **Trạng thái thực thi hiện tại:** Kho **MTG-Jamendo**, **FMA Small** và **MagnaTagATune (`HOLD`)** đều có **`0`** tệp audio cục bộ và chưa huấn luyện mô hình production (`models/trained/` trống). Riêng **GTZAN** (`984` bản ghi sạch theo Schema v2) được dùng tách biệt làm **Internal POC (`INTERNAL_POC_ONLY`, định danh chuẩn `{poc_st['canonical_model_id']}`)** tại `models/experiments/gtzan_v2/` ({poc_runtime_vi}). Dự án tuyệt đối không vượt rào hay tải audio từ nguồn mirror không xác minh bản quyền.
        """
    )
    st.dataframe(pd.DataFrame(AUDIO_ACCESS_ROWS), width="stretch", hide_index=True)
    _render_citations(("mtg_repo", "mtg_pages", "upf_mtg"))

with tab_synth:
    render_synthetic_warning_banner()
    st.markdown(
        """
        Bộ dữ liệu tổng hợp `data/synthetic/synthetic_audio_features.parquet` (`240` bản ghi mô phỏng tách biệt nghệ sĩ) được thiết kế tách biệt hoàn toàn với dữ liệu thật để phục vụ ba mục đích duy nhất:
        - Kiểm chứng giao diện trực quan và biểu đồ Plotly trên các trang `03` đến `09` khi kho âm thanh thật đang bị chặn.
        - Thực thi bộ kiểm thử đơn vị và tích hợp (`pytest`) nhằm bảo đảm đường ống thống kê, PCA, K-Means và phân loại không chứa lỗi logic hay rò rỉ dữ liệu.
        - Minh họa thuật toán cho người dùng trải nghiệm tương tác trước khi mở khóa kho `.tar` hợp lệ.

        **Ranh giới khoa học bắt buộc:** Dữ liệu tổng hợp **không đại diện cho âm thanh MTG-Jamendo thực tế**, **không được dùng làm bằng chứng kết quả nghiên cứu thực nghiệm**, luôn mang nhãn cảnh báo nổi bật và bị hàm `save_verified_model_bundle()` chặn không cho lưu vào `models/trained/`.
        """
    )

_render_back_to_top()
st.divider()

# ==============================================================================
# PHẦN D — QUY TRÌNH NGHIÊN CỨU
# ==============================================================================
st.markdown('<div id="phan-d"></div>', unsafe_allow_html=True)
st.markdown("## Phần D — Quy trình Nghiên cứu 10 Giai đoạn & Trạng thái Thực thi")
st.markdown(
    "Chuỗi quy trình đầy đủ từ siêu dữ liệu tới kết luận nghiên cứu. Các bước **Audio Feature Extraction**, "
    "**Clustering / Classification** và **Model Evaluation** trên dữ liệu âm thanh MTG-Jamendo thật đều được đánh dấu **CHƯA THỂ THỰC HIỆN / ĐANG BỊ CHẶN**."
)

render_plotly_chart(research_pipeline_diagram(RESEARCH_PIPELINE_STAGES), key="faq_pipeline_diagram")

left_col, right_col = st.columns(2)
for idx, stage in enumerate(RESEARCH_PIPELINE_STAGES):
    target_col = left_col if idx < 5 else right_col
    css_cls = {"done": "ms-stage-done", "partial": "ms-stage-partial", "blocked": "ms-stage-blocked"}[stage.status_code]
    pill_cls = {"done": "ms-pill-ok", "partial": "ms-pill-warn", "blocked": "ms-pill-block"}[stage.status_code]
    sem_prefix = {"done": "Hoàn thành ✓", "partial": "Một phần ◐", "blocked": "Chưa khả dụng ✕"}[stage.status_code]
    card_html = (
        f'<div class="ms-stage-card {css_cls}">'
        f'<span class="ms-pill {pill_cls}">{sem_prefix} · Bước {stage.step_no} · {html.escape(stage.status_label_vi)}</span>'
        f'<div class="ms-stage-title">{html.escape(stage.name)}</div>'
        f'<div class="ms-stage-desc">{html.escape(stage.summary)}<br>'
        f'<small style="color:#94A3B8;">Đầu ra / Kiểm chứng: {html.escape(stage.verified_output)}</small></div>'
        f"</div>"
    )
    target_col.markdown(card_html, unsafe_allow_html=True)

_render_back_to_top()
st.divider()

# ==============================================================================
# PHẦN E — TÀI LIỆU THAM KHẢO
# ==============================================================================
st.markdown('<div id="phan-e"></div>', unsafe_allow_html=True)
st.markdown("## Phần E — Tài liệu Tham khảo Học thuật & Kỹ thuật Chính thức")
st.caption(
    "Mọi đường dẫn bên dưới đều là nguồn chính thức được trích dẫn ngay dưới từng câu hỏi và mục dữ liệu liên quan. "
    "Lưu ý kỹ thuật: các máy chủ học thuật như UPF (`upf.edu`) có thể chặn HTTP client tự động (`HTTP 403`) nhưng vẫn là trang định danh chính thức của nhóm MTG."
)

ref_rows = [
    {
        "STT": idx + 1,
        "Tài liệu / Nguồn": ref.title,
        "Nhóm": ref.category,
        "Tổ chức": ref.organization,
        "Đường dẫn chính thức": ref.url,
        "Vai trò trong MusicScope AI": ref.description,
    }
    for idx, ref in enumerate(REFERENCE_SOURCES)
]
st.dataframe(
    pd.DataFrame(ref_rows),
    width="stretch",
    hide_index=True,
    column_config={
        "Đường dẫn chính thức": st.column_config.LinkColumn("Đường dẫn chính thức", display_text="Mở tài liệu ↗"),
    },
)

with st.expander("Danh sách liên kết nguyên văn đầy đủ (Dễ sao chép & đối chiếu)", expanded=False):
    md_links = "\n".join(
        f"{idx + 1}. **{ref.title}** — [{ref.url}]({ref.url})  \n   *{ref.organization}*: {ref.description}"
        for idx, ref in enumerate(REFERENCE_SOURCES)
    )
    st.markdown(md_links)

_render_back_to_top()
