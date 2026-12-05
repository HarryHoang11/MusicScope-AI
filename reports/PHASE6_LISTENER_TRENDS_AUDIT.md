# BÁO CÁO KIỂM TOÁN PHASE 6 — LISTENER TRENDS & MUSIC BEHAVIOR ANALYTICS (MUSIC SCOPE AI)

**Ngày kiểm toán:** 2026-11-28  
**Trạng thái cuối cùng:** **`PHASE6_LISTENER_TRENDS_COMPLETE — AWAITING OWNER REVIEW`**

---

## 1. Những Tính năng Đã Triển khai

1. **Trang Dashboard mới (`pages/12_Listener_Trends.py`):** Tích hợp trực tiếp vào sidebar qua `src/i18n/vi.py` với tên **`Listener Trends — Phân tích xu hướng và hành vi người nghe`**, giữ nguyên chủ đề Dark-Navy Modern Scientific Analytics.
2. **Gói mô-đun độc lập (`src/listener_analytics/`):**
   - `schemas.py`: Lược đồ `VOLUNTARY_SURVEY_SCHEMA` (không bắt buộc điền mọi trường tùy chọn) và `LISTENING_SESSION_SCHEMA`, kèm kiểm định schema, giá trị thiếu, bản ghi trùng lặp, dấu thời gian hợp lệ và giới hạn biên.
   - `privacy.py`: Thông báo đồng thuận & quyền riêng tư (`SURVEY_PRIVACY_NOTICE`), bộ quét phát hiện PII/email/SĐT/Spotify (`check_no_pii_or_spotify_leak`) và cơ chế xóa toàn bộ bản ghi theo mã ẩn danh (`delete_listener_records_by_id`).
   - `analytics.py`: 5 phân hệ tách biệt hoàn toàn với metadata MTG-Jamendo:
     - **A · `analyze_genre_preferences`**: Bar Chart, Donut Chart, Stacked Bar so sánh nhóm tham gia (tách khỏi phân bố tag kho nhạc).
     - **B · `analyze_listening_habits`**: Hourly Listening Heatmap (7×24), Weekly Listening Patterns, Listening Duration Distribution.
     - **C · `analyze_music_and_mood`**: Đối chiếu `self_reported_mood` với thể loại, `tempo_bpm` và `rms_mean`, kèm cảnh báo không chẩn đoán tâm lý và không suy diễn nhân quả.
     - **D · `segment_listeners`**: Phân nhóm phi định danh bằng **K-Means** hoặc **Hierarchical Clustering (Agglomerative)** + chiếu **PCA 2D** và chỉ số Silhouette.
     - **E · `analyze_music_trends`**: So sánh tỷ trọng thể loại theo tháng, biến động nửa đầu/nửa sau, mùa vụ theo khung giờ và chặn cứng dự báo tương lai (`INSUFFICIENT DATA`) khi thiếu chuỗi lịch sử thật đủ dài.
