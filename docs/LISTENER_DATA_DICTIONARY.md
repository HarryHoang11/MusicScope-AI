# MusicScope AI — Từ điển Dữ liệu Hành vi Người nghe (Phase 6)

> Tài liệu này quy định lược đồ độc lập cho module **Listener Trends** (`src/listener_analytics/`), tách biệt hoàn toàn với `data/metadata/metadata_catalog.parquet`.

---

## Nhóm 1 — MTG-Jamendo Metadata (Dữ liệu Thật Có sẵn — Chỉ Tham chiếu Kho Nhạc)
- Nguồn: `data/metadata/metadata_catalog.parquet` (`55.609` bản nhạc, `3.565` nghệ sĩ, `195` nhãn).
- Mục đích trong Phase 6: Chỉ dùng để đối chiếu cấu trúc nhãn gốc của kho MTG-Jamendo (`genre_tags`, `instrument_tags`, `mood_theme_tags`). **Không phải dữ liệu người nghe.**

---

## Nhóm 2 — Voluntary Listener Survey (`VOLUNTARY_SURVEY_SCHEMA`)

| Tên cột | Kiểu dữ liệu | Bắt buộc | Giới hạn & Mô tả |
|---|---|---|---|
| `anonymous_listener_id` | string | Có | Mã ẩn danh ngẫu nhiên (cấm email, SĐT, họ tên) |
| `survey_date` | date (`YYYY-MM-DD`) | Có | Ngày tham gia khảo sát hợp lệ |
| `consent_given` | bool | Có | Phải bằng `True` (đồng thuận tự nguyện) |
| `preferred_genres` | string (`\|`) | Không | Thể loại tự chọn (tùy chọn) |
| `listening_frequency` | category | Không | `Hàng ngày`, `Vài lần/tuần`, `Cuối tuần`, `Thỉnh thoảng` |
| `average_listening_duration` | float | Không | Thời lượng tự báo cáo (`[0, 1440]` phút/ngày) |
| `preferred_listening_period` | category | Không | `Sáng (06-12h)`, `Chiều (12-18h)`, `Tối (18-22h)`, `Đêm (22-06h)` |
| `listening_context` | category | Không | Hoàn cảnh nghe tự chọn |
| `self_reported_mood` | category | Không | Tâm trạng tự báo cáo chủ quan (không dùng chẩn đoán tâm lý) |
| `participant_group` | category | Không | Nhóm đối tượng tổng hợp phục vụ so sánh cohort |

---

## Nhóm 3 — Listening Session Records (`LISTENING_SESSION_SCHEMA`)

| Tên cột | Kiểu dữ liệu | Bắt buộc | Giới hạn & Mô tả |
|---|---|---|---|
| `anonymous_listener_id` | string | Có | Mã người nghe ẩn danh |
| `track_id` | string | Có | Mã bản nhạc |
| `listening_timestamp` | datetime (`ISO-8601`) | Có | Thời điểm phiên nghe hợp lệ |
| `listening_duration_seconds` | float | Có | Thời lượng phiên nghe (`[0, 86400]` giây) |
| `completion_ratio` | float | Không | Tỷ lệ nghe trọn bản nhạc (`[0.0, 1.0]`) |
| `context_category` | category | Không | Ngữ cảnh phiên nghe |

---

## Nhóm 4 — Lược đồ Đầu ra Thống kê & Xu hướng Phase 7 (`src/listener_analytics/analytics.py`)

- **So sánh nhóm (`compare_listener_groups`):** Trả về `sampling_metadata` (`sample_size`, `sampling_method`, `missing_data_rate_pct`, `potential_sampling_bias`), tỷ lệ `wilson_ci95`, `proportion_hypothesis_test` (Chi-square + Cramér's V) và `duration_hypothesis_test` (Mann–Whitney U).
- **Chất lượng cụm (`segment_listeners`):** Gồm `silhouette`, `davies_bouldin`, `calinski_harabasz`, `k_selection_note` và `variance_ratio_2d`.
- **Xu hướng & Phát hiện điểm gãy (`analyze_music_trends`):** Bổ sung `weekly_trend_df` (`Moving Avg (3 tuần)`), `daily_trend_df` (`Moving Avg (7 ngày)`) và `change_points_df` (`Mốc tuần`, `Số phiên`, `Z-score`, `Nhận xét`).
