# MusicScope AI — Báo cáo Kiểm toán Toàn vẹn Pilot (Phase 2.1)

- **Thời điểm kiểm tra (UTC):** `2026-11-28T03:36:59.829939+00:00`
- **Trạng thái cổng kiểm định Pilot:** `BLOCKED`
- **Archive mục tiêu:** `data/interim/raw_30s_audio-10.tar`
- **SHA-256 mong đợi:** `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a`
- **Trạng thái archive thực tế:** `MISSING` (tệp chưa tồn tại trên đĩa)

## Kết quả đối chiếu ứng viên Pilot (`pilot_candidates_proposed.csv`)

- **Tổng số track ứng viên (`split-0/autotagging_genre`, bucket `10`, đã lọc license & SHA-256 trùng xuyên split):** `349`
- **Số track khớp có file thực tế (`pilot_actual.csv`):** `0`
- **Số track chưa có file (`pilot_missing.csv`):** `349` (`train=211`, `validation=61`, `test=77`)

## Hành động cần thiết để mở khóa

1. Chủ dự án cung cấp hợp lệ tệp `raw_30s_audio-10.tar` (tải thủ công qua trình duyệt từ trang MTG-Jamendo hoặc qua kênh cấp phép của Jamendo/MTG) vào đúng đường dẫn `D:\CSA\MusicScope AI\data\interim\raw_30s_audio-10.tar`.
2. Không sử dụng mirror chưa xác minh bản quyền và không dùng kỹ thuật vượt qua HTTP 403.
