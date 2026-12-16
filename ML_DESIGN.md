# MusicScope AI — Thiết kế Machine Learning (ML Design)

**Mã tài liệu:** MSAI-ML-001  
**Phiên bản:** 2.0 (Phase 1 Design — Tiếng Việt)  
**Ngày cập nhật:** 2026-11-28  
**Trạng thái:** `PROPOSED` (Chỉ là thiết kế kiến trúc ML — chưa huấn luyện bất kỳ mô hình nào)

---

## 1. Quy tắc nền tảng & Hợp đồng dữ liệu (Data Contracts)

### 1.1 Ma trận đầu vào `X_features` `[PROPOSED]`
Chỉ chứa **61 đặc trưng số âm thanh** trích xuất bằng `Librosa` từ Nhánh A (`librosa_v1_61f`):
- **Nhịp điệu (1):** `tempo_bpm` (dùng `librosa.feature.tempo` — đã kiểm chứng API trên `librosa 1.0.0` `[VERIFIED]`).
- **Năng lượng & thời gian (4):** `rms_mean`, `rms_std`, `zcr_mean`, `zcr_std`.
- **Phổ (6):** `spectral_centroid_mean/std`, `spectral_bandwidth_mean/std`, `spectral_rolloff_mean/std`.
- **Cepstral (26):** `mfcc_01_mean`..`mfcc_13_mean`, `mfcc_01_std`..`mfcc_13_std`.
- **Hòa âm (24):** `chroma_01_mean`..`chroma_12_mean`, `chroma_01_std`..`chroma_12_std`.

**Chính sách trích xuất âm thanh (`PROPOSED`):**
- Tần số lấy mẫu chuẩn hóa: `sr = 22050 Hz`, chuyển mono (`mono=True`), `n_fft = 2048`, `hop_length = 512`.
- Cửa sổ phân tích xác định (deterministic): đoạn **30 giây ở trung tâm bài hát** (hoặc toàn bộ bài nếu ngắn hơn 30s; loại bỏ bài < 10s hoặc hỏng). Điều này tránh rò rỉ độ dài bài hát vào mô hình; `duration_seconds` được giữ ở bảng QA/provenance và loại khỏi `X_features`.
- **Tuyên bố tách biệt:** Đây là các đặc trưng xử lý tín hiệu độc lập từ `Librosa`, tuyệt đối không phải và không được đặt tên là Spotify Audio Features `[VERIFIED]`.

### 1.2 Danh sách cột CẤM đưa vào `X_features` (Leakage Firewall) `[PROPOSED]`
Mọi cột sau bắt buộc bị loại bỏ trước khi gọi bất kỳ bộ biến đổi hay mô hình nào:
- `track_id`, `artist_id`, `album_id`
- `audio_relative_path`, `source_url`, `jamendo_track_url`, `audio_checksum_sha256`
- Metadata văn bản (`TRACK_NAME`, `ARTIST_NAME`, `ALBUM_NAME`, `RELEASEDATE`)
- Thông tin phân hoạch (`official_split_id`, `split_name`)
- Thông tin giấy phép (`audio_license_id`, `license_name`, `license_url`)
- Toàn bộ nhãn (`genre_tags`, `instrument_tags`, `mood_theme_tags`) và `duration_seconds`

### 1.3 Liên kết Nhánh A và Nhánh B `[PROPOSED]`
- `X_features` và ma trận nhãn `Y_genre` được ghép nối 1-1 theo `track_id`.
- Mọi khóa trùng lặp hoặc không khớp đều phải làm fail bước kiểm định (`src/validation/`) thay vì tự động bỏ qua âm thầm.

---

## 2. Phân cụm không giám sát — K-Means Clustering `[PROPOSED]`

### 2.1 Tiền xử lý và ràng buộc
- Đầu vào: Chỉ 61 đặc trưng số từ Nhánh A (đã kiểm tra không có NaN/Inf; nếu xử lý trong pipeline chung, dùng `SimpleImputer(strategy="median")` + `StandardScaler` fit trên tập dữ liệu phân tích cụm).
- **Tuyệt đối không dùng** `genre_tags`, `instrument_tags`, `mood_theme_tags`, `track_id` hay `artist_id` trong quá trình fit K-Means.

### 2.2 Khảo sát tham số K và Đánh giá
- Lưới khảo sát: $K \in \{2, 3, 4, 5, 6, 7, 8, 9, 10\}$ với `n_init=20`, `random_state=42`.
- Hàm mục tiêu chuẩn:
  $$\min_{C_1,\ldots,C_K}\sum_{k=1}^{K}\sum_{x_i\in C_k}\|x_i-\mu_k\|_2^2$$
