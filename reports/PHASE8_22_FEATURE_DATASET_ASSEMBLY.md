# Phase 8.22 — Provenance-Aware Feature Dataset Assembly

## Mục tiêu
Tạo bước nối metadata với 65 đặc trưng âm thanh đã trích xuất, bảo đảm join một-một, kiểm tra provenance và ngăn dữ liệu sai lệch đi vào ma trận đặc trưng.

## Thay đổi
- `src/preprocessing/feature_dataset.py`: `build_feature_dataset(...)` kiểm tra schema, track ID rỗng/trùng, track feature không có trong metadata, artist ID không khớp, split không hợp lệ, target tag rỗng, checksum SHA-256, feature config, extractor version, extraction status và giá trị feature không hữu hạn.
- Join theo `track_id` với cardinality `one_to_one`; sắp xếp đầu ra ổn định; mặc định cho phép metadata chưa có feature vì pilot audio có thể chỉ là tập con. Có `require_complete=True` để chặn nếu caller yêu cầu đủ toàn bộ.
- `select_model_feature_matrix(...)` chỉ trả 65 cột số làm X và genre tags riêng làm y; ID/artist/split không được đưa vào X.
- Báo cáo chỉ chứa số lượng tổng hợp; không xuất track IDs.
- Không giải mã audio, không tải dữ liệu, không tạo split, không fit scaler/estimator và không huấn luyện.

## Kiểm thử
- `tests/unit/test_feature_dataset.py`: kiểm tra join ổn định, one-to-one, thiếu feature có kiểm soát, strict completeness, duplicate/unknown IDs, artist mismatch, provenance sai, NaN/Inf, split/target lỗi và tách X/y.
- CI được dùng để xác nhận tương thích Linux/Windows; kết quả sẽ được cập nhật sau khi workflow hoàn tất.

## Giới hạn
- Feature rows phải đến từ extractor đã xác minh audio và checksum thực tế; builder chỉ kiểm tra metadata provenance/checksum shape, không đọc lại bytes.
- Không khẳng định dữ liệu hiện có đã đủ điều kiện nghiên cứu hoặc huấn luyện.
- Chưa có audio thật local được xác minh và chưa có phê duyệt dữ liệu mới; do đó không tạo feature dataset thực tế và không huấn luyện mô hình.

## Kết luận
Phase 8.22 cung cấp hợp đồng ghép dữ liệu và ma trận đầu vào an toàn hơn, nhưng không thay thế xác minh audio, phê duyệt license hay training-readiness gate Phase 8.21.
