# MusicScope AI — Hồ sơ Quản trị Mô hình (Model Card)

## Bảng Trạng thái Mô hình Hiện tại

```text
MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN
CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ
LÝ DO: THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN
```

Trong thư mục `models/trained/` hiện có **0 tệp trọng số**. Do archive âm thanh thật `data/interim/raw_30s_audio-10.tar` (SHA-256 kỳ vọng: `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a`) chưa tồn tại cục bộ (`Phase 2.1 = BLOCKED`), **MusicScope AI từ chối mọi hành vi huấn luyện hay lưu mô hình phân loại thật**.

---

## 1. Họ Mô hình & Kiến trúc Triển khai Sẵn

- **Bài toán:** Phân loại Đa nhãn Thể loại Nhạc trên âm thanh MTG-Jamendo 30 giây (`train` → `validation` → đánh giá 1 lần trên `test` thuộc `split-0` tách biệt nghệ sĩ).
- **Danh sách ứng viên đã tích hợp & kiểm thử trên fixture tổng hợp:**
  1. `DummyPriorBaseline` (Mô hình đối chứng theo phân bố tiên nghiệm)
  2. `LogisticRegression_OVR` (`SimpleImputer` + `StandardScaler` + tùy chọn `PCA` + `OneVsRestClassifier(LogisticRegression(class_weight="balanced"))`)
  3. `RandomForest_OVR` (`OneVsRestClassifier(RandomForestClassifier(n_estimators=150, class_weight="balanced_subsample"))`)
  4. `LinearSVC_Calibrated_OVR` (`OneVsRestClassifier(CalibratedClassifierCV(LinearSVC(class_weight="balanced"), cv=3))`)

---

## 2. Ràng buộc An toàn, Pháp lý & Chống Gian lận Số liệu

- **Tuân thủ Creative Commons:** Loại trừ hoàn toàn các bản nhạc mang điều khoản Không Phái Sinh (`CC BY-ND`, `CC BY-NC-ND`) khi tuyển chọn tập Pilot thật.
- **Loại trừ Spotify:** Tuyệt đối không kết nối API hay sử dụng đặc trưng Spotify.
- **Chống Rò rỉ & Chống Ngụy tạo:** `assert_artist_and_track_disjoint()` kiểm tra trùng nghệ sĩ/bản nhạc trước huấn luyện; `save_verified_model_bundle()` ném lỗi `RuntimeError` nếu phát hiện kết quả từ dữ liệu tổng hợp; Trang `10 · Phân tích tệp âm thanh` khóa dự đoán thể loại chừng nào chưa có mô hình thật được xác minh.

---

## 3. Tiêu chí Nghiệm thu Sau khi Mở khóa Audio Thật

Khi `349` bản nhạc Pilot vượt qua kiểm định âm thanh (`Phase 2.1 = PASS`):
- Đánh giá đầy đủ trên tập `test` bằng Micro/Macro/Weighted F1, Precision, Recall, Hamming Loss, Subset Accuracy, PR-AUC và ma trận nhầm lẫn từng thể loại.
- Chỉ lưu gói mô hình đã xác minh kèm siêu dữ liệu nguồn gốc (`SHA-256` tập dữ liệu & phiên bản thư viện) vào `models/trained/`.
