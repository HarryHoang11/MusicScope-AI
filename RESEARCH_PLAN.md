# MusicScope AI — Kế hoạch Nghiên cứu & Thực nghiệm (Research Plan)

**Mã tài liệu:** MSAI-RP-001  
**Phiên bản:** 2.0 (Phase 1 Baseline — Tiếng Việt)  
**Ngày cập nhật:** 2026-11-28  
**Trạng thái:** `PROPOSED` (Thiết kế giao thức nghiên cứu — chưa thực hiện thí nghiệm)

---

## 1. Câu hỏi nghiên cứu & Giả thuyết

### RQ1 — Phân phối đặc trưng âm thanh (Audio Feature Distributions) `[PROPOSED]`
- **Câu hỏi:** Các đặc trưng tín hiệu trích xuất bằng Librosa (Tempo, RMS Energy, ZCR, Spectral Centroid, Spectral Bandwidth, Spectral Rolloff, MFCC 1–13, Chroma 1–12) có phân phối, xu hướng trung tâm, độ phân tán và mẫu ngoại lai như thế nào trên tập nhạc MTG-Jamendo hợp lệ?
- **Giả thuyết:** Nghiên cứu mô tả khám phá; không giả định trước phân phối chuẩn. Dự kiến các đặc trưng năng lượng và phổ có độ lệch (skew) đáng kể tùy cấu trúc phối khí.
- **Phương pháp:** Đếm mẫu hợp lệ, mean, median, std, IQR, phân vị, kiểm định tính chuẩn bổ trợ (chú ý độ nhạy với cỡ mẫu lớn), histogram, violin/box plots.

### RQ2 — Mối liên hệ giữa các đặc trưng (Feature Relationships) `[PROPOSED]`
- **Câu hỏi:** Những cặp đặc trưng âm thanh nào có tương quan tuyến tính hoặc đơn điệu đáng kể?
- **Giả thuyết:** Với mỗi cặp đặc trưng tiền đăng ký (ví dụ `spectral_centroid_mean` vs `spectral_rolloff_mean` hoặc `rms_mean` vs `zcr_mean`): $H_0: \rho = 0$ so với $H_1: \rho \neq 0$.
- **Phương pháp:** Tính cả **Pearson** (tuyến tính) và **Spearman** (đơn điệu, bền vững với ngoại lai), ước lượng khoảng tin cậy (bootstrap/Fisher-z khi phù hợp) và hiệu chỉnh đa kiểm định **Benjamini–Hochberg (FDR)**. Tuyệt đối không diễn giải tương quan là quan hệ nhân quả.

### RQ3 — Cấu trúc phân cụm không giám sát bằng K-Means `[PROPOSED]`
- **Câu hỏi:** Khi chuẩn hóa các đặc trưng âm thanh bằng `StandardScaler` và **không** sử dụng nhãn thể loại, thuật toán K-Means có phát hiện được các cụm âm thanh có tính tách biệt nội tại rõ rệt hay không?
- **Giả thuyết:** Dữ liệu có thể hình thành các nhóm hồ sơ âm sắc/năng lượng tương đồng, nhưng không giả định các cụm sẽ khớp 1-1 với ranh giới thể loại do người tải lên gán. Nếu chỉ số Silhouette yếu hoặc bất ổn định, kết quả vẫn được báo cáo trung thực.
- **Phương pháp:** Khảo sát $K \in \{2,\dots,10\}$ với `n_init=20`, `random_state=42`; kết hợp **Elbow Method (Inertia vs K)**, **Silhouette Score** và **Davies–Bouldin Index**; kiểm tra ổn định theo nhiều seed; trực quan hóa trên PCA 2D; **hậu kiểm (post-hoc)** phân tích tỷ lệ phân bố genre tags trong từng cụm sau khi đã fit xong.