- Thước đo đánh giá:
  1. **Elbow Method:** Vẽ biểu đồ Inertia (WCSS) theo $K$ để quan sát điểm khuỷu tay (không chọn $K$ chỉ dựa vào inertia thấp nhất vì inertia luôn giảm khi $K$ tăng).
  2. **Silhouette Score:** Đánh giá độ gắn kết nội cụm so với khoảng cách tới cụm lân cận gần nhất (giá trị âm báo hiệu gán sai cụm).
  3. **Davies–Bouldin Index:** Đánh giá tỷ số phân tán trong cụm trên khoảng cách giữa các tâm cụm (thấp hơn là tốt hơn).
- Kiểm tra tính ổn định qua nhiều giá trị `random_state` (ví dụ `42, 100, 2026`).

### 2.3 Trực quan hóa và Phân tích thành phần thể loại hậu kiểm
- Chiếu các điểm dữ liệu và tâm cụm lên không gian **PCA 2D** để trực quan hóa.
- Vẽ biểu đồ đặc trưng trung bình đã chuẩn hóa (centroid heatmap / radar profile) của từng cụm.
- **Phân tích thành phần thể loại hậu kiểm (Post-hoc Genre Composition):** Sau khi K-Means đã hoàn tất gán nhãn cụm, đối chiếu với `genre_tags` ở Nhánh B để lập bảng chéo / biểu đồ cột chồng tỷ lệ phần trăm từng thể loại trong mỗi cụm. Không đặt tên cụm như thể loại tuyệt đối (ví dụ chỉ mô tả: *"Cụm 2 có tỷ trọng tag electronic và ambient cao hơn trung bình tập mẫu"*).

---

## 3. Giảm chiều dữ liệu — PCA `[PROPOSED]`

### 3.1 Quy trình chuẩn hóa và Fit
1. Lấy ma trận số hợp lệ (61 đặc trưng).
2. Fit `StandardScaler` chỉ trên tập `train` (hoặc tập phân tích EDA riêng nếu chỉ làm trực quan hóa mô tả có ghi chú rõ).
3. Fit `PCA` trên dữ liệu đã chuẩn hóa đó. **Nghiêm cấm** fit PCA trên `validation` hoặc `test`.

### 3.2 Phân tích & Trực quan hóa
- Vẽ **Scree Plot** (tỷ lệ phương sai giải thích của từng thành phần chính `PC1..PCk`) và đường **phương sai tích lũy (Cumulative Explained Variance)** kèm các mốc tham chiếu 80%, 90%, 95%.
- Chiếu dữ liệu trên không gian 2D (`PC1` vs `PC2`) kèm bảng tải trọng đặc trưng (loadings) để lý giải thành phần chính phản ánh tổ hợp tín hiệu nào.

### 3.3 So sánh Trước và Sau Giảm chiều (Bắt buộc) `[PROPOSED]`
Thực hiện đối chiếu trực tiếp hai chế độ trên cùng phân hoạch và cùng cấu hình:
1. **Trong phân cụm K-Means:** So sánh K-Means trên toàn bộ **61 đặc trưng chuẩn hóa** với K-Means trên không gian **PCA giữ ≥90% phương sai** (so sánh Silhouette Score, Davies–Bouldin Index, độ tương đồng phân cụm ARI/NMI và thời gian khớp).
2. **Trong phân loại đa nhãn (nằm trong `Pipeline` chống leakage):** So sánh mỗi mô hình phân loại chạy trên 61 đặc trưng gốc đã scale với cùng mô hình chạy sau bước `PCA(n_components=0.90)` (hoặc `n_components` chọn trên `validation`), báo cáo đầy đủ chênh lệch Micro F1, Macro F1, Hamming Loss, Subset Accuracy và thời gian huấn luyện/suy luận.

---

## 4. Phân loại đa nhãn thể loại (Multi-label Classification) `[PROPOSED]`

