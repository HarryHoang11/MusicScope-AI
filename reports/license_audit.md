# MusicScope AI — Báo cáo Kiểm toán Giấy phép Toàn bộ (`audio_licenses.txt`)

- **Trạng thái:** `VERIFIED`
- **Thời điểm kiểm toán (UTC):** `2026-11-28T02:59:41.195559+00:00`
- **Tổng số bản ghi phân tích từ `audio_licenses.txt`:** `55,701`
- **Đường dẫn duy nhất:** `55,701` (trùng lặp: `0`)

## 1. Phân loại giấy phép trên toàn bộ dataset

| Nhóm giấy phép | Số track | Tỷ lệ (%) | Trạng thái (`license_status`) | Quyết định Pilot |
|---|---:|---:|---|---|
| CC BY | 3,122 | 5.60% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| CC BY-SA | 9,933 | 17.83% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| CC BY-NC | 2,274 | 4.08% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| CC BY-NC-SA | 21,399 | 38.42% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| CC BY-ND | 3,303 | 5.93% | `REQUIRES_REVIEW` | `EXCLUDED` |
| CC BY-NC-ND | 15,584 | 27.98% | `REQUIRES_REVIEW` | `EXCLUDED` |
| Other | 86 | 0.15% | `REQUIRES_REVIEW` | `EXCLUDED` |
| Missing | 0 | 0.00% | `MISSING_INVALID` | `EXCLUDED` |

- **Tổng hợp quyết định cho Pilot:** `ELIGIBLE = 36,728` (65.94%) | `EXCLUDED = 18,973` (34.06%).

## 2. Phân tích pháp lý đối với điều khoản NoDerivatives (`CC BY-ND`, `CC BY-NC-ND`)

- **Quan điểm thận trọng của Creative Commons (`creativecommons.org`):** Trong hướng dẫn về AI training và Text/Data Mining (TDM), Creative Commons nêu rõ các tác phẩm có điều khoản **NoDerivatives (ND)** cấm tạo và chia sẻ tài liệu chuyển thể/phái sinh (*Adapted Material*). Dù một số khu vực pháp lý có ngoại lệ TDM hoặc fair use cho nghiên cứu phi thương mại, cách tiếp cận tuân thủ an toàn (conservative compliance) khuyến nghị **không tự động đưa dữ liệu mang giấy phép ND vào tập huấn luyện ML** khi chưa có đánh giá pháp lý cụ thể, đặc biệt khi trích xuất ma trận đặc trưng số dẫn xuất hoặc chia sẻ trọng số mô hình.
- **Quyết định áp dụng cho Phase 2:** Tất cả track mang giấy phép `CC BY-ND` và `CC BY-NC-ND` (cũng như 86 track `License Art Libre` thuộc nhóm `Other`) đều được gắn cờ **`REQUIRES_REVIEW`** và **loại khỏi tập Pilot (`EXCLUDED`)** trong `data/manifests/exclusions.csv` cho đến khi chủ dự án có văn bản phê duyệt hợp lệ.
- **Lưu ý ràng buộc phi thương mại (NC) & chia sẻ tương tự (SA):** Ngay cả với các track `ELIGIBLE`, dự án MusicScope AI chỉ được phép sử dụng trong phạm vi nghiên cứu/học thuật **phi thương mại**, ghi công đầy đủ tác giả/nguồn (`attribution_info`, `jamendo_track_url`) và tuyệt đối không phân phối lại audio thô.

## 3. Độ phủ đối chiếu với Metadata chính thức & `split-0`

- **`raw_30s_cleantags_50artists.tsv` (55,609 tracks):** khớp license = `55,609`, thiếu = `0`, `ELIGIBLE` = `36,664`.
- **`split-0/autotagging_genre` (55,094 tracks):** train `ELIGIBLE` = `21,136` / `32,572`, validation `ELIGIBLE` = `6,861` / `11,043`, test `ELIGIBLE` = `8,277` / `11,479`.
