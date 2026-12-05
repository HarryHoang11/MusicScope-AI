# BÁO CÁO KIỂM TOÁN TRIỂN KHAI RESEARCH & FAQ — MUSIC SCOPE AI

**Ngày kiểm toán:** 2026-11-28  
**Kết luận tổng thể (Section 13):** **`B — PARTIALLY COMPLETE`**  
*(Toàn bộ mã nguồn, nội dung học thuật, công thức toán học, tích hợp i18n/sidebar/Plotly, tài liệu hóa và toàn bộ **71/71** kiểm thử tự động `pytest` đều đã triển khai đầy đủ và ĐẠT 100%; xếp mức **B** nhằm phản ánh trung thực 3 giới hạn xác minh ngoài hệ thống: Chrome DevTools MCP chưa kết nối được để kiểm tra pixel responsive trực tiếp trên trình duyệt, `https://www.upf.edu/web/mtg` trả `HTTP 403` với trình kiểm tra HTTP tự động, và kho âm thanh MTG-Jamendo thật vẫn đang `BLOCKED`).*

---

## 1. Danh sách Tệp đã Thêm và Sửa đổi

### A. Tệp đã thêm mới (`6` tệp)
1. `pages/11_Research_FAQ.py` — Trang Streamlit mới hiển thị trên sidebar với tên **`Research & FAQ — Câu hỏi và phương pháp nghiên cứu`** (mục lục nhanh `#top-research-faq`, `#phan-a`..`#phan-e`, lọc từ khóa, expanders, công thức `st.latex`, 4 tab Phần C, biểu đồ Plotly, sơ đồ quy trình 10 bước, trích dẫn ngay dưới nội dung và nút quay lại đầu trang).
2. `src/services/research_faq_content.py` — Mô-đun dữ liệu học thuật có cấu trúc (7 câu Định tính, 10 câu Định lượng kèm LaTeX & giải thích biến, số liệu nguồn MTG-Jamendo đối chiếu thực tế, bảng giấy phép CC, bảng chặn truy cập audio, quy trình 10 bước và 12 tài liệu tham khảo).
3. `docs/RESEARCH_FAQ.md` — Tài liệu Markdown tổng hợp đầy đủ nội dung Research & FAQ bằng tiếng Việt.
4. `tests/unit/test_research_faq.py` — Bộ kiểm thử tự động xác minh số lượng câu hỏi, số câu hoàn chỉnh (`>= 2`), công thức toán học, giải thích biến, đối khớp dữ liệu thật (`55.609` / `36.728` / `36.664` / `64` / `349` = `211/61/77` / `0`), chống ngụy tạo và chạy độc lập `AppTest` cho `pages/11_Research_FAQ.py`.
5. `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md` — Báo cáo kiểm toán triển khai (tệp này).
6. `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json` — Bản kiểm toán có cấu trúc JSON.

### B. Tệp đã sửa đổi (`10` tệp)
1. `src/i18n/vi.py` — Bổ sung `pages/11_Research_FAQ.py` (`Research & FAQ — Câu hỏi và phương pháp nghiên cứu`) vào `NAV_PAGES` và khóa `"11"` vào `PAGE_TEXT` (không tạo hệ thống dịch thứ hai).
2. `dashboard/theme.py` — Bổ sung các lớp CSS Dark-Navy responsive (`@media (max-width: 768px)`, `.ms-toc-bar`, `.ms-toc-link`, `.ms-stage-card`, `.ms-cite-box`, `.ms-back-top`).
3. `src/visualization/plotly_charts.py` — Bổ sung `research_pipeline_diagram()` vẽ sơ đồ 10 giai đoạn tương tác dùng chung theme `apply_scientific_theme`.
4. `app.py` — Thêm 1 dòng giới thiệu trang `Research & FAQ` trong phần điều hướng Trang chủ.
5. `README.md` — Cập nhật cấu trúc `pages/` và thêm liên kết `[docs/RESEARCH_FAQ.md](docs/RESEARCH_FAQ.md)`.
6. `docs/USER_GUIDE.md` — Bổ sung hướng dẫn sử dụng mục `11` (`Research & FAQ — Câu hỏi và phương pháp nghiên cứu`).
7. `docs/RESEARCH_METHODOLOGY.md` — Bổ sung Mục 4 về kết hợp phương pháp Định tính, Định lượng và minh bạch giới hạn dữ liệu.
8. `docs/DATA_DICTIONARY.md` — Làm rõ đặc tả âm học của `65` đặc trưng Librosa và bổ sung Mục 4 về đối chiếu `audio_licenses.csv` (`36.728`) vs `metadata_catalog.parquet` (`36.664`, chênh `64` IDs).
9. `tests/unit/test_localization_vi.py` — Cập nhật kiểm định `len(NAV_PAGES) == 12`, `len(PAGE_TEXT) == 12` và nhãn trang 11.
10. `tests/dashboard/test_streamlit_smoke.py` — Thêm `pages/11_Research_FAQ.py` vào `ALL_SCRIPTS` kiểm thử `AppTest`.

---

## 2. Thống kê Nội dung Học thuật

