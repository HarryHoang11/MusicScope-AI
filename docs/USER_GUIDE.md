# MusicScope AI — Hướng dẫn Sử dụng Dashboard

## 1. Khởi chạy Giao diện

Từ thư mục gốc `D:\CSA\MusicScope AI`:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Dashboard mặc định mở tại địa chỉ cục bộ `http://localhost:8501` (hoặc qua URL Streamlit Community Cloud sau khi triển khai). Thanh điều hướng bên trái (Sidebar) hiển thị đầy đủ các trang phân tích (`01–10`, **Research & FAQ**, **Listener Trends**, **Music Similarity**, và **Research Reports**) bằng tiếng Việt cùng tình trạng kiểm chứng dữ liệu thời gian thực.

---

## 2. Hướng dẫn Chi tiết Từng Trang

| Trang | Tên Tiếng Việt | Nguồn Dữ liệu | Chức năng Chính |
|---|---|---|---|
| `app.py` | Trang chủ · Trung tâm điều hành | Siêu dữ liệu thật + Kiểm toán hệ thống | Tổng hợp KPI sẵn sàng dữ liệu, điều hướng nhanh và thông báo trạng thái Audio Pilot. |
| `01` | Tổng quan | Siêu dữ liệu thật đã xác minh | Biểu đồ Phễu khả dụng dữ liệu (`55.609` → `36.664` → `349` → `0`), phân bố giấy phép CC và bảng toàn vẹn `split-0`. |
| `02` | Khám phá dữ liệu | Siêu dữ liệu thật đã xác minh | Lọc tương tác theo Thể loại, `split-0`, Nhóm nhãn, Giấy phép CC, tìm kiếm nghệ sĩ/bài hát, phân trang bảng và xuất CSV hợp lệ kèm JSON nguồn gốc. |
| `03` | Đặc trưng âm thanh | Danh mục thật / Xem trước tổng hợp | Tra cứu đặc tả `65` đặc trưng Librosa tiếng Việt; bật **Chế độ Xem trước Dữ liệu Tổng hợp** để kiểm tra biểu đồ phân bố. |
| `04` | Phân tích thống kê | Xem trước tổng hợp (Audio thật bị chặn) | 13 chỉ số mô tả (`Range`, `CV%`), Khoảng tin cậy 90/95/99% (`SD`/`SE`/`CI`), kiểm tra giả định Shapiro–Wilk/Levene & 9 phép kiểm định giả thuyết kèm Effect Size. |
| `05` | Phân tích tương quan | Xem trước tổng hợp (Audio thật bị chặn) | Ma trận tương quan Pearson/Spearman/Kendall, xếp hạng cặp kèm 95% CI & BH-FDR, tương quan riêng phần (Partial Correlation) và cảnh báo nhân quả. |
| `06` | Phân cụm K-Means | Xem trước tổng hợp (Audio thật bị chặn) | Khảo sát `K` (Khuỷu tay WCSS + Silhouette + Davies–Bouldin), chiếu cụm lên PCA 2D, hồ sơ tâm cụm và đối chiếu thể loại hậu nghiệm. |
| `07` | Phân tích thành phần chính | Xem trước tổng hợp (Audio thật bị chặn) | Khớp `StandardScaler + PCA` hoàn toàn trên `train`, biểu đồ Scree (ngưỡng 80/90/95%), chiếu 2D/3D, trọng số tải và so sánh K-Means trước/sau PCA. |
| `08` | Phân loại thể loại nhạc | Xem trước tổng hợp (Audio thật bị chặn) | So sánh `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR` trên tập chia tách biệt nghệ sĩ kèm tinh chỉnh ngưỡng validation. |
| `09` | Đánh giá mô hình | Banner chặn rõ ràng + Xem trước tùy chọn | Luôn hiển thị **`MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN \| CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ \| LÝ DO: THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN`** khi chưa có audio thật; chế độ xem trước giúp kiểm tra đường cong PR, ma trận nhầm lẫn từng nhãn và độ nhạy ngưỡng. |
| `10` | Phân tích tệp âm thanh | Tệp âm thanh tải lên tức thời / Tín hiệu kiểm thử | Tải lên `.wav`, `.mp3`, `.flac`, `.ogg` (`<= 50 MB`) hoặc tạo sóng hài 440 Hz kiểm thử để xem Dạng sóng, Phổ Log-Mel, MFCC 1–13 và 65 đặc trưng âm học. Tệp tải lên được xóa ngay lập tức sau xử lý. |
| `11` (`Research & FAQ`) | Research & FAQ — Câu hỏi và phương pháp nghiên cứu | Siêu dữ liệu & Kiểm toán MTG-Jamendo đã xác minh | Hỏi đáp Định tính (7 câu) và Định lượng kèm công thức (10 câu), minh bạch nguồn MTG-Jamendo (`36.728` vs `36.664`), quyền giấy phép CC, tình trạng chặn audio thật, quy trình 10 giai đoạn và tài liệu tham khảo chính thức. |
| `12` (`Listener Trends`) | Listener Trends — Phân tích xu hướng và hành vi người nghe | 3 tầng tách biệt (`MTG Metadata` / `Khảo sát` / `Phiên nghe`) | Phân tích sở thích & so sánh hai nhóm (Wilson 95% CI, Chi-square Cramér's V, Mann–Whitney U), thói quen, tâm trạng, phân khúc đa chỉ số (`Silhouette`/`Davies–Bouldin`/`Calinski–Harabasz`), chuỗi Moving Average 3 tuần/7 ngày & Change Point Detection (`INSUFFICIENT DATA` khi thiếu dữ liệu). |
| `13` (`Music Similarity`) | Music Similarity — Phân tích độ tương đồng âm nhạc | Siêu dữ liệu thật (55.609 tracks) hoặc mẫu tổng hợp 65F | Truy vấn Top-K bài hát tương đồng bằng Cosine / Euclidean / Manhattan / Mahalanobis trên không gian fit theo `train`, giải thích đóng góp đặc trưng, Heatmap cục bộ, PCA 2D và Radar trực quan. |
| `14` (`Research Reports`) | Research Reports — Báo cáo nghiên cứu tự động | Kiểm toán dữ liệu thật & cấu hình tái lập | Chạy pipeline 10 bước theo yêu cầu (không chạy tự động khi tải trang) để sinh 7 loại báo cáo chuẩn 12 phần xuất 5 định dạng (`.md`, `.html`, `.pdf`, `.csv`, `.json`) kèm SHA-256 provenance. |

---

## 3. Lưu ý về Xuất Dữ liệu & Truy xuất Nguồn gốc

Mọi nút tải xuống CSV đều gọi `export_table_with_provenance()` để gắn tệp JSON nguồn gốc đi kèm (`data_status`, `dataset_version`, `spotify_data_used: false`). Luôn phân biệt rõ dữ liệu thật (`SIÊU DỮ LIỆU ĐÃ XÁC MINH`) và dữ liệu kiểm thử (`DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA)`).