### RQ4 — Giảm chiều dữ liệu bằng PCA & So sánh trước/sau `[PROPOSED]`
- **Câu hỏi:** Cần bao nhiêu thành phần chính để giữ lại 80%, 90%, 95% phương sai, không gian chiếu 2D phản ánh cấu trúc gì, và việc giảm chiều ảnh hưởng ra sao đến phân cụm & phân loại so với dùng toàn bộ không gian 61 đặc trưng?
- **Giả thuyết:** Các đặc trưng phổ/MFCC có tương quan nội tại nên PCA có thể nén bớt số chiều mà vẫn giữ đa số phương sai, song phép chiếu tuyến tính 2D có thể làm mất phần thông tin phi tuyến dùng để phân biệt các thể loại gần nhau.
- **Phương pháp:** Fit `StandardScaler` + `PCA` chỉ trên tập phân tích/`train`; vẽ Scree plot & phương sai tích lũy; phân tích loadings; trực quan hóa 2D; **so sánh có kiểm soát trước và sau PCA** cho cả K-Means (Silhouette, Davies–Bouldin, ARI/NMI) và bộ phân loại đa nhãn (trên cùng split `train`/`validation`/`test`, đặt PCA bên trong `sklearn.pipeline.Pipeline` fit trên `train`).

### RQ5 — Phân loại đa nhãn thể loại âm nhạc (Multi-label Classification) `[PROPOSED]`
- **Câu hỏi:** Tập 61 đặc trưng âm thanh Librosa có thể dự đoán đồng thời nhiều genre tags cho một bài nhạc tốt hơn baseline ngẫu nhiên/tần suất hay không, và mô hình phi tuyến có vượt trội mô hình tuyến tính?
- **Giả thuyết:** Các mô hình có giám sát (`OneVsRest Logistic Regression`, `OneVsRest Random Forest`, `OneVsRest Calibrated LinearSVC`) sẽ đạt Micro F1 và Macro F1 cao hơn `DummyPriorBaseline`, nhưng hiệu suất biến thiên mạnh theo độ phổ biến nhãn và sự chồng lấn giữa các thể loại. Không đặt mục tiêu điểm số giả định trước khi chạy baseline.

---

## 2. Nguồn dữ liệu & Thiết kế Hai Nhánh