3. **Biểu đồ chuyên biệt (`src/visualization/listener_charts.py`):** Toàn bộ biểu đồ đều có tiêu đề tiếng Việt, chú thích, đơn vị đo, nguồn dữ liệu, trạng thái thật/mô phỏng và hướng dẫn cách đọc.
4. **Tài liệu hóa:** Đã tạo [docs/LISTENER_TRENDS_METHODOLOGY.md](file:///d:/CSA/MusicScope%20AI/docs/LISTENER_TRENDS_METHODOLOGY.md), [docs/LISTENER_DATA_DICTIONARY.md](file:///d:/CSA/MusicScope%20AI/docs/LISTENER_DATA_DICTIONARY.md) và cập nhật [README.md](file:///d:/CSA/MusicScope%20AI/README.md), [app.py](file:///d:/CSA/MusicScope%20AI/app.py), [docs/USER_GUIDE.md](file:///d:/CSA/MusicScope%20AI/docs/USER_GUIDE.md).

---

## 2. Nguồn Dữ liệu & Trạng thái Thực tế

| Nhóm nguồn dữ liệu | Vị trí / Cơ chế | Số bản ghi thật | Vai trò & Giới hạn |
|---|---|---:|---|
| **Nhóm 1: MTG-Jamendo Metadata** | `data/metadata/metadata_catalog.parquet` | `55.609` | **Có dữ liệu thật.** Chỉ dùng làm tham chiếu phân bố tag/nghệ sĩ của kho nhạc; không coi là lịch sử nghe của người dùng. |
| **Nhóm 2: Voluntary Listener Survey** | `data/listener_data/survey_records.*` (tách biệt) | `0` | Chưa thu thập thực tế (`INSUFFICIENT REAL LISTENER DATA`). Form trong trang chỉ lưu tạm phiên & cho phép xóa theo mã ẩn danh. |
| **Nhóm 3: Listening Session Records** | `data/listener_data/listening_sessions.*` | `0` | Chưa kết nối dữ liệu thật (`INSUFFICIENT REAL LISTENER DATA`). Tuyệt đối không lấy lịch sử hay đặc trưng Spotify. |
| **Bộ dữ liệu mô phỏng UI** | Sinh trong bộ nhớ `generate_synthetic_listener_demo()` | `120` khảo sát / `480` phiên mô phỏng | Chỉ hiển thị khi bật toggle và luôn gắn nhãn `SYNTHETIC DATA — FOR UI TESTING ONLY`. |

---

## 3. Phân định Tính năng có Dữ liệu Thật vs Chỉ Minh họa UI

- **Hoạt động trên dữ liệu thật / hạ tầng xác minh:** Tham chiếu top nhãn thể loại kho MTG-Jamendo (`55.609` tracks), lược đồ khảo sát/phiên nghe chuẩn Privacy by Design, kiểm định schema/timestamp/trùng lặp/PII/Spotify, cơ chế thu nhận tạm trong phiên & xóa dữ liệu theo `anonymous_listener_id`, trạng thái chặn mặc định `INSUFFICIENT REAL LISTENER DATA`.
- **Chỉ có thể minh họa UI bằng dữ liệu mô phỏng (`SYNTHETIC DATA — FOR UI TESTING ONLY`):** Toàn bộ biểu đồ 5 phân hệ A–E (sở thích thể loại theo cohort, heatmap khung giờ 7×24, thời lượng nghe, đối chiếu mood, phân khúc K-Means/Hierarchical + PCA 2D, xu hướng biến động theo tháng). Chức năng dự báo tương lai luôn giữ trạng thái **`INSUFFICIENT DATA`**.

---

## 4. Giới hạn Nghiên cứu

1. Chưa có dữ liệu khảo sát thật (`0`) và phiên nghe thật (`0`), nên tuyệt đối không có kết luận thực nghiệm về sở thích thể loại hay hành vi người dùng thực tế.
2. Không sử dụng Spotify Audio Features (nên trường `Acousticness` không khả dụng / `INSUFFICIENT DATA`), và kho âm thanh thật MTG-Jamendo vẫn bị chặn (`AUDIO PILOT: BLOCKED`).
3. Trường tâm trạng `self_reported_mood` là biến chủ quan tự báo cáo; hệ thống cấm suy luận tâm lý hoặc kết luận quan hệ nhân quả cảm xúc.

---

## 5. Kết quả Kiểm thử & An toàn Git

- **`compileall -q app.py src dashboard pages tests`:** Exit **`0`**.
- **`pip check`:** **`No broken requirements found.`** (Exit **`0`**).
- **`pytest -vv` (`task-1288`, chạy sau sửa mã cuối cùng):** **`77 passed in 43.03s`**, **`0 failed`**, **`0 skipped`** (bao gồm `5` test suites mới trong `tests/unit/test_listener_trends.py`, `AppTest` cho cả 13 điểm chạy từ `app.py` và `pages/01..12` không regression, schema, missing values, duplicates, timestamps, PII/Spotify blocks, deletion, empty states và Plotly chart provenance).
- **Chrome Headless visual QA (`task-1273` trên `/Listener_Trends`):** `HTTP 200`, `overflowPx=0` ở cả `1366×768` và `375×812`, `exc=0`, sidebar hiển thị mục 12 (`hasSidebar12=True`), cảnh báo mô phỏng & `INSUFFICIENT REAL LISTENER DATA` hiển thị rõ ràng.
- **Git Safety & Phase 2 Invariance:** Không commit, push, deploy, rebase, reset hay xóa dữ liệu (`HEAD` giữ nguyên `c07a1d5fa40ed706fe791125a492735f943be88f` trên `main`); không sửa đổi bất kỳ báo cáo hay dữ liệu gốc Phase 2.