### 4.1 Thiết kế tập nhãn và Multi-hot Encoding
- Một track có thể gắn đồng thời nhiều `genre_tags`; tuyệt đối không ép về bài toán đơn nhãn bằng cách lấy tag đầu tiên.
- **Chọn tập nhãn chỉ từ `train`:** Thống kê tần suất track và số nghệ sĩ duy nhất của các genre tags trong `split-0/autotagging_genre-train.tsv`. Chọn danh sách nhãn mục tiêu ban đầu (mục tiêu 5–8 nhãn có đủ hỗ trợ trên `train`, ngưỡng tối thiểu cố định trước khi xem `validation`/`test`).
- **Đóng băng từ điển nhãn:** Dùng `MultiLabelBinarizer(classes=FROZEN_GENRE_VOCAB)` để tạo ma trận nhị phân `Y_genre` nhất quán thứ tự cột trên cả `train`, `validation`, `test`.
- **Chính sách xử lý track không chứa nhãn nào trong từ điển chọn:** Đối với bài toán đóng (closed-set) trên 5–8 nhãn mục tiêu, giữ các track có ít nhất 1 nhãn thuộc `FROZEN_GENRE_VOCAB` và ghi chép đầy đủ số lượng track bị loại ở mỗi phân hoạch (cũng ghi nhận kiểm thử độ nhạy nếu giữ cả vector toàn 0).

### 4.2 Xử lý mất cân bằng nhãn `[PROPOSED]`
- Áp dụng trọng số lớp cân bằng (`class_weight="balanced"` hoặc `"balanced_subsample"`) trong từng bộ phân loại nhị phân thuộc `OneVsRestClassifier`.
- Tối ưu hóa **ngưỡng quyết định (threshold)** theo từng nhãn (hoặc ngưỡng chung) **chỉ trên tập `validation`** dựa trên hàm mục tiêu F1 (ví dụ tìm $t_j \in [0.10, 0.85]$ trên đường cong Precision–Recall của `validation`), sau đó đóng băng trước khi đánh giá trên `test`. Tuyệt đối không chọn ngưỡng dựa trên `test`.

### 4.3 Baseline và Các mô hình so sánh `[PROPOSED]`
Tất cả chạy trên cùng tập đặc trưng 61 chiều, cùng split và cùng quy trình đánh giá:
1. **Baseline (`DummyPriorBaseline`):** Dự đoán theo xác suất tiên nghiệm trên `train` (`OneVsRestClassifier(DummyClassifier(strategy="prior"))` hoặc stratified/most_frequent baseline).
2. **Mô hình 1 — Tuyến tính diễn giải được:**
   `Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", OneVsRestClassifier(LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42)))])`
3. **Mô hình 2 — Phi tuyến tập hợp cây:**
   `Pipeline([("imputer", SimpleImputer(strategy="median")), ("clf", OneVsRestClassifier(RandomForestClassifier(n_estimators=200, class_weight="balanced_subsample", random_state=42, n_jobs=-1)))])`
4. **Mô hình 3 (Mở rộng đối chứng):**
   `Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()), ("clf", OneVsRestClassifier(CalibratedClassifierCV(LinearSVC(class_weight="balanced", max_iter=5000, random_state=42), cv=3)))])`

### 4.4 Bộ chỉ số đánh giá đa nhãn bắt buộc `[PROPOSED]`
Báo cáo đầy đủ trên cả `validation` (trong lúc chọn mô hình) và `test` (một lần cuối cùng):
1. **Micro F1** (`f1_score(..., average="micro")`)
2. **Macro F1** (`f1_score(..., average="macro")`)
3. **Precision** (cả Micro Precision & Macro Precision)
4. **Recall** (cả Micro Recall & Macro Recall)
5. **Hamming Loss** (`hamming_loss`)
6. **Subset Accuracy / Exact Match Ratio** (`accuracy_score` trên ma trận multi-hot, kèm lưu ý đây là thước đo rất khắt khe với bài toán đa nhãn)
7. Chỉ số chi tiết theo từng nhãn (Precision, Recall, F1, Support) và PR-AUC (`average_precision_score`) khi mô hình xuất xác suất/điểm liên tục.

---

## 5. Giao thức Chống Data Leakage (Bắt buộc) `[PROPOSED]`

