# Từ điển Thuật ngữ Khoa học Tiếng Việt — MusicScope AI

Tài liệu này quy chuẩn cách dùng thuật ngữ tiếng Việt thống nhất trên toàn bộ giao diện Streamlit, biểu đồ, bảng số liệu, Jupyter Notebooks và báo cáo kỹ thuật của dự án **MusicScope AI**. Nguyên tắc: dịch chính xác ngữ cảnh khoa học dữ liệu và Truy xuất Thông tin Âm nhạc (*Music Information Retrieval*), giữ nguyên ký hiệu/tên thuật ngữ quốc tế trong ngoặc ở lần xuất hiện đầu tiên khi cần thiết.

---

## 1. Xử lý tín hiệu âm thanh (Audio Signal Processing)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Giải thích ngắn |
|---|---|---|
| Sampling Rate (`sr`) | Tần số lấy mẫu | Số mẫu biên độ thu nhận mỗi giây (`22.050 Hz`). |
| Waveform | Dạng sóng miền thời gian | Biểu diễn biên độ tín hiệu âm thanh theo thời gian. |
| Analysis Window | Cửa sổ phân tích | Đoạn tín hiệu cắt chuẩn hóa (trung tâm tối đa `30 giây`). |
| FFT / STFT | Biến đổi Fourier nhanh / ngắn hạn (`FFT` / `STFT`) | Chuyển tín hiệu từ miền thời gian sang miền tần số theo khung trượt. |
| Hop Length | Bước nhảy khung (`hop_length`) | Số mẫu dịch chuyển giữa hai khung phân tích liên tiếp (`512`). |
| Spectrogram | Phổ ảnh | Biểu đồ nhiệt cường độ năng lượng theo thời gian và tần số. |
| Mel Spectrogram | Phổ Mel (Log-Mel) | Phổ năng lượng nén theo thang tần số cảm nhận thính giác Mel. |
| MFCC | Hệ số cepstral tần số Mel (`MFCC`) | Hệ số mô tả đặc trưng âm sắc và đường bao phổ (`13` hệ số). |
| Chroma STFT | Đặc trưng hòa âm (`Chroma`) | Phân bố năng lượng trên 12 lớp cao độ bán âm (C → B). |
| Root Mean Square (`RMS`) | Giá trị hiệu dụng `RMS` | Đo mức năng lượng/độ lớn trung bình theo khung tín hiệu. |
| Zero-Crossing Rate (`ZCR`) | Tỷ lệ điểm cắt qua trục 0 (`ZCR`) | Tần suất tín hiệu đổi dấu qua mức 0, phản ánh độ nhiễu/tần số cao. |
| Spectral Centroid | Trọng tâm phổ | Tần số trung tâm khối lượng phổ, thể hiện độ sáng âm sắc. |
| Spectral Bandwidth | Độ rộng băng thông phổ | Độ phân tán năng lượng quanh trọng tâm phổ. |
| Spectral Rolloff | Tần số suy giảm phổ (85%) | Ngưỡng tần số chứa 85% tổng năng lượng phổ. |
| Spectral Contrast | Độ tương phản phổ | Chênh lệch mức đỉnh và đáy năng lượng qua các dải quãng tám. |
| Onset Strength | Cường độ khởi phát nhịp | Mức biến thiên dòng phổ giúp nhận diện nhịp đầu nốt/gõ. |
| Tempo (`BPM`) | Nhịp độ (`BPM`) | Tốc độ nhịp ước lượng theo số phách trên phút. |

---

## 2. Truy xuất Thông tin Âm nhạc (Music Information Retrieval — MIR)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Ghi chú phạm vi |
|---|---|---|
| Track ID | Mã bản nhạc (`track_id`) | Định danh chuẩn hóa trong bảng gốc không dịch tên cột gốc. |
| Artist ID | Mã nghệ sĩ (`artist_id`) | Dùng để kiểm soát tách biệt hoàn toàn giữa các tập chia. |
| Metadata | Siêu dữ liệu | Thông tin mô tả bản nhạc, nghệ sĩ, album, nhãn và giấy phép. |
| Tag Taxonomy | Hệ phân loại nhãn | Nhãn gốc MTG-Jamendo (`genre`, `instrument`, `mood/theme`). |
| Multi-label Cardinality | Độ bội nhãn thể loại | Số nhãn thể loại trung bình hoặc phân bố số nhãn gán cho mỗi bản nhạc. |
| Audio Pilot | Tập thử nghiệm âm thanh (Pilot) | Tập con mục tiêu gồm `349` bản nhạc ở bucket `10` để kiểm chứng pipeline DSP. |
| Creative Commons License | Giấy phép Creative Commons | Giữ nguyên mã pháp lý quốc tế (`CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA`, `CC BY-ND`, `CC BY-NC-ND`). |

---

