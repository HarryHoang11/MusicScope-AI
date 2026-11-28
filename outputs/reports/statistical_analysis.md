# MusicScope AI — Báo cáo Phân tích Thống kê & Tương quan

- **Thời điểm tạo (UTC):** `2026-11-28T08:09:27.940513+00:00`

**Trạng thái Thực nghiệm:** `NOT VERIFIED` (`Trạng thái Audio: ĐANG BỊ CHẶN`).

Chưa có đặc trưng âm thanh MTG-Jamendo thật nào được trích xuất do `data/interim/raw_30s_audio-10.tar` chưa tồn tại trên đĩa. Tuân thủ nguyên tắc toàn vẹn khoa học, báo cáo không đưa ra bất kỳ số đo giả lập nào.

## Quy trình Đã Sẵn sàng cho Dữ liệu Thật
- Thống kê mô tả: Trung bình, Trung vị, Yếu vị, Độ lệch chuẩn, Phương sai, Min/Max, Tứ phân vị, IQR, Độ lệch phân bố, Độ nhọn, Ngoại lai Tukey `1.5 × IQR`.
- Thống kê suy diễn: Kiểm định Shapiro–Wilk / D'Agostino–Pearson, Kruskal–Wallis, tương quan Pearson & Spearman kèm khoảng tin cậy 95% Fisher-z và hiệu chỉnh Benjamini–Hochberg FDR.
