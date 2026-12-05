# Phase 8.21 — ML Dataset & Training Readiness

## Mục tiêu
Bổ sung cổng preflight fail-closed trước huấn luyện production. Cổng kiểm tra metadata, official split, artist-disjointness, license eligibility, audio verification manifest, dataset fingerprint, phê duyệt quyền sử dụng và trạng thái synthetic.

## Thay đổi
- `src/evaluation/training_readiness.py`: hàm `audit_training_readiness(...)` trả báo cáo tổng hợp và chỉ đặt `training_allowed=true` khi tất cả kiểm tra PASS.
- Kiểm tra train/validation/test đều có dữ liệu; mỗi track chỉ thuộc đúng một split; không thiếu/thừa track; artist ID trong split phải khớp artist ID metadata gốc.
- Kiểm tra artist không xuất hiện ở nhiều split, license ELIGIBLE phải thuộc nhóm giấy phép được chấp thuận và có trạng thái `APPROVED_NONCOMMERCIAL_RESEARCH`.
- Audio phải có track ID, SHA-256 hợp lệ và cờ verified do upstream trusted audio validator cung cấp; không tự tuyên bố xác minh file chỉ từ fingerprint.
- Bắt buộc dataset fingerprint SHA-256 hợp lệ, cờ phê duyệt quyền sử dụng dữ liệu và dữ liệu không synthetic.
- Kết quả chỉ chứa số liệu tổng hợp; không xuất track IDs.

## Kiểm thử
- `tests/unit/test_training_readiness.py`: 14 test cases, gồm happy path và các trường hợp chặn: artist leakage, artist ID không khớp metadata, thiếu audio/license/split, hash sai, synthetic data, chưa có phê duyệt, duplicate assignment.
- CI Phase 8.20 đã xanh trước khi bắt đầu Phase 8.21. CI Phase 8.21 chưa được xác nhận tại thời điểm tạo báo cáo.

## Giới hạn và an toàn khoa học
- Đây là preflight validator, không tải dữ liệu, không đọc/giải mã audio, không trích xuất feature và không fit mô hình.
- `verified_audio_records` phải đến từ pipeline xác minh audio đáng tin cậy ở upstream; hàm này kiểm tra cấu trúc manifest và cờ trạng thái, không thay thế kiểm tra checksum thực tế trên bytes.
- `data_use_approved` là xác nhận bên gọi cung cấp; cần có bằng chứng phê duyệt thực tế trước khi đặt thành true.
- Official split assignment phải được nạp từ manifest nguồn đã xác minh, không tự sinh split mới trong bước preflight.
- Với trạng thái dự án hiện tại: chưa có audio local được xác minh và chưa có xác nhận phê duyệt mới; do đó không có cơ sở tuyên bố đã sẵn sàng huấn luyện production.
- Không có model training hoặc metric thực nghiệm nào được tạo trong Phase 8.21.

## Kết luận
Phase 8.21 bổ sung cơ chế chặn huấn luyện khi thiếu bằng chứng dữ liệu/quyền sử dụng hoặc có nguy cơ data leakage. Chỉ chuyển sang huấn luyện khi có audio thật được xác minh, split chính thức artist-disjoint, license hợp lệ và phê duyệt sử dụng dữ liệu.
