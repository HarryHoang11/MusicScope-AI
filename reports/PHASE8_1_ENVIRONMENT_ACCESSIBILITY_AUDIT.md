# BÁO CÁO KIỂM TOÁN PHASE 8.1 — LINUX ENVIRONMENT, ACCESSIBILITY & RELEASE READINESS VERIFICATION

**Dự án:** MusicScope AI (`D:\CSA\MusicScope AI`)  
**Ngày kiểm toán:** 2026-11-28  
**Nhánh / HEAD cục bộ:** `main` / `c07a1d5fa40ed706fe791125a492735f943be88f`  
**`origin/main` từ `git ls-remote`:** `8211f8f7f4619f3440f94b7920f3f9f2e16ca90f` *(hai nhánh đang phân kỳ — KHÔNG tự động pull/push)*  
**Phân loại Cuối cùng (Section 11):** **`B — CONDITIONALLY VERIFIED`**  
**Trạng thái Cuối cùng:** **`PHASE8_1_COMPLETE — AWAITING OWNER REVIEW`**

---

## 1. Tóm tắt & Phát hiện Mới (Phase 8.1)

Phase 8.1 kiểm toán độc lập môi trường triển khai Linux, toàn bộ cấu trúc trợ năng Accessibility trên 15 tuyến đường, điều tra trực tiếp 2 phần tử input tại Trang 13, mở rộng trường hợp biên thống kê, tái kiểm chứng 5 báo cáo PDF, kiểm toán bảo mật/SHA-256 Phase 2 và trạng thái phát hành Git:

1. **Điều tra 2 input tại Trang 13 (`Music Similarity`) — Giải mã chính xác bằng DOM:**
   - Truy vấn Chrome Headless CDP đối với cả `8` phần tử `<input>` tại `/Music_Similarity` xác nhận **100% (`8/8`) đã có accessible name hợp lệ**, `0` input thiếu nhãn và `0` input dùng `placeholder` làm nhãn duy nhất: `2` nút `<input type="radio">` nằm bên trong `<label data-testid="stRadioOption">` (`hasWrapLabel=true`), `5` combobox của `st.multiselect`/`st.selectbox` có `aria-label` rõ ràng và `1` ô text input có `label[for]` + `aria-label`. Lý do Phase 8 từng báo `2` là vì bộ kiểm tra cũ bỏ sót cách bọc `<label><input></label>` của `st.radio`.
2. **Phát hiện 1 nút submit trong `<details>` thu gọn tại Trang 12 (`Listener Trends`):**
   - Kiểm tra DOM 15 tuyến ghi nhận nút `stBaseButton-secondaryFormSubmit` có `innerText == ""` khi `st.expander` đang đóng (`expanded=False`), nhưng kiểm tra trực tiếp cho thấy `textContent = "Kiểm định & Lưu tạm trong Phiên Hiện tại"` hợp lệ (`inCollapsedDetails=True`), không phải nút thiếu nhãn.
3. **Phát hiện & Sửa 1 lỗi nhảy cấp tiêu đề tại Trang `01_Overview.py`:**
   - Dòng 85 từng dùng `###` tạo cấu trúc `H1 -> H3` (`skippedHeadingTransitions=1`). Đã sửa tối thiểu sang `##` và xác nhận lại `OVERVIEW_HEADINGS_VERIFIED: ['H1', 'H2']` (`0` nhảy cấp trên cả `15/15` trang).
4. **Cải thiện hiển thị vòng focus bàn phím (`dashboard/theme.py`):**
   - Thử nghiệm `Tab` (8 bước tiến) và `Shift+Tab` (3 bước lùi) không phát hiện bẫy bàn phím, nhưng một số control Streamlit trước đó không có đường viền `:focus-visible` rõ nét. Đã bổ sung quy tắc `:focus-visible { outline: 2px solid #22D3EE !important; }` bảo toàn hoàn toàn bảng màu Dark-Navy.
5. **Trạng thái Git phân kỳ với Remote (`origin/main`):**
   - Xác minh thực tế `local HEAD = c07a1d5fa40ed706fe791125a492735f943be88f` trong khi `git ls-remote origin main` trả về `8211f8f7f4619f3440f94b7920f3f9f2e16ca90f`. Tuân thủ kỷ luật an toàn, không tự pull/push/merge.

---