| Rủi ro Leakage | Biện pháp kỹ thuật kiểm soát | Kiểm chứng |
|---|---|---|
| Trùng nghệ sĩ giữa các tập | Dùng `data/splits/split-0/` chính thức của MTG-Jamendo (artist-disjoint) | Kiểm tra `artists(train) ∩ artists(val) == ∅`, `∩ test == ∅` |
| Trùng bản thu audio khác ID | Kiểm tra `audio_checksum_sha256` duy nhất xuyên suốt 3 tập | `sha256(train) ∩ sha256(val/test) == ∅` |
| Split chính thức bị lỗi/không hợp lệ | **CỔNG DỪNG BẮT BUỘC:** Dừng và báo cáo lỗi ngay lập tức; chỉ xem xét thiết kế `GroupShuffleSplit`/`StratifiedGroupKFold` theo `artist_id` sau khi báo cáo được phê duyệt | Assert + log `split_audit.json` |
| Rò rỉ tiền xử lý (`Scaler`, `Imputer`, `PCA`) | Đóng gói toàn bộ vào `sklearn.pipeline.Pipeline`; chỉ gọi `.fit()` trên `train` | Test tự động kiểm tra không gọi fit trên `val`/`test` |
| Rò rỉ khi chỉnh ngưỡng / chọn mô hình | Siêu tham số và ngưỡng chỉ chọn trên `validation`; chỉ mở khóa `test` 1 lần sau khi đóng băng mô hình | Lưu timestamp đóng băng trong `experiment.json` |
| Rò rỉ cột định danh / nhãn / metadata | Cưỡng chế schema loại bỏ `forbidden_model_inputs` trước khi đưa vào `Pipeline` | Unit test + Leakage test kiểm tra tên cột `X` |
| Rò rỉ từ K-Means vào kiểm thử giám sát | Không dùng nhãn cụm làm đặc trưng đầu vào kiểm thử nếu K-Means đã thấy `val`/`test`; nếu dùng đặc trưng cụm thì phải fit K-Means riêng trong `train` | Tách nhánh kiểm thử rõ ràng |

---

## 6. Đóng gói mô hình & Suy luận file tải lên (Phase 3–4) `[PROPOSED]`

Mỗi mô hình lưu tại `models/artifacts/` gồm bundle kiểm soát chặt chẽ:
- `pipeline` đã fit + `thresholds` đã đóng băng + `feature_columns` (đúng thứ tự 61 cột) + `label_vocab` (đúng thứ tự cột) + `feature_config_id` (`librosa_v1_61f`) + mã hash dữ liệu huấn luyện + phiên bản thư viện + ngày huấn luyện.
- Khi người dùng tải file lên Streamlit ở giai đoạn sau: kiểm tra định dạng/kích thước/thời lượng -> giải mã an toàn -> trích xuất đúng 61 đặc trưng theo cùng `librosa_v1_61f` -> chạy suy luận -> hiển thị xác suất/nhãn dự đoán kèm cảnh báo độ bất định -> xóa ngay file tạm. Tuyệt đối không tải file `.joblib`/`.pkl` do người dùng bên ngoài upload.

---

## 7. Benchmark Học máy Độc lập cho Tập Dữ liệu Dự phòng (`src/classification/benchmark.py`)

Khi triển khai huấn luyện trên từng tập dữ liệu dự phòng có audio cục bộ xác minh, hệ thống tuân thủ cùng kiến trúc chống rò rỉ dữ liệu:

- **Hỗ trợ cả hai chế độ bài toán:**
  - *Single-label* (`GTZAN`, `FMA Small`): `DummyPriorBaseline`, `LogisticRegression`, `RandomForest`, `LinearSVC_Calibrated`, và `MelSpectrogramMLP` (trích xuất từ cache `mel_spectrograms.npz` 64 băng tần nếu khả dụng); báo cáo `Accuracy`, `Balanced Accuracy`, `Macro-F1`, `Micro-F1`, `Weighted-F1`, `Precision`, `Recall`, `mAP`, điểm từng lớp và ma trận nhầm lẫn `C × C`.
  - *Multi-label* (`MagnaTagATune`, `MTG-Jamendo`): Bọc `OneVsRestClassifier`, chọn từ vựng nhãn và tinh chỉnh ngưỡng riêng trên tập `train` / `validation`, báo cáo `Micro-F1`, `Macro-F1`, `mAP`, `Hamming Loss` và báo cáo từng nhãn.
- **Kiểm tra thư viện tùy chọn an toàn:** Trạng thái `xgboost` và `torch` được kiểm tra động qua `importlib.util.find_spec()` và ghi rõ `DEPENDENCY_UNAVAILABLE` trong `evaluation_report.json` nếu môi trường không cài đặt.
- **Lưu trữ Artifact Độc lập:** Lưu riêng tại `models/experiments/<dataset_id>/{model_config.json, evaluation_report.json, model_bundle.joblib}` và chỉ kích hoạt khi dữ liệu audio không phải dữ liệu tổng hợp (`allow_synthetic=False`).
