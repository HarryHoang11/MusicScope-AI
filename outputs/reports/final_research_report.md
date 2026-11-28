# MusicScope AI — Báo cáo Nghiên cứu Tổng hợp

- **Thời điểm tạo (UTC):** `2026-11-28T08:09:27.940513+00:00`
- **Siêu dữ liệu:** `SIÊU DỮ LIỆU ĐÃ XÁC MINH` | **Audio Pilot:** `ĐANG BỊ CHẶN` | **Đánh giá ML:** `NOT VERIFIED`

## 1. Tóm tắt (Abstract)
MusicScope AI là nền tảng phân tích dữ liệu âm thanh và phân loại thể loại nhạc đa nhãn độc lập bằng Python, Librosa, scikit-learn, SciPy, Statsmodels, Plotly và Streamlit dựa trên tập dữ liệu MTG-Jamendo. Toàn bộ bước kiểm toán siêu dữ liệu, phân hoạch tập chia không trùng nghệ sĩ và giấy phép từng bản nhạc đã hoàn tất xác minh (`55,609` bản nhạc, `36,728` bản ghi giấy phép hợp lệ, `349` ứng viên Pilot). Thí nghiệm audio thật vẫn đang bị chặn chờ cung cấp hợp lệ `raw_30s_audio-10.tar`; vì vậy chưa có số đo âm thanh hay mô hình thật nào được công bố.

## 2. Giới thiệu (Introduction)
Bài toán gắn nhãn âm nhạc tự động và khám phá cấu trúc âm học đòi hỏi đặc trưng tín hiệu minh bạch, đánh giá nghiêm ngặt không trùng lặp nghệ sĩ và tuân thủ bản quyền Creative Commons độc lập khỏi nền tảng thương mại.

## 3. Câu hỏi Nghiên cứu
1. Các đặc trưng âm thanh phân bố ra sao trên tập MTG-Jamendo?
2. Những cặp đặc trưng nào có tương quan có ý nghĩa thống kê sau hiệu chỉnh Benjamini–Hochberg FDR?
3. Thuật toán K-Means có tách được các cụm âm học tự nhiên trên không gian chuẩn hóa hay không?
4. PCA nén giữ được bao nhiêu phần trăm phương sai và tác động thế nào tới phân cụm/phân loại?
5. Các mô hình đa nhãn OVR dự đoán chính xác ra sao trên tập chia tách biệt nghệ sĩ?

## 4. Mô tả Tập dữ liệu
- **Nguồn:** MTG-Jamendo (`https://github.com/MTG/mtg-jamendo-dataset`, commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`).
- **Siêu dữ liệu đã xác minh:** `55,609` bản nhạc, `3,565` nghệ sĩ duy nhất, `195` nhãn (`95` thể loại, `41` nhạc cụ, `59` cảm xúc/chủ đề). `78,8%` bản nhạc có thể loại mang từ >=2 nhãn.
- **Tính toàn vẹn `split-0`:** `0` trùng lặp nghệ sĩ (`{'train_validation': 0, 'train_test': 0, 'validation_test': 0}`) và `0` trùng mã bản nhạc; phát hiện `25` nhóm âm thanh trùng SHA-256 xuyên split (`60` bản nhạc ở tập genre) và đã loại khỏi ứng viên Pilot.

## 5. Giấy phép Sử dụng
- Mã nguồn kho MTG-Jamendo: `Apache-2.0`; Siêu dữ liệu: `CC BY-NC-SA 4.0`; Audio: kiểm toán từng bản nhạc trong `55,701` mục (`36,728` `ELIGIBLE`; `18,973` `REQUIRES_REVIEW`/`EXCLUDED` gồm toàn bộ `CC BY-ND`, `CC BY-NC-ND` và `License Art Libre`).
- Chỉ phục vụ nghiên cứu học thuật phi thương mại; cấm dùng nội dung/đặc trưng Spotify.

## 6. Phương pháp Luận
Kiến trúc hai nhánh liên kết theo `track_id`: Nhánh A (65 đặc trưng âm học Librosa độc lập) và Nhánh B (nhãn, tập chia chính thức, đường dẫn audio cục bộ và hồ sơ giấy phép).

## 7. Tiền xử lý Dữ liệu
Triển khai tại `src/preprocessing/dataset_builder.py` kèm tường lửa chống rò rỉ (`FORBIDDEN_MODEL_COLUMNS`), `SimpleImputer(median)` và `StandardScaler` khớp riêng trên `train`.

## 8. Kỹ thuật Đặc trưng Âm thanh
Triển khai tại `src/feature_extraction/extractor.py` (`librosa==1.0.1`, `22050 Hz` mono, cửa sổ trung tâm 30 giây, `librosa.feature.tempo`). **Trạng thái thực thi:** `ĐANG BỊ CHẶN` (`0` MP3 MTG-Jamendo tải về).

## 9. Phân tích Thống kê
Triển khai tại `src/statistical_analysis/` (thống kê mô tả, kiểm định chuẩn, Kruskal–Wallis, Pearson/Spearman + BH-FDR). **Dữ liệu thật:** `NOT VERIFIED`.

## 10. Phân cụm K-Means
Triển khai tại `src/clustering/kmeans_pipeline.py` (K=2..10, Elbow, Silhouette, Davies–Bouldin, đối chiếu thể loại hậu nghiệm). **Dữ liệu thật:** `NOT VERIFIED`.

## 11. Giảm chiều PCA
Triển khai tại `src/dimensionality_reduction/pca_pipeline.py` (Scree, phương sai cộng dồn, chiếu 2D/3D, trọng số tải, so sánh trước/sau). **Dữ liệu thật:** `NOT VERIFIED`.

## 12. Học máy Đa nhãn
Triển khai tại `src/classification/multilabel.py` (`MultiLabelBinarizer`, `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR`, tinh chỉnh ngưỡng trên `validation`). **Dữ liệu thật:** `NOT VERIFIED`.

## 13. Đánh giá Mô hình
Triển khai tại `src/evaluation/metrics.py` (Điểm F1 Micro/Macro/Weighted, Precision, Recall, Hamming Loss, Subset Accuracy, Ma trận nhầm lẫn, Đường cong PR). **Dữ liệu thật:** `NOT VERIFIED`.

## 14. Hạn chế Hiện tại
- Các kênh tải audio chính thức (`cdn.freesound.org`, `essentia.upf.edu`) trả mã `HTTP 403`; Google Drive IDs trả `HTTP 404`; Zenodo `3826813` chỉ lưu siêu dữ liệu.
- Nhãn Jamendo do người tải lên tự gán nên tồn tại nhiễu; quy định loại giấy phép `ND` làm giảm độ phủ mẫu hợp lệ.

## 15. Kết luận
Toàn bộ kiến trúc phần mềm MusicScope AI, pipeline siêu dữ liệu/giấy phép/chống rò rỉ đã xác minh, các Jupyter Notebook, Dashboard tiếng Việt và bộ kiểm thử tự động đã sẵn sàng xử lý âm thanh thật ngay khi `raw_30s_audio-10.tar` được cung cấp hợp lệ.

## 16. Tài liệu Tham khảo
1. Bogdanov, D., Won, M., Tovstogan, P., Porter, A., & Serra, X. (2019). *The MTG-Jamendo Dataset for Automatic Music Tagging*. ICML 2019 Workshop.
2. Kho chính thức MTG-Jamendo: `https://github.com/MTG/mtg-jamendo-dataset` (commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`).
3. McFee, B., et al. `librosa`: Audio and Music Signal Analysis in Python.
4. Pedregosa, F., et al. `scikit-learn`: Machine Learning in Python.
