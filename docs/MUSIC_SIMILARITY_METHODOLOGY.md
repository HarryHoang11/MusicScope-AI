# Phương pháp luận Phân tích Độ tương đồng Âm nhạc — MusicScope AI

Tài liệu đặc tả module [`src/services/music_similarity.py`](../src/services/music_similarity.py), trực quan hóa [`src/visualization/similarity_charts.py`](../src/visualization/similarity_charts.py) và giao diện `13 · Music Similarity`.

## 1. Tách biệt Dữ liệu Thật & Dữ liệu Tổng hợp

Do dự án đang ở trạng thái **`REAL AUDIO FEATURES NOT AVAILABLE`** (chưa mở khóa kho tệp âm thanh MP3 MTG-Jamendo thật), hệ thống phân tách rõ hai nguồn đầu vào:
1. **Metadata-based Similarity (Dữ liệu thật — 55.609 bản nhạc):** chỉ sử dụng các biến số thực sự tồn tại trong `metadata_catalog.parquet` (`duration_seconds`, `n_genre_tags`, `n_instrument_tags`, `n_mood_theme_tags`, `n_total_tags`). Đầu ra mang nhãn bắt buộc `METADATA-BASED ANALYSIS — NOT REAL AUDIO ANALYSIS | REAL AUDIO FEATURES NOT AVAILABLE`.
2. **Synthetic 65-Feature Preview (Chỉ kiểm thử UI):** dùng 65 đặc trưng Librosa từ `synthetic_audio_features.parquet`, luôn gắn cảnh báo `SYNTHETIC DATA`. Không sử dụng bất kỳ đặc trưng Spotify nào.

## 2. Chống Rò rỉ Dữ liệu & Tiền xử lý Đầu vào

- **Fit Scaler theo tập tham chiếu (`train`):** Các bộ chuẩn hóa (`StandardScaler`, `MinMaxScaler`, `RobustScaler`) và `SimpleImputer(strategy="median")` chỉ được `.fit()` trên phân tập `train` rồi mới `.transform()` toàn bộ danh mục để loại trừ data leakage.
- **Lọc tự động:** Tự động gộp trùng theo `track_id`, loại bỏ đặc trưng hằng số ($\sigma \le 10^{-12}$) trước khi tính khoảng cách, và kiểm tra điều kiện hạng / điều kiện nghịch đảo của ma trận hiệp phương sai khi dùng Mahalanobis.
- **Bảo vệ Vector 0:** Khi người dùng dùng Cosine Similarity và bản nhạc truy vấn hoặc bản nhạc ứng viên có chuẩn $L_2 = 0$, hệ thống cảnh báo an toàn thay vì trả về `NaN`.

## 3. Bốn Phép đo Khoảng cách & Tối ưu Bộ nhớ

1. **Cosine Similarity:** đo góc giữa hai vector đặc trưng ($\cos \theta \in [-1, 1]$), quy đổi độ tương đồng chuẩn hóa và khoảng cách $1 - \cos\theta$; bền vững với tỷ lệ biên độ nhưng bỏ qua độ lớn tuyệt đối.
2. **Euclidean Distance ($L_2$):** đo khoảng cách hình học trực tiếp trên không gian đã chuẩn hóa; nhạy với chiều có phương sai/ngoại lai lớn.
3. **Manhattan Distance ($L_1$):** cộng sai khác tuyệt đối từng trục đặc trưng; ổn định hơn Euclidean trước một số cực trị đơn lẻ và giải thích đóng góp theo từng chiều dễ dàng (`feature_contributions_pct`).
4. **Mahalanobis Distance:** chuẩn hóa theo ma trận hiệp phương sai nghịch đảo (pseudo-inverse với điều chỉnh số học); chỉ kích hoạt khi số mẫu vượt số chiều và ma trận không suy biến.

**Tối ưu quy mô lớn ($N = 55.609$):** `search_similar_tracks()` tính trực tiếp khoảng cách $1 \times N$ với vector truy vấn ($O(N \cdot d)$ bộ nhớ) thay vì khởi tạo ma trận $N \times N$ (~24 GB RAM), sau đó chỉ tính ma trận heatmap cục bộ `(K + 1) × (K + 1)` giữa Track Truy vấn và Top-$K$ kết quả.
