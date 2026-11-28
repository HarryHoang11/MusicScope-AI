# MusicScope AI — Phương pháp luận Nghiên cứu Khoa học

## 1. Câu hỏi Nghiên cứu & Kiến trúc Hai Nhánh

Do siêu dữ liệu MTG-Jamendo (`55.609` bản nhạc) khả dụng tức thời còn tệp âm thanh 30 giây gốc (`raw_30s_audio-10.tar`) bị giới hạn truy cập (`HTTP 403/404`), dự án tách bạch rạch ròi hai nhánh nghiên cứu:

- **Nhánh A — Kiểm toán Siêu dữ liệu, Phân loại nhãn & Giấy phép (`ĐÃ XÁC MINH`):** Thẩm định cấu trúc nhãn chính thức (`95` thể loại, `41` nhạc cụ, `59` cảm xúc/chủ đề trên `3.565` nghệ sĩ), lọc giấy phép Creative Commons (`CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA` hợp lệ; loại trừ toàn bộ `ND`), kiểm toán `split-0` (`0` trùng nghệ sĩ/track; phát hiện và loại trước `25` nhóm trùng SHA-256 xuyên split) để tuyển chọn `349` ứng viên Pilot ở bucket `10` (`211` train, `61` validation, `77` test).
- **Nhánh B — Xử lý Tín hiệu Âm thanh, Phân cụm & Học máy Đa nhãn (`ĐANG BỊ CHẶN` trên dữ liệu thật):** Toàn bộ pipeline đã triển khai và kiểm thử trên dữ liệu tổng hợp/tín hiệu mẫu, sẵn sàng mở khóa ngay khi có archive âm thanh hợp lệ.

---

## 2. Chuẩn Trích xuất 65 Đặc trưng Âm học Độc lập

Mọi đặc trưng được trích xuất thuần túy từ dạng sóng (`sr = 22.050 Hz`, đơn kênh mono, cửa sổ trung tâm tối đa `30,0 giây`, `n_fft = 2048`, `hop_length = 512`) bằng **Librosa**:
- **Nhịp điệu (3):** `tempo_bpm`, `onset_strength_mean`, `onset_strength_std`
- **Miền thời gian (4):** `rms_mean`, `rms_std`, `zcr_mean`, `zcr_std`
- **Phổ tần (8):** Trọng tâm phổ, Độ rộng băng thông, Tần số suy giảm 85% (`rolloff`), Độ tương phản phổ (`mean` & `std`)
- **Cepstral (26):** 13 hệ số `MFCC` (`mean` & `std`)
- **Hòa âm (24):** 12 dải `Chroma STFT` (`mean` & `std`)

---

## 3. Chuẩn mực Thống kê & Chống Rò rỉ Học máy

1. **Thống kê Mô tả & Suy diễn:** Tính trung bình, trung vị, yếu vị xấp xỉ, phương sai, độ lệch chuẩn, tứ phân vị `Q1/Q3/IQR`, độ lệch phân bố, độ nhọn và ngoại lai Tukey `1,5 × IQR`; kiểm định phân bố chuẩn Shapiro–Wilk / D'Agostino–Pearson và kiểm định phi tham số Kruskal–Wallis.
2. **Phân tích Tương quan Đa cặp:** Tính đồng thời Pearson ($r$) và Spearman ($\rho$), khoảng tin cậy 95% qua biến đổi Fisher-z, phân loại độ lớn ảnh hưởng và hiệu chỉnh kiểm định bội **Benjamini–Hochberg FDR (`fdr_bh`)**. Mọi bảng và báo cáo đều khẳng định: *tương quan không đồng nghĩa với quan hệ nhân quả*.
3. **Phân cụm K-Means & Giảm chiều PCA:** `assert_no_leakage_columns()` chặn tuyệt đối các cột định danh, `split` và nhãn `genre_tags` trước khi fit. `PCA` chỉ khớp trên tập `train` và áp dụng `.transform()` sang `validation`/`test`.
4. **Phân loại Đa nhãn OVR:** Kiểm tra tách biệt nghệ sĩ 100%, trích xuất từ vựng `MultiLabelBinarizer` từ `train`, huấn luyện `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR`, tinh chỉnh ngưỡng theo nhãn trên `validation`, và đánh giá duy nhất một lần trên `test`.