## 3. Thống kê (Statistics)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Giải thích ngắn |
|---|---|---|
| Descriptive Statistics | Thống kê mô tả | Tổng hợp xu hướng trung tâm và độ phân tán của mẫu. |
| Sample Size (`n`) | Kích thước mẫu | Số quan sát hợp lệ tham gia phân tích. |
| Mean | Giá trị trung bình | Trung bình cộng số học. |
| Median | Trung vị | Giá trị phân tách 50% phân bố. |
| Mode | Yếu vị | Giá trị xuất hiện phổ biến nhất (xấp xỉ trên biến liên tục). |
| Standard Deviation | Độ lệch chuẩn | Căn bậc hai phương sai mẫu (`ddof=1`). |
| Variance | Phương sai | Mức độ biến thiên bình phương quanh trung bình. |
| Interquartile Range (`IQR`) | Khoảng tứ phân vị (`IQR`) | Hiệu giữa phân vị 75% (`Q3`) và 25% (`Q1`). |
| Skewness | Độ lệch phân bố | Mức độ bất đối xứng của phân bố so với phân bố chuẩn. |
| Kurtosis | Độ nhọn phân bố | Độ tập trung đuôi/đỉnh phân bố (excess kurtosis). |
| Outliers | Giá trị ngoại lai | Quan sát vượt ngưỡng hàng rào Tukey `1.5 × IQR`. |
| Normality Test | Kiểm định phân bố chuẩn | Kiểm định Shapiro–Wilk (`n <= 5000`) hoặc D'Agostino–Pearson. |
| Kruskal–Wallis H-test | Kiểm định phi tham số Kruskal–Wallis | So sánh phân bố giữa nhiều nhóm không giả định phân bố chuẩn. |
| Pearson / Spearman Correlation | Tương quan Pearson (`r`) / Spearman (`ρ`) | Đo mức liên kết tuyến tính / liên kết đơn điệu theo hạng. |
| Benjamini–Hochberg FDR | Hiệu chỉnh tỷ lệ phát hiện sai (`BH-FDR`) | Kiểm soát dương tính giả khi kiểm định đa cặp giả thuyết. |
| Confidence Interval (95% CI) | Khoảng tin cậy 95% | Khoảng ước lượng hệ số tương quan qua phép biến đổi Fisher-z. |
| Effect Size | Mức độ ảnh hưởng | Phân loại cường độ tương quan (`Mạnh`, `Trung bình`, `Yếu`, `Không đáng kể`). |

---

## 4. Đại số tuyến tính (Linear Algebra)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Giải thích ngắn |
|---|---|---|
| Feature Matrix (`X`) | Ma trận đặc trưng | Ma trận `n × d` đầu vào chuẩn hóa, bị chặn tuyệt đối rò rỉ nhãn. |
| Standardization (`Z-score`) | Chuẩn hóa Z-score (`StandardScaler`) | Đưa mỗi đặc trưng về trung bình 0 và độ lệch chuẩn 1 (fit trên `train`). |
| Covariance / Eigenvectors | Hiệp phương sai / Vectơ riêng | Cơ sở xác định hướng biến thiên trực giao cực đại trong PCA. |
| Principal Component (`PC`) | Thành phần chính (`PC1`, `PC2`, ...) | Trục tổ hợp tuyến tính trực giao sau giảm chiều PCA. |
| Component Loadings | Trọng số tải thành phần (`Loadings`) | Hệ số đóng góp của từng đặc trưng gốc vào mỗi thành phần chính. |

---

## 5. Học máy & Học sâu (Machine Learning & Deep Learning)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Giải thích ngắn |
|---|---|---|
| Machine Learning (`ML`) | Học máy | Xây dựng mô hình học quy luật từ đặc trưng dữ liệu. |
| Deep Learning (`DL`) | Học sâu | Hướng mở rộng mạng nơ-ron nhiều lớp trên spectrogram/waveform (chưa triển khai trong phạm vi audio blocked hiện tại). |
| Baseline Model | Mô hình cơ sở (`Baseline`) | Mô hình đối chứng đơn giản (`DummyPriorBaseline`) để đo giá trị gia tăng thực chất. |
| Data Leakage | Rò rỉ dữ liệu | Lỗi sử dụng thông tin tập đánh giá (`validation`/`test`) hoặc trùng nghệ sĩ khi huấn luyện. |
| Artist-Disjoint Split | Tập chia không trùng nghệ sĩ | Bảo đảm 0 nghệ sĩ xuất hiện đồng thời ở `train`, `validation`, `test`. |
| Validation Threshold Tuning | Tinh chỉnh ngưỡng trên tập validation | Tìm ngưỡng quyết định tối ưu theo F1 cho từng nhãn chỉ trên `validation`. |
| Overfitting | Quá khớp (`Overfitting`) | Mô hình học thuộc nhiễu tập `train`, giảm hiệu năng trên dữ liệu mới. |
| Underfitting | Chưa khớp (`Underfitting`) | Mô hình quá đơn giản, không nắm bắt được cấu trúc dữ liệu. |
| Cross-validation | Kiểm định chéo | Chia lặp nội bộ (như `cv=3` trong `CalibratedClassifierCV` ở tập `train`). |

