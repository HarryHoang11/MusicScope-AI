"""Trang 02: Trình Khám phá Siêu dữ liệu MTG-Jamendo Tương tác."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.components.backup_datasets import render_unified_canonical_panel
from dashboard.components.charts import render_plotly_chart
from dashboard.components.metrics import render_kpi_card
from dashboard.components.page_helpers import init_page
from dashboard.components.status import render_empty_state, render_provenance_summary
from src.i18n.vi import COMMON, PAGE_TEXT, translate_runtime_status
from src.services.unified_data_service import load_unified_mtg_catalog_view
from src.services.analytics_service import (
    export_table_with_provenance,
    filter_metadata_catalog,
    paginate_dataframe,
)
from src.visualization.plotly_charts import bar_distribution

txt = PAGE_TEXT["02"]
init_page(txt["page_title"], txt["hero_title"], txt["hero_sub"])

with st.spinner("Đang tải danh mục siêu dữ liệu hợp nhất..."):
    df_meta, _ = load_unified_mtg_catalog_view()

SPLIT_LABELS_VI = {
    "ALL": "Tất cả",
    "train": "train (Huấn luyện)",
    "validation": "validation (Kiểm định)",
    "test": "test (Đánh giá)",
    "unassigned": "Chưa gán split-0",
}
CAT_LABELS_VI = {
    "ALL": "Tất cả nhóm nhãn",
    "genre": "Thể loại nhạc (genre)",
    "instrument": "Nhạc cụ (instrument)",
    "mood/theme": "Cảm xúc / Chủ đề (mood/theme)",
}

with st.sidebar:
    st.markdown("### Bộ lọc Siêu dữ liệu")
    all_genres = sorted(df_meta["genre_tags"].loc[df_meta["genre_tags"] != ""].str.split("|").explode().unique().tolist())
    sel_genre = st.selectbox("Thể loại nhạc (Genre)", ["ALL", *all_genres], format_func=lambda v: "Tất cả thể loại" if v == "ALL" else v)
    sel_split = st.selectbox("Tập chia (split-0)", ["ALL", "train", "validation", "test", "unassigned"], format_func=lambda v: SPLIT_LABELS_VI.get(v, v))
    sel_cat = st.selectbox("Nhóm nhãn", ["ALL", "genre", "instrument", "mood/theme"], format_func=lambda v: CAT_LABELS_VI.get(v, v))
    lic_opts = ["ALL", "ELIGIBLE_ONLY", *sorted(df_meta["license_category"].unique().tolist())]
    sel_lic = st.selectbox(
        "Giấy phép Creative Commons",
        lic_opts,
        format_func=lambda v: "Tất cả giấy phép" if v == "ALL" else ("Chỉ giấy phép hợp lệ (Non-ND)" if v == "ELIGIBLE_ONLY" else v),
    )
    artist_q = st.text_input("Tìm kiếm Nghệ sĩ / Tên bài hát", placeholder="Nhập mã hoặc tên nghệ sĩ, tiêu đề...")

filtered = filter_metadata_catalog(df_meta, sel_genre, artist_q, sel_lic, sel_split, sel_cat)

c1, c2, c3, c4 = st.columns(4)
render_kpi_card(c1, "Bản nhạc Đang lọc", f"{len(filtered):,}", f"Trong tổng số {len(df_meta):,} bản nhạc")
render_kpi_card(c2, "Số lượng Nghệ sĩ", f"{filtered['artist_id'].nunique():,}", "Trong phạm vi đang lọc")
render_kpi_card(c3, "Bản nhạc Hợp lệ", f"{int((filtered['eligibility_decision'] == 'ELIGIBLE').sum()):,}", "Giấy phép CC cho phép trích xuất")
render_kpi_card(c4, "Bản nhạc Đa nhãn Thể loại", f"{int((filtered['n_genre_tags'] >= 2).sum()):,}", "Có từ 2 thể loại trở lên")

tabs = st.tabs(["Phân bố Dữ liệu", "Bảng Dữ liệu & Phân trang", "Xuất Dữ liệu Hợp lệ"])

with tabs[0]:
    if filtered.empty:
        render_empty_state(
            "Không có bản nhạc khớp bộ lọc",
            "Không tìm thấy bản ghi nào phù hợp với các tiêu chí đang chọn.",
            action_hint="Nới lỏng điều kiện thể loại, giấy phép hoặc từ khóa nghệ sĩ ở thanh điều khiển bên trái.",
        )
    else:
        t1, t2 = st.columns(2)
        with t1:
            g_top = (
                filtered["genre_tags"].loc[filtered["genre_tags"] != ""].str.split("|").explode()
                .value_counts().head(15).rename_axis("Thể loại").reset_index(name="Số lượng bản nhạc")
            )
            if not g_top.empty:
                render_plotly_chart(
                    bar_distribution(g_top, "Thể loại", "Số lượng bản nhạc", "Top 15 Thể loại Phổ biến (Theo bộ lọc)", "Thể loại nhạc", "Số lượng bản nhạc", horizontal=True),
                    key="de_genre",
                )
            i_top = (
                filtered["instrument_tags"].loc[filtered["instrument_tags"] != ""].str.split("|").explode()
                .value_counts().head(12).rename_axis("Nhạc cụ").reset_index(name="Số lượng bản nhạc")
            )
            if not i_top.empty:
                render_plotly_chart(
                    bar_distribution(i_top, "Nhạc cụ", "Số lượng bản nhạc", "Top 12 Nhãn Nhạc cụ", "Nhạc cụ", "Số lượng bản nhạc", horizontal=True),
                    key="de_inst",
                )
        with t2:
            m_top = (
                filtered["mood_theme_tags"].loc[filtered["mood_theme_tags"] != ""].str.split("|").explode()
                .value_counts().head(12).rename_axis("Cảm xúc / Chủ đề").reset_index(name="Số lượng bản nhạc")
            )
            if not m_top.empty:
                render_plotly_chart(
                    bar_distribution(m_top, "Cảm xúc / Chủ đề", "Số lượng bản nhạc", "Top 12 Nhãn Cảm xúc / Chủ đề", "Cảm xúc / Chủ đề", "Số lượng bản nhạc", horizontal=True),
                    key="de_mood",
                )
            ml_df = (
                filtered.loc[filtered["n_genre_tags"] > 0, "n_genre_tags"]
                .value_counts().sort_index().rename_axis("Số thể loại / bản nhạc").reset_index(name="Số lượng bản nhạc")
            )
            if not ml_df.empty:
                render_plotly_chart(
                    bar_distribution(ml_df, "Số thể loại / bản nhạc", "Số lượng bản nhạc", "Phân bố Số Thể loại Trên Mỗi Bản nhạc", "Số nhãn thể loại", "Số lượng bản nhạc"),
                    key="de_ml",
                )

        s1, s2, s3 = st.columns(3)
        with s1:
            sp_df = filtered["split"].value_counts().rename_axis("Tập chia").reset_index(name="Số lượng bản nhạc")
            render_plotly_chart(bar_distribution(sp_df, "Tập chia", "Số lượng bản nhạc", "Phân bố theo Tập chia", "Tập chia", "Số lượng bản nhạc"), key="de_sp")
        with s2:
            lc_df = filtered["license_category"].value_counts().rename_axis("Giấy phép").reset_index(name="Số lượng bản nhạc")
            render_plotly_chart(bar_distribution(lc_df, "Giấy phép", "Số lượng bản nhạc", "Phân bố Giấy phép CC", "Loại giấy phép CC", "Số lượng bản nhạc"), key="de_lc")
        with s3:
            art_top = filtered["artist_id"].value_counts().head(12).rename_axis("Mã nghệ sĩ").reset_index(name="Số lượng bản nhạc")
            render_plotly_chart(bar_distribution(art_top, "Mã nghệ sĩ", "Số lượng bản nhạc", "Top 12 Nghệ sĩ Có nhiều Bài nhất", "Mã nghệ sĩ", "Số lượng bản nhạc", horizontal=True), key="de_art")

with tabs[1]:
    page_size = st.selectbox("Số dòng mỗi trang", [25, 50, 100], index=1)
    total_pages = max(1, (len(filtered) + page_size - 1) // page_size)
    page_num = st.number_input("Trang số", min_value=1, max_value=total_pages, value=1, step=1)
    page_df, _ = paginate_dataframe(filtered, int(page_num), int(page_size))
    display_df = pd.DataFrame(
        {
            "Mã bản nhạc": page_df["track_id"],
            "Mã nghệ sĩ": page_df["artist_id"],
            "Tên bản nhạc": page_df["track_title"],
            "Nghệ sĩ": page_df["artist_name"],
            "Nhãn (Tags gốc)": (
                page_df["genre_tags"].fillna("")
                + page_df["instrument_tags"].apply(lambda s: f" | nhạc cụ:{s}" if s else "")
                + page_df["mood_theme_tags"].apply(lambda s: f" | cảm xúc:{s}" if s else "")
            ),
            "Tập chia": page_df["split"],
            "Trạng thái giấy phép": page_df["license_status"] + " (" + page_df["license_category"] + ")",
        }
    )
    st.caption(f"Đang hiển thị trang {int(page_num)} / {total_pages} ({len(filtered):,} bản nhạc khớp điều kiện).")
    st.dataframe(display_df, width="stretch", hide_index=True)

with tabs[2]:
    licensed_only = filtered[filtered["eligibility_decision"] == "ELIGIBLE"].copy()
    st.info(
        f"Chức năng xuất dữ liệu chỉ bao gồm **{len(licensed_only):,}** bản nhạc đủ điều kiện giấy phép (`ELIGIBLE` Non-ND Creative Commons). "
        "Các bản nhạc có giấy phép `ND` / `REQUIRES_REVIEW` tự động bị loại trừ.",
        icon="📄",
    )
    if st.button("Chuẩn bị Tệp CSV Siêu dữ liệu Hợp lệ", disabled=licensed_only.empty):
        export_cols = ["track_id", "artist_id", "track_title", "artist_name", "genre_tags", "instrument_tags", "mood_theme_tags", "split", "license_category", "license_url"]
        csv_bytes, prov, _, _ = export_table_with_provenance(
            licensed_only[export_cols],
            "licensed_metadata_export",
            data_status=translate_runtime_status("METADATA_VERIFIED"),
            source_dataset="MTG-Jamendo Metadata (CC BY-NC-SA 4.0)",
        )
        st.success(COMMON["export_success"], icon="✅")
        st.download_button("Tải xuống Tệp CSV", data=csv_bytes, file_name="musicscope_licensed_metadata.csv", mime="text/csv")
        render_provenance_summary(
            "Thông tin Nguồn gốc Tệp Xuất",
            prov,
            download_filename="licensed_metadata_provenance.json",
            download_key="exp02_prov_dl",
        )

st.divider()
render_unified_canonical_panel()
