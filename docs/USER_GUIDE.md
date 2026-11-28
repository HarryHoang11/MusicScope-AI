# MusicScope AI — Hướng dẫn Sử dụng Dashboard

## 1. Khởi chạy Giao diện

Từ thư mục gốc `D:\CSA\MusicScope AI`:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Dashboard mặc định mở tại địa chỉ cục bộ `http://localhost:8501` (hoặc qua URL Streamlit Community Cloud sau khi triển khai). Thanh điều hướng bên trái (Sidebar) luôn hiển thị 10 trang phân tích bằng tiếng Việt cùng tình trạng kiểm chứng dữ liệu thời gian thực.

---

## 2. Hướng dẫn Chi tiết Từng Trang

| Trang | Tên Tiếng Việt | Nguồn Dữ liệu | Chức năng Chính |
|---|---|---|---|
| `app.py` | Trang chủ · Trung tâm điều hành | Siêu dữ liệu thật + Kiểm toán hệ thống | Tổng hợp KPI sẵn sàng dữ liệu, điều hướng nhanh và thông báo trạng thái Audio Pilot. |
| `01` | Tổng quan | Siêu dữ liệu thật đã xác minh | Biểu đồ Phễu khả dụng dữ liệu (`55.609` → `36.664` → `349` → `0`), phân bố giấy phép CC và bảng toàn vẹn `split-0`. |
| `02` | Khám phá dữ liệu | Siêu dữ liệu thật đã xác minh | Lọc tương tác theo Thể loại, `split-0`, Nhóm nhãn, Giấy phép CC, tìm kiếm nghệ sĩ/bài hát, phân trang bảng và xuất CSV hợp lệ kèm JSON nguồn gốc. |
| `03` | Đặc trưng âm thanh | Danh mục thật / Xem trước tổng hợp | Tra cứu đặc tả `65` đặc trưng Librosa tiếng Việt; bật **Chế độ Xem trước Dữ liệu Tổng hợp** để kiểm tra biểu đồ phân bố. |
| `04` | Phân tích thống kê | Xem trước tổng hợp (Audio thật bị chặn) | Thống kê mô tả (Trung bình, Trung vị, Yếu vị, IQR, Độ lệch, Độ nhọn, Ngoại lai), Shapiro–Wilk và kiểm định phi tham số Kruskal–Wallis. |
| `05` | Phân tích tương quan | Xem trước tổng hợp (Audio thật bị chặn) | Ma trận tương quan Pearson/Spearman, xếp hạng cặp kèm khoảng tin cậy 95% Fisher-z, hiệu chỉnh BH-FDR và biểu đồ phân tán. |
| `06` | Phân cụm K-Means | Xem trước tổng hợp (Audio thật bị chặn) | Khảo sát `K` (Khuỷu tay WCSS + Silhouette + Davies–Bouldin), chiếu cụm lên PCA 2D, hồ sơ tâm cụm và đối chiếu thể loại hậu nghiệm. |
| `07` | Phân tích thành phần chính | Xem trước tổng hợp (Audio thật bị chặn) | Khớp `StandardScaler + PCA` hoàn toàn trên `train`, biểu đồ Scree (ngưỡng 80/90/95%), chiếu 2D/3D, trọng số tải và so sánh K-Means trước/sau PCA. |
| `08` | Phân loại thể loại nhạc | Xem trước tổng hợp (Audio thật bị chặn) | So sánh `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR` trên tập chia tách biệt nghệ sĩ kèm tinh chỉnh ngưỡng validation. |
| `09` | Đánh giá mô hình | Banner chặn rõ ràng + Xem trước tùy chọn | Luôn hiển thị **`MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN \| CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ \| LÝ DO: THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN`** khi chưa có audio thật; chế độ xem trước giúp kiểm tra đường cong PR, ma trận nhầm lẫn từng nhãn và độ nhạy ngưỡng. |
| `10` | Phân tích tệp âm thanh | Tệp âm thanh tải lên tức thời / Tín hiệu kiểm thử | Tải lên `.wav`, `.mp3`, `.flac`, `.ogg` (`<= 50 MB`) hoặc tạo sóng hài 440 Hz kiểm thử để xem Dạng sóng, Phổ Log-Mel, MFCC 1–13 và 65 đặc trưng âm học. Tệp tải lên được xóa ngay lập tức sau xử lý. |

---

## 3. Lưu ý về Xuất Dữ liệu & Truy xuất Nguồn gốc

Mọi nút tải xuống CSV đều gọi `export_table_with_provenance()` để gắn tệp JSON nguồn gốc đi kèm (`data_status`, `dataset_version`, `spotify_data_used: false`). Luôn phân biệt rõ dữ liệu thật (`SIÊU DỮ LIỆU ĐÃ XÁC MINH`) và dữ liệu kiểm thử (`DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA)`).