## 2. Workstream A — Môi trường Linux Sạch (`NOT EXECUTED`)

- **Kiểm tra khả dụng thực tế:**
  - `wsl`: `The Windows Subsystem for Linux is not installed` -> **Không khả dụng**.
  - `docker`: `DOCKER_NOT_FOUND` -> **Không khả dụng**.
  - `py -0p`: Chỉ có Python `3.14` trên Windows (`C:\Users\Admin\AppData\Local\Python\pythoncore-3.14-64\python.exe`), chưa cài Python `3.12`.
- **Kết luận bắt buộc:** **`LINUX VALIDATION NOT EXECUTED`** (trung thực theo Section 4, không dùng kiểm tra tĩnh thay thế cho thực thi Linux thực tế).
- **Kiểm tra tĩnh hỗ trợ chuẩn bị Linux/Cloud (`Workstream F`):** `packages.txt` kết thúc `LF` (`libsndfile1`, `ffmpeg`), `requirements.txt` (`17` dòng) bao phủ mọi module nhập bằng AST, `requirements-lock.txt` (`104` dòng), `.streamlit/config.toml` chuẩn Dark-Navy, `0` import độc quyền Windows (`win32api`/`winreg`/`msvcrt`...), `0` đường dẫn ổ đĩa Windows hardcode trong runtime, và kiểm tra `16` đường dẫn tương đối kiểu POSIX khớp chữ hoa/thường trên đĩa (ngoại trừ mục danh sách upstream `'data/tag_map.json'` trong `OFFICIAL_METADATA_FILES`).

---

## 3. Workstream B — Accessibility Audit (15/15 Routes)

- **Cấu trúc ngữ nghĩa (`B1`):** Sau khi sửa Trang 01, `15/15` routes có đúng `1` thẻ `<h1>`, `0` nhảy cấp tiêu đề, `0` input thiếu accessible name thực tế, `0` input dùng placeholder thay nhãn, bảng có `<th>` / `[role="columnheader"]`.
- **Điều hướng bàn phím (`B2`):** `Tab` x8 qua `8` mục tiêu khác nhau và `Shift+Tab` x3 lùi đúng thứ tự (`keyboard_trap_detected=False`), expander đóng/mở được bằng `Space`, và đã bổ sung `:focus-visible` chuẩn Dark-Navy (`#22D3EE`).
- **Trình đọc màn hình (`B3`):** `NVDA` (`False`) và `JAWS` (`False`) không có sẵn trên máy -> **`SCREEN_READER_TEST_NOT_EXECUTED`**.

---

## 4. Workstream C & D — Statistical Edge Cases & PDF Regression

