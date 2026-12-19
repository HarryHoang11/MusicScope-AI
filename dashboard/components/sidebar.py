"""Thanh điều hướng Sidebar và thông tin quản trị nguồn dữ liệu bằng tiếng Việt."""

from __future__ import annotations

import streamlit as st
from streamlit.errors import StreamlitAPIException

from src.i18n.vi import COMMON, NAV_PAGES, translate_runtime_status
from src.services.analytics_service import get_status_snapshot
from src.services.backup_dataset_service import get_backup_feature_status_map, get_canonical_poc_model_status


def render_sidebar() -> None:
    """Hiển thị thanh bên chứa liên kết điều hướng tiếng Việt và trạng thái quản trị dữ liệu."""
    st_info = get_status_snapshot()
    aud_vi = translate_runtime_status(st_info.audio_status)
    gtzan_feat = get_backup_feature_status_map().get("gtzan", {})
    gtzan_model = get_canonical_poc_model_status("gtzan")
    gtzan_cnt = int(gtzan_feat.get("extracted_count", 0)) if gtzan_feat.get("cache_available") else 0
    model_lbl = "Khả dụng (POC)" if gtzan_model.get("available") else "Không kèm trên Cloud"
    with st.sidebar:
        st.markdown(f"### {COMMON['brand_title']}")
        st.caption(COMMON["brand_subtitle"])
        st.divider()
        st.markdown(f"**{COMMON['sidebar_nav_header']}**")
        # Khi chạy qua `streamlit run app.py` (multipage đầy đủ), dùng st.page_link tiếng Việt;
        # Khi chạy cô lập từng file pages/*.py trong AppTest, fallback sang danh sách điều hướng Markdown.
        try:
            for script_path, icon, label in NAV_PAGES:
                st.page_link(script_path, label=label, icon=icon, width="stretch")
        except StreamlitAPIException:
            for _, icon, label in NAV_PAGES:
                st.markdown(f"- {icon} {label}")
        st.divider()
        st.markdown(f"**{COMMON['sidebar_gov_header']}**")
        st.markdown(
            f"- Nguồn dữ liệu: MTG-Jamendo (`cafd8e20c2`)\n"
            f"- Tổng số bản nhạc siêu dữ liệu: `{st_info.metadata_tracks_count:,}`\n"
            f"- Giấy phép hợp lệ: `{st_info.license_eligible_count:,}`\n"
            f"- Ứng viên Pilot (bucket 10): `{st_info.pilot_candidates_count:,}`\n"
            f"- Tệp audio MTG cục bộ: `{st_info.local_audio_files_count}` (`{aud_vi}`)\n"
            f"- GTZAN Cache v2: `{gtzan_cnt}` đặc trưng sạch (`INTERNAL_POC_ONLY`)\n"
            f"- Model `{gtzan_model['canonical_model_id']}`: `{model_lbl}`"
        )
        st.divider()
    with st.expander("Thông tin tuân thủ & Giấy phép", expanded=False):
        st.info(COMMON["sidebar_compliance"], icon="🛡️")
    st.caption(COMMON["footer_text"])