---

## 6. Phân cụm & Giảm chiều dữ liệu (Clustering & Dimensionality Reduction)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Giải thích ngắn |
|---|---|---|
| Unsupervised Clustering | Phân cụm không giám sát | Gom nhóm theo cấu trúc âm học, tuyệt đối không dùng nhãn thể loại lúc fit. |
| K-Means Clustering | Phân cụm K-Means | Thuật toán phân hoạch tối thiểu hóa tổng bình phương khoảng cách trong cụm (`WCSS`). |
| Inertia (`WCSS`) | Quán tính cụm (`WCSS`) | Tổng bình phương khoảng cách đến tâm cụm; dùng cho biểu đồ Khuỷu tay (*Elbow*). |
| Silhouette Score | Chỉ số Silhouette | Đo độ gắn kết nội cụm so với cụm lân cận `[-1, 1]` (càng cao càng tốt). |
| Davies–Bouldin Index | Chỉ số Davies–Bouldin (`DBI`) | Tỷ lệ độ phân tán nội cụm trên khoảng cách liên cụm (càng thấp càng tốt). |
| Cluster Centroid | Tâm cụm chuẩn hóa | Vectơ trung bình đại diện hồ sơ đặc trưng âm học của một cụm. |
| Post-hoc Genre Analysis | Đối chiếu thể loại hậu nghiệm | Chỉ ghép nhãn thể loại **sau** khi gán cụm xong để giải thích ngữ nghĩa cụm. |
| Dimensionality Reduction | Giảm chiều dữ liệu | Nén không gian đặc trưng giữ lại tỷ lệ thông tin chính. |
| Principal Component Analysis (`PCA`) | Phân tích thành phần chính (`PCA`) | Phép chiếu tuyến tính bảo toàn 80% / 90% / 95% phương sai tích lũy. |
| Adjusted Rand Index (`ARI`) | Chỉ số đồng thuận phân hoạch (`ARI`) | Đo độ tương đồng giữa phân cụm không gian gốc và không gian sau PCA. |

---

## 7. Phân loại đa nhãn & Đánh giá mô hình (Multi-label Classification & Model Evaluation)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Giải thích ngắn |
|---|---|---|
| Multi-label Classification | Phân loại đa nhãn | Mỗi bản nhạc có thể đồng thời thuộc nhiều thể loại nhạc. |
| One-vs-Rest (`OVR`) | Chiến lược Một-chống-Tất cả (`OVR`) | Huấn luyện bộ phân loại nhị phân riêng cho từng nhãn thể loại. |
| Precision | Độ chính xác theo dự đoán (`Precision`) | Tỷ lệ dự đoán dương thực sự đúng trên tổng số dự đoán dương. |
| Recall | Độ bao phủ (`Recall`) | Tỷ lệ nhãn thực dương được mô hình phát hiện đúng. |
| F1-score (`Micro / Macro / Weighted`) | Điểm F1 (Micro / Macro / Có trọng số) | Trung bình điều hòa giữa Precision và Recall ở các mức tổng hợp. |
| Hamming Loss | Tổn thất Hamming | Tỷ lệ nhãn dự đoán sai trên tổng số cặp bản nhạc × nhãn (càng thấp càng tốt). |
| Subset Accuracy | Độ chính xác khớp toàn tập nhãn | Tỷ lệ bản nhạc dự đoán đúng chính xác 100% toàn bộ tập thể loại. |
| Confusion Matrix | Ma trận nhầm lẫn | Bảng `TN, FP, FN, TP` đánh giá chi tiết sai sót theo từng thể loại. |
| Precision–Recall Curve (`PR-AUC`) | Đường cong Precision–Recall (`PR-AUC`) | Đánh đổi giữa độ chính xác và độ bao phủ trên các ngưỡng xác suất. |

---

## 8. Trực quan hóa dữ liệu (Data Visualization)

| Thuật ngữ tiếng Anh | Thuật ngữ tiếng Việt chuẩn | Giải thích ngắn |
|---|---|---|
| Histogram / Boxplot / Violin Plot | Biểu đồ tần suất / Biểu đồ hộp / Biểu đồ Violin | Trực quan hóa phân bố, trung vị, tứ phân vị và ngoại lai. |
| Correlation Heatmap | Bản đồ nhiệt tương quan | Ma trận màu phân kỳ thể hiện cường độ và chiều tương quan âm/dương. |
| Scree Plot | Biểu đồ Scree phương sai giải thích | Biểu diễn % phương sai từng thành phần PCA và đường cộng dồn 90%. |
| Provenance | Truy xuất nguồn gốc dữ liệu | Siêu dữ liệu chứng minh nguồn tập dữ liệu, commit hash, trạng thái thật/giả. |
| Synthetic Data | Dữ liệu tổng hợp (`Synthetic Data`) | Dữ liệu kiểm thử giao diện/thuật toán cô lập, không phải audio MTG-Jamendo thật. |
