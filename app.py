"""MusicScope AI — Trang chủ Điều hành Nền tảng Phân tích Âm nhạc Khoa học."""

from __future__ import annotations

import streamlit as st

from dashboard.components.metrics import render_kpi_card
from dashboard.components.sidebar import render_sidebar
from dashboard.components.status import render_page_header
from dashboard.theme import inject_theme
from src.i18n.vi import COMMON, PAGE_TEXT, translate_runtime_status
from src.services.analytics_service import get_verified_overview_metrics
from src.services.backup_dataset_service import get_canonical_poc_model_status

txt = PAGE_TEXT["home"]
st.set_page_config(
    page_title=f"{txt['page_title']} | MusicScope AI",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()
render_sidebar()
render_page_header(txt["hero_title"], txt["hero_sub"])

overview = get_verified_overview_metrics()
st_info = overview["status"]
gtzan_poc = get_canonical_poc_model_status("gtzan")

c1, c2, c3, c4 = st.columns(4)
render_kpi_card(c1, "Bản nhạc Siêu dữ liệu (Đã xác minh)", f"{overview['total_metadata_tracks']:,}", "Siêu dữ liệu gốc MTG-Jamendo (50 artists)")
render_kpi_card(c2, "Nghệ sĩ Duy nhất (Đã xác minh)", f"{overview['total_artists']:,}", "Đã kiểm toán tập chia tách biệt nghệ sĩ")
render_kpi_card(c3, "Bản nhạc Giấy phép Hợp lệ", f"{overview['eligible_license_count']:,}", "Đã loại 18.973 bản nhạc ND / cần rà soát")
render_kpi_card(
    c4,
    "Audio Giải mã Cục bộ",
    f"{overview['successfully_decoded_audio']}",
    f"Ứng viên Pilot: {overview['pilot_candidates_count']} | {translate_runtime_status(st_info.audio_status)}",
)

st.markdown("## Điều hướng & Mức độ Sẵn sàng Các Mô-đun")
col_a, col_b = st.columns(2)
with col_a:
    st.markdown(
        """
        **Công cụ Siêu dữ liệu Đã Xác minh & Tín hiệu Tức thời (Khả dụng ngay)**
        - **01 · Tổng quan**: Phễu dữ liệu đã xác minh, chất lượng dữ liệu và toàn vẹn tập chia `split-0`.
        - **02 · Khám phá dữ liệu**: Khám phá tương tác 55.609 bản nhạc MTG-Jamendo, lọc theo nhãn/giấy phép/tập chia và xuất CSV hợp lệ.
        - **03 · Đặc trưng âm thanh**: Đặc tả 65 đặc trưng Librosa độc lập và chế độ xem trước dữ liệu tổng hợp có gắn nhãn.
        - **10 · Phân tích tệp âm thanh**: Tải lên tệp WAV/MP3/FLAC/OGG cục bộ để phân tích dạng sóng, phổ Mel và MFCC tức thời.
        - **Research & FAQ**: Câu hỏi định tính/định lượng, nguồn MTG-Jamendo, giới hạn audio & quy trình nghiên cứu học thuật.
        - **Listener Trends**: Thiết kế 3 tầng nguồn dữ liệu, kiểm định khảo sát ẩn danh Privacy by Design & phân tích hành vi (mô phỏng UI khi chưa có dữ liệu người nghe thật).
        - **Music Similarity**: Truy vấn bài hát tương đồng bằng Cosine / Euclidean / Manhattan / Mahalanobis, PCA 2D, Heatmap cục bộ và Radar (phân tích siêu dữ liệu tách biệt hoàn toàn với 65 đặc trưng tổng hợp).
        - **Research Reports**: Tự động tổng hợp 7 loại báo cáo khoa học (Markdown/HTML/PDF/CSV/JSON) và chạy pipeline 10 bước tái lập với dấu vết provenance đầy đủ.
        """
    )
with col_b:
    st.markdown(
        """
        **Mô-đun Nghiên cứu Phụ thuộc Audio Thật (Đang chờ Archive chính thức)**
        - **04 · Phân tích thống kê & 05 · Phân tích tương quan**: Thống kê mô tả, kiểm định chuẩn, Pearson/Spearman + hiệu chỉnh Benjamini–Hochberg FDR.
        - **06 · Phân cụm K-Means & 07 · Phân tích thành phần chính (PCA)**: Phân cụm không giám sát, Elbow/Silhouette, PCA 2D/3D, so sánh trước/sau.
        - **08 · Phân loại thể loại nhạc & 09 · Đánh giá mô hình**: Phân loại đa nhãn OVR không trùng nghệ sĩ và báo cáo đánh giá toàn diện.
        """
    )

poc_state_text = (
    "INTERNAL_POC_ONLY: GTZAN v2 POC available"
    if gtzan_poc["available"]
    else "CHƯA KÈM TRỌNG SỐ `model_bundle.joblib` TRÊN BẢN CLOUD CÔNG KHAI (Trang 10 chỉ trích xuất 65 đặc trưng DSP; không fallback về mô hình cũ)"
)
with st.expander("Trạng thái dữ liệu & giới hạn nghiên cứu", expanded=False):
    # Three-tier data architecture status bar
    # Tier 1 — Production: MTG-Jamendo audio BLOCKED
    # Tier 2 — Internal POC: GTZAN v2 single‑label POC
    # Tier 3 — Synthetic: Demo/test data only

    st.info(
    f"**Trạng thái nguồn âm thanh:**  \n"
    f"- **Sản xuất (Production):** `BLOCKED` — MTG‑Jamendo hiện chưa tải về được; "
    f"FMA Small (`0` tệp MP3 cục bộ) và MagnaTagATune (giữ bản quyền) chưa thể dùng huấn luyện mô hình đa nhãn sản xuất.  \n"
    f"- **Nội bộ POC (Internal POC):** `INTERNAL_POC_ONLY` — GTZAN v2 đã kiểm định & loại trùng theo Schema v2 "
    f"(`984` bản ghi sạch: `688` train / `148` val / `148` test) cho mô hình thí điểm đơn nhãn "
    f"**{gtzan_poc['canonical_model_id']}** — Trạng thái thực thi: **{poc_state_text}**.  \n"
    f"- **Mô phỏng (Synthetic/DEMO):** `DEMO_TEST_ONLY` — Tập dữ liệu tổng hợp cô lập (`240` bản ghi & tín hiệu 440Hz) tách biệt hoàn toàn với mọi phép huấn luyện/đánh giá mô hình thật.",
    icon="ℹ️",
)

with st.expander("🎯 Chế độ Thuyết trình Hội đồng — Luồng Demo 9 Bước (19/12/2026)", expanded=False):
    st.markdown(
        f"""
        1. **Giới thiệu (Introduction):** Nền tảng phân tích âm thanh khoa học **MusicScope AI** đặt chuẩn truy xuất provenance & chống rò rỉ dữ liệu.
        2. **Bài toán (Problem):** Khai phá đặc trưng âm thanh, kiểm định giả thuyết thống kê & phân loại thể loại nhạc từ tín hiệu số.
        3. **Nguồn dữ liệu (Trang 01 & 11):** Minh bạch `MTG-Jamendo` (`55.609` siêu dữ liệu, audio `BLOCKED`), `FMA Small` (`0` audio), `MagnaTagATune` (tạm giữ bản quyền) và `GTZAN` (`984` bản ghi sạch đã trích xuất bộ nhớ đệm v2, `INTERNAL_POC_ONLY`).
        4. **Pipeline Xử lý (Data Pipeline — Trang 01 & 03):** Loại `1.012` macOS sidecar, cách ly `jazz.00054` & cặp xung đột nhãn, loại `13` trùng lặp SHA-256, trích xuất `65` đặc trưng Librosa + Log-Mel `(64×128)` tách biệt nhãn/split.
        5. **Mô hình Học máy Chuẩn (Model — Trang 08):** Định danh duy nhất **`{gtzan_poc['canonical_model_id']}`** (`65F + 192d Log-Mel`) theo Validation Macro-F1 (`0.7772`), không rò rỉ dữ liệu chuẩn hóa/test và không fallback âm thầm sang mô hình cũ.
        6. **Đánh giá Khoa học (Evaluation — Trang 09):** Kết quả thí điểm cục bộ GTZAN v2 trên Test (`n=148`, `114/148` đúng): **Accuracy `0.7703`**, **Balanced Acc `0.7705`**, **Macro-F1 `0.7660`**, **Weighted-F1 `0.7659`**, **mAP `0.8265`**, CV 5-Fold Train+Val `0.7740 ± 0.0444` *(Trạng thái nạp hiện tại: `{poc_state_text}`)*.
        7. **Demo Trực tiếp (Live Demo — Trang 10):** Tải lên tệp `.wav`/`.mp3`/`.flac`/`.ogg` hợp lệ để trích xuất 65 đặc trưng DSP tức thời; suy luận GTZAN POC chỉ chạy khi `model_bundle.joblib` khả dụng.
        8. **Giới hạn Minh bạch (Limitations):** GTZAN chưa rõ bản quyền tái phân phối (`INTERNAL_POC_ONLY`), thiếu định danh nghệ sĩ thượng nguồn (chưa xác minh tách biệt nghệ sĩ và có `6` cặp cận trùng Layer-2 cắt chéo).
        9. **Hướng phát triển (Future Work):** Bổ sung kho âm thanh có bản quyền rõ ràng kèm `artist_id`, mở rộng đánh giá đa nhãn độc lập nghệ sĩ và kiểm thử tải thực tế.
        """
    )
st.divider()
st.caption(COMMON["footer_text"])