| Hạng mục | Yêu cầu tối thiểu | Kết quả triển khai | Xác minh |
|---|---:|---:|---|
| Câu hỏi Định tính (Phần A) | `6` | **`7`** (`QUAL-01..07`, phủ đủ 6 chủ đề bắt buộc + 1 câu folksonomy) | ĐẠT (`>= 3` câu hoàn chỉnh/câu trả lời, có ví dụ & phân biệt định tính/định lượng) |
| Câu hỏi Định lượng (Phần B) | `8` (10 chủ đề bắt buộc) | **`10`** (`QUANT-01..10`, phủ đủ 10/10 chủ đề) | ĐẠT (`>= 3` câu hoàn chỉnh, công thức LaTeX chuẩn, giải thích đủ biến, gắn module `src/` & `pages/`) |
| Tài liệu tham khảo (Phần E) | `7` nguồn chính thức | **`12`** (`7` bắt buộc + `5` bổ sung thống kê/giấy phép/đánh giá) | `11` URL trả `HTTP 200`, `1` URL UPF trả `HTTP 403` với `urllib` tự động |
| Quy trình nghiên cứu (Phần D) | `10` giai đoạn | **`10`** giai đoạn kèm sơ đồ Plotly + thẻ trạng thái | ĐẠT (đánh dấu rõ Extraction & ML Training chưa thực hiện trên audio thật) |
| Nguồn & Giấy phép (Phần C) | Minh bạch tuyệt đối | **`4` tab** + `2` biểu đồ Plotly đối chiếu trực tiếp | Khớp 100% `55.609`, `3.565`, `195`, `55.701`, `36.728`, `36.664` (chênh `64`), `349` (`211/61/77`), `0` MP3 |

---

## 3. Kết quả Kiểm thử & Kiểm tra An toàn

- **Python compile check (`.\.venv\Scripts\python.exe -m compileall -q app.py src dashboard pages tests`):** Mã thoát **`0`** (không lỗi cú pháp).
- **Dependency consistency (`.\.venv\Scripts\python.exe -m pip check`):** **`No broken requirements found.`** (Mã thoát **`0`**).
- **Pytest toàn dự án (`.\.venv\Scripts\python.exe -m pytest -vv`, `task-1053`):** **`71 passed in 32.45s`** (`0 failed`, `0 skipped`):
  - Bao gồm toàn bộ `12` trang Streamlit (`app.py` + `pages/01..11`) chạy độc lập bằng `AppTest` không phát sinh ngoại lệ (`0` regression ở 10 trang cũ).
  - Kiểm thử riêng cho Page 11 (`test_research_faq.py` — 4 test functions): câu hỏi, số câu `>= 2`, LaTeX & biến số, khớp số liệu live Parquet/CSV, lọc từ khóa trực tiếp trên `AppTest`, tài liệu hướng dẫn và chặn ngụy tạo.
  - Kiểm thử triển khai Streamlit Cloud (`test_cloud_deployment_readiness.py`): vẫn đạt 100% (`packages.txt`, `requirements.txt`, không có import chỉ chạy trên Windows, clean Git clone fallback).
- **Kiểm tra an toàn & bất biến Phase 2:**
  - `git diff --name-only` trên toàn bộ bằng chứng Phase 2, Phase 2.1, Phase 2.2, `data/manifests/`, `data/metadata/`, `data/splits/`, `data/synthetic/`: **trống (`""`)** — bảo toàn nguyên vẹn 100%.
  - Quét secret trong 14 tệp sửa/thêm: **`0` phát hiện**.
  - `git diff --check`: **`0` lỗi whitespace**.
  - **Không commit, không push, không deploy** (chỉ tồn tại trên working tree).

---

## 4. Các Giới hạn Còn Tồn tại

1. **Kho âm thanh MTG-Jamendo thật vẫn bị chặn (`BLOCKED`):** Chưa có tệp `data/interim/raw_30s_audio-10.tar` (`0` tệp MP3 giải nén, `0` bản nhạc audio xác minh, giải mã audio thật chưa thực hiện, huấn luyện mô hình thật chưa thực hiện, `models/trained/` trống).
2. **Dữ liệu tổng hợp (`synthetic_audio_features.parquet`) chỉ minh họa giao diện:** Trang 03–09 khi bật xem trước chỉ dùng `240` bản ghi giả lập mang cảnh báo rõ ràng, không dùng làm bằng chứng khoa học thực nghiệm.
3. **Liên kết `https://www.upf.edu/web/mtg`:** Khi kiểm tra tự động bằng Python `urllib` trả về `HTTP 403 Forbidden` (tường lửa UPF từ chối script bot, nhất quán với kết quả ghi nhận ở Phase 2.2), nên chỉ có thể xác nhận đây là trang định danh học thuật chính thức thay vì HTTP 200 từ script.

---

## 5. Các Nội dung Chưa Thể Xác minh

1. **Kiểm tra hiển thị trực quan & kích thước màn hình trên Google Chrome thực tế (Desktop / Tablet / Mobile):** Tác nhân trình duyệt (`Chrome DevTools MCP`) báo không kết nối được vì không tìm thấy `DevToolsActivePort` (`Chrome` chưa bật remote debugging trên máy chủ). Do đó, bố cục responsive thực tế bằng mắt/đo DOM trên Chrome cửa sổ hẹp chưa được kiểm chứng trực tiếp; phần đã xác minh hiện tại là kiểm thử chạy thật không ngoại lệ qua `Streamlit AppTest` (`app.py` + `pages/11_Research_FAQ.py`) và kiểm tra quy tắc CSS `@media (max-width: 768px)` trong mã nguồn.
2. **Hiển thị thực tế sau khi bấm liên kết sidebar trong môi trường Chrome đa trang:** Cấu trúc `NAV_PAGES` trong `dashboard/components/sidebar.py` (`st.page_link`) đã được kiểm tra không lỗi cú pháp và khớp file đích bằng `pytest`; việc click trực tiếp trên giao diện trình duyệt Chrome chưa thể chạy do sự cố `DevToolsActivePort` nêu trên.