- **Biên thống kê ([`tests/validation/test_statistical_edge_cases_phase8_1.py`](../tests/validation/test_statistical_edge_cases_phase8_1.py)):** Bổ sung 4 test độc lập xác minh `NaN/Inf`, mẫu rỗng, `n=1` (`std=0`, CI từ chối an toàn), hai nhóm lệch kích thước (`n1=5, n2=20`), hai nhóm giống hệt nhau (`t=0, p=1.0, d=0, r_rb=0`), dual zero-variance (`ValueError`), ngoại lệ `1e9`, ma trận hiệp phương sai suy biến, đa cộng tuyến kiểm soát (`partial_r=None` khi dư lượng `0`), `BH-FDR` tại `p=0.0` và `p=1.0`, Cosine với vector `0`.
- **Hồi quy PDF & Đa định dạng ([`tests/validation/test_pdf_regression_phase8_1.py`](../tests/validation/test_pdf_regression_phase8_1.py)):** Mở kiểm tra thực tế `5` báo cáo (`dataset_overview`, `descriptive_stats`, `music_similarity`, `listener_trends`, `comprehensive`): header `%PDF-1.4`, `%%EOF`, `/Title`/`/Author`, font Unicode, nhúng `/Subtype /Image`, khớp cỡ mẫu (`55,609` / `240`), bảng HTML/CSV/JSON/PDF nhất quán và xem trực quan ảnh chụp PNG ([sim_p1.png](file:///C:/Users/Admin/.gemini/antigravity/brain/8ba2abcb-3c62-44d6-8bd1-1f4c2c8d1fe5/scratch/phase8_1_verify/sim_p1.png), [sim_p4.png](file:///C:/Users/Admin/.gemini/antigravity/brain/8ba2abcb-3c62-44d6-8bd1-1f4c2c8d1fe5/scratch/phase8_1_verify/sim_p4.png), [sim_p5.png](file:///C:/Users/Admin/.gemini/antigravity/brain/8ba2abcb-3c62-44d6-8bd1-1f4c2c8d1fe5/scratch/phase8_1_verify/sim_p5.png)).

---

## 5. Workstream E — Security, Privacy & Phase 2 SHA-256 Integrity

- `SECRETS_IN_GIT_DIFF`: `[]` (không phát hiện token, key hay mật khẩu).
- `0` tích hợp Spotify, `0` thu thập PII trái phép, dữ liệu mô phỏng luôn mang nhãn cảnh báo rõ ràng, Audio Pilot giữ nguyên `BLOCKED` (`0/349`).
- **9/9 SHA-256 Phase 2 bất biến tuyệt đối:**
  - `reports/PHASE2_FINAL_REPORT.md`: `8a4b0c77cacfb55901a161810b91a2649c9e62d7d0db01538f239ab6d4963149`
  - `reports/PHASE2_1_FINAL_REPORT.md`: `107f9675714e91f5a64d57e18c5e8fb591d150ce6818646b9f612241fe0d7594`
  - `reports/PHASE2_2_FINAL_REPORT.md`: `db0a229d71ba2dedba5dd6ff5f28c55308d8e04894115ab365131d2aa42aaada`
  - `data/manifests/audio_licenses.csv`: `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d`
  - `data/manifests/pilot_candidates_proposed.csv`: `6510e528c8bcff4b4c64dac6dfcfcb50af9a56e5a0f5f5a01d26c3580d74de7d`
  - `data/splits/split_audit.json`: `b39a635146dcc88a41471af22a14222581fe531e7c859d099b973d62040403ad`
  - `data/metadata/metadata_catalog.parquet`: `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de`
  - `data/synthetic/synthetic_audio_features.parquet`: `aae1180fb0e6439e39aa710adfcd29a31f792015bd969755001e7f8afbe6ce2e`
  - `reports/archive_readiness_audit.json`: `2d4d40abba114aa0ccad418921e9688ef9ba046a67e874bdc5c65a95f938b4ed`

---

## 6. Kết quả Regression Cuối (`task-1646`) & Quy tắc Sửa lỗi

- **Sửa tối thiểu trong Phase 8.1:**
  1. [`pages/01_Overview.py`](../pages/01_Overview.py) dòng 85 (`###` -> `##`): sửa bỏ nhảy cấp tiêu đề `H1 -> H3`.
  2. [`dashboard/theme.py`](../dashboard/theme.py) dòng 131+: bổ sung `.stApp ...:focus-visible { outline: 2px solid #22D3EE !important; outline-offset: 2px !important; }`.
- **Kiểm thử tự động sau sửa cuối:**
  - `compileall -q app.py src dashboard pages tests`: Exit `0`.
  - `pip check`: `No broken requirements found.` (Exit `0`).
  - `.\.venv\Scripts\python.exe -m pytest -vv`: **`112 passed in 72.77s (0:01:12)`** (`0 failed`, `0 skipped`).

---

## 7. Hạn chế Còn Lại & Quyết định Dành cho Chủ Dự án

1. **Chưa chạy trên Linux thực tế (`LINUX VALIDATION NOT EXECUTED`)** và **chưa kiểm thử bằng trình đọc màn hình (`SCREEN_READER_TEST_NOT_EXECUTED`)** nên giữ nguyên mức đánh giá **`B — CONDITIONALLY VERIFIED`**.
2. **Phân kỳ Git:** `HEAD` cục bộ (`c07a1d5...`) khác với `origin/main` (`8211f8f...`), và working tree hiện mang thay đổi tích lũy từ các Phase 5–8.1 (chưa stage/commit).
3. Chủ dự án cần quyết định: (a) chạy nghiệm thu CI/container Linux Python 3.12 + NVDA thực tế nếu muốn nâng hạng lên `A — VERIFIED`, (b) xử lý đối chiếu `local` vs `origin/main` trước khi commit/push phát hành, và (c) cung cấp quyền tải `raw_30s_audio-10.tar` chính thức nếu muốn mở khóa huấn luyện audio thật.