### 2.1 Tham chiếu nguồn chính thức `[VERIFIED]`
- Nguồn duy nhất cho dữ liệu nghiên cứu: **MTG-Jamendo Dataset** (`https://mtg.github.io/mtg-jamendo-dataset/`, `https://github.com/MTG/mtg-jamendo-dataset`, Bogdanov et al., ICML 2019).
- Dữ liệu đầy đủ trên nguồn công bố gồm 55,609 tracks trong `autotagging.tsv` (195 tags) và 55,525 tracks trong bộ splits chính thức (87 genre, 40 instrument, 56 mood/theme tags). Chi tiết đối chiếu xem tại [DATASET_CARD.md](file:///d:/CSA/MusicScope%20AI/DATASET_CARD.md).
- Tuyệt đối không sử dụng dữ liệu hoặc đặc trưng của Spotify.

### 2.2 Liên kết hai nhánh dữ liệu `[PROPOSED]`
- **Nhánh A (`music_features.parquet`):** 61 đặc trưng số tự trích xuất bằng `Librosa` + metadata kỹ thuật (`track_id`, `artist_id`, `audio_checksum_sha256`, `extractor_version`, `feature_config_id`, `duration_seconds`, `sample_rate_hz`, `extraction_status`). Phục vụ EDA, tương quan, K-Means, PCA và là ma trận đầu vào `X_features` (sau khi loại bỏ toàn bộ cột nhận dạng/provenance/`duration_seconds`).
- **Nhánh B (`audio_label_manifest.parquet`):** Lưu `track_id`, `artist_id`, `genre_tags`, `instrument_tags`, `mood_theme_tags`, `official_split_id`, `split_name`, `audio_relative_path`, và thông tin giấy phép từng file audio (`license_name`, `license_url`, `jamendo_track_url`, `license_permitted`).
- Hai nhánh liên kết 1-1 qua `track_id`. Không bao giờ đưa `track_id`, `artist_id`, đường dẫn, metadata văn bản hay tên split vào mô hình.

---

## 3. Quy trình thực nghiệm theo các giai đoạn (Phased Experimental Workflow)

1. **Phase 1 (Hiện tại — Hoàn tất trong phiên này):** Kiểm tra môi trường, kiểm chứng nguồn MTG-Jamendo trực tiếp từ repo chính thức, thiết kế kiến trúc 11 module, lập 5 tài liệu đặc tả chuẩn và kế hoạch Phase 2. Không tải toàn bộ dữ liệu, không viết code ứng dụng hoàn chỉnh, không huấn luyện mô hình.
2. **Phase 2 (Thu thập & Xác minh Pilot):** Xem chi tiết tại [docs/PHASE2_PLAN.md](file:///d:/CSA/MusicScope%20AI/docs/PHASE2_PLAN.md). Tải metadata chính thức, lập license manifest, kiểm tra artist-disjoint split (`split-0`), chọn mẫu Pilot 300–500 tracks bảo toàn split chính thức, kiểm tra giải mã MP3 và dung lượng đĩa.
3. **Phase 3 (Feature Extraction, EDA, K-Means, PCA & Multi-label Modeling):**
   - Trích xuất Nhánh A bằng `Librosa` cho tập Pilot (và mở rộng Development 1,500–3,000 tracks nếu điều kiện bản quyền & lưu trữ cho phép).
   - Chạy EDA + kiểm định tương quan Benjamini–Hochberg.
   - Chạy K-Means (`K=2..10`), vẽ Elbow & Silhouette, phân tích thành phần thể loại hậu kiểm.
   - Chạy PCA, so sánh trước và sau giảm chiều.
   - Đóng băng tập nhãn trên `train`, huấn luyện baseline + mô hình đa nhãn, chọn siêu tham số và ngưỡng trên `validation`, đánh giá đúng một lần trên `test`.
4. **Phase 4 (Streamlit App & Kiểm thử nghiệm thu):** Hoàn thiện giao diện tương tác, upload & suy luận thời gian thực, xuất báo cáo và chạy toàn bộ test suite theo [ACCEPTANCE_CRITERIA.md](file:///d:/CSA/MusicScope%20AI/ACCEPTANCE_CRITERIA.md).

---

## 4. Quy tắc kiểm soát sai lệch và chống Data Leakage `[PROPOSED]`

- **Ưu tiên 1:** Sử dụng phân hoạch `split-0` chính thức (được tạo theo `artist_id` trong `scripts/data_split.py`).
- **Kiểm tra bắt buộc:** Xác minh `artist_id`, `track_id` và `audio_checksum_sha256` giao nhau bằng rỗng (`∅`) giữa `train`, `validation` và `test`.
- **Cổng dừng bắt buộc (STOP-AND-REPORT):** Nếu split chính thức không đáp ứng điều kiện trên (hoặc sau lọc bản quyền tạo ra tập trống/mất cân đối nghiêm trọng), **phải dừng thực nghiệm và báo cáo vấn đề** trước khi thiết kế split thay thế nhóm theo `artist_id`.
- **Biên giới Fit/Transform:** Chỉ fit `SimpleImputer`, `StandardScaler`, feature selector, `PCA`, calibration và các tham số ngưỡng trên tập `train` / `validation` theo đúng vai trò; tuyệt đối không dùng `test` để chọn K, chọn ngưỡng hay chọn mô hình.

---

## 5. Tiêu chí đánh giá tổng thể `[PROPOSED]`

| Nhiệm vụ | Thước đo định lượng bắt buộc | Yêu cầu báo cáo định tính |
|---|---|---|
| **EDA & Thống kê** | Mean, Median, Std, IQR, Pearson $r$, Spearman $\rho$, FDR $q$-value | Khảo sát ngoại lai, nêu rõ khoảng tin cậy và giới hạn không suy diễn nhân quả |
| **K-Means** | Inertia (Elbow Curve), Silhouette Score, Davies–Bouldin Index, độ ổn định theo seed | Biểu đồ cụm trên PCA 2D, bảng đặc trưng từng cụm, bảng thành phần genre tags hậu kiểm |
| **PCA** | Phương sai giải thích từng trục & tích lũy, tải trọng đặc trưng (loadings), so sánh metric trước vs sau PCA | Giải thích rõ hạn chế của phép chiếu tuyến tính 2D |
| **Multi-label Classification** | **Micro F1, Macro F1, Precision (Micro/Macro), Recall (Micro/Macro), Hamming Loss, Subset Accuracy** + chỉ số từng nhãn & PR-AUC | So sánh công bằng `DummyPriorBaseline` vs `LogisticRegression` vs `RandomForest` vs `LinearSVC`, công bố support mỗi nhãn và thời gian chạy |

Mọi kết quả chỉ được ghi nhận là thực nghiệm sau khi chạy thực tế trên dữ liệu đã qua kiểm định và lưu đầy đủ `experiment.json` kèm mã hash cấu hình.
