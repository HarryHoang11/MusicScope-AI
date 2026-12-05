# MusicScope AI — Phương pháp luận Phân tích Xu hướng & Hành vi Người nghe (Phase 6)

## 1. Nguyên tắc Khoa học & Tách biệt Dữ liệu
Module **Listener Trends** (`pages/12_Listener_Trends.py` và `src/listener_analytics/`) được thiết kế độc lập hoàn toàn với pipeline phân tích âm thanh và siêu dữ liệu **MTG-Jamendo**:
- **Không trộn dữ liệu:** Không bao giờ coi phân bố tag trên `metadata_catalog.parquet` (`55.609` bản nhạc) là lịch sử nghe của người dùng, và không ghi bản ghi khảo sát vào các bảng metadata hay manifests hiện có.
- **Chống ngụy tạo kết quả:** Khi chưa có dữ liệu khảo sát hoặc phiên nghe thật (`0` bản ghi tại `data/listener_data/`), hệ thống luôn giữ trạng thái **`INSUFFICIENT REAL LISTENER DATA`** / **`INSUFFICIENT DATA`**, không vẽ tỷ lệ người nghe giả và không dự báo xu hướng giả.
- **Minh bạch chế độ mô phỏng:** Người dùng chỉ có thể mở xem trước giao diện bằng công tắc mô phỏng đi kèm nhãn **`SYNTHETIC DATA — FOR UI TESTING ONLY`**.

---

## 2. Năm Phân hệ Nghiên cứu (Subsystems A–E)
1. **A — Genre Preference Analysis (`analyze_genre_preferences` & `compare_listener_groups`):** Thống kê lượt chọn, tỷ trọng và so sánh đa nhóm tham gia ẩn danh qua Bar Chart, Donut Chart và Stacked Bar Chart; bổ sung kiểm định hai nhóm bằng **Wilson 95% Confidence Interval**, **Chi-square + Cramér's $V$**, **Mann–Whitney U** cho thời lượng nghe và ghi nhận thiên kiến lấy mẫu thuận tiện (`sampling_metadata`), tách biệt rõ với biểu đồ tham chiếu tag MTG-Jamendo.
2. **B — Listening Habits Analysis (`analyze_listening_habits`):** Phân tích ma trận khung giờ 7×24 (`Hourly Listening Heatmap`), xu hướng tổng thời lượng theo ngày trong tuần (`Weekly Listening Patterns`) và phân bố thời lượng nghe hàng ngày (`Listening Duration Distribution`).
3. **C — Music & Mood Analysis (`analyze_music_and_mood`):** Đối chiếu tâm trạng tự báo cáo (`self_reported_mood`) với thể loại, `tempo_bpm` và `rms_mean`. Tuân thủ đạo đức: tâm trạng là biến tự báo cáo chủ quan; không chẩn đoán tâm lý và không suy diễn nhân quả.
4. **D — Listener Segmentation (`segment_listeners`):** Chuẩn hóa hành vi phi định danh (`listening_frequency_score`, `avg_duration_minutes`, `music_diversity_count`, `preference_consistency`, hồ sơ top thể loại), phân cụm bằng **K-Means** hoặc **Hierarchical Clustering (Agglomerative)** và trực quan hóa trên **PCA 2D**, đánh giá đồng thời **Silhouette Score** (cao hơn tốt hơn), **Davies–Bouldin Index** (thấp hơn tốt hơn) và **Calinski–Harabasz Score** (cao hơn tốt hơn).
5. **E — Music Trend Analysis (`analyze_music_trends`):** Tổng hợp chuỗi thời gian theo **tháng**, **tuần (`Moving Avg 3 tuần`)** và **ngày (`Moving Avg 7 ngày`)**, đánh giá mức tăng/giảm nửa đầu vs nửa sau và phát hiện điểm thay đổi cấu trúc (**Change Point Detection** $|Z| \ge 1.8$ — **ngưỡng heuristic khám phá**, không thay thế kiểm định ý nghĩa thống kê chuẩn hóa). Dự báo tương lai bị chặn (`INSUFFICIENT DATA`) nếu chưa phải dữ liệu thật đủ dài (`>= 6` kỳ).

---

## 3. Quyền riêng tư & Đạo đức (Privacy by Design)
- Từ chối và báo lỗi tự động (`check_no_pii_or_spotify_leak`) nếu phát hiện tên, email, số điện thoại, địa chỉ, IP, device ID, chẩn đoán y tế/tâm lý hoặc bất kỳ cột Spotify nào.
- Bắt buộc đồng thuận rõ ràng (`consent_given = True`), cho phép bỏ trống các trường tùy chọn và hỗ trợ rút lại/xóa dữ liệu theo `anonymous_listener_id` (`delete_listener_records_by_id`).
