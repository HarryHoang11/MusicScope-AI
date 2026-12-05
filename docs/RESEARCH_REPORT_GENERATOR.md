# Hệ thống Tự động hóa Báo cáo & Pipeline Nghiên cứu — MusicScope AI

Tài liệu mô tả kiến trúc của [`src/services/research_report_generator.py`](../src/services/research_report_generator.py) và trang `14 · Research Reports`.

## 1. Bảy Loại Báo cáo Nghiên cứu Hỗ trợ (`REPORT_TYPES`)

1. `dataset_overview`: Kiểm toán siêu dữ liệu MTG-Jamendo (`55.609` track, `3.565` nghệ sĩ, giấy phép CC, tình trạng Audio Pilot).
2. `descriptive_stats`: Bảng 13 chỉ số thống kê mô tả, khoảng tin cậy 90/95/99% và tách biệt SD/SE/CI.
3. `correlation_analysis`: Tương quan Pearson / Spearman / Kendall kèm Fisher-$z$ CI và hiệu chỉnh BH-FDR.
4. `hypothesis_testing`: Kết quả kiểm định giả thuyết, giả định Shapiro–Wilk/Levene và Effect Size.
5. `music_similarity`: Truy vấn độ tương đồng kèm đóng góp đặc trưng và trạng thái dữ liệu.
6. `listener_trends`: Thống kê khảo sát ẩn danh Privacy by Design & trạng thái `INSUFFICIENT REAL LISTENER DATA`.
7. `comprehensive`: Tổng hợp đa mô-đun toàn dự án.

## 2. Cấu trúc Học thuật 12 Phần & Năm Định dạng Xuất

Mỗi báo cáo chứa đủ **12 phần bắt buộc**: Title, Abstract, Research Objectives, Dataset Description, Data Sources, Methodology, Statistical Results, Charts and Tables, Interpretation, Limitations, Conclusion, References.

Dữ liệu đầu ra được đóng gói đồng thời ra **5 định dạng**:
- **Markdown (`.md`)** và **HTML (`.html`)** (nhúng biểu đồ Matplotlib PNG base64).
- **PDF đa trang (`.pdf`)** dựng bằng `matplotlib.backends.backend_pdf.PdfPages` với font Unicode `DejaVu Sans` hỗ trợ đầy đủ dấu tiếng Việt, kèm Trang bìa & Mục lục, Biểu đồ nhúng, Bảng số liệu và footer số trang `Trang X / Y`.
- **CSV bảng số liệu (`.csv`)** và **JSON Provenance (`.json`)**.

## 3. Kiểm toán Provenance & Pipeline 10 Bước Tái lập

`run_reproducible_research_pipeline()` chỉ thực thi khi người dùng nhấn nút kích hoạt trên trang 14 (không chạy tác vụ nặng khi vừa tải trang), ghi nhận Input/Output/Status/Validation cho đủ **10 giai đoạn**:
`1. Data Validation` → `2. Data Cleaning` → `3. Feature Selection` → `4. Statistical Analysis` → `5. Similarity Analysis` → `6. Visualization` → `7. Interpretation` → `8. Report Generation` → `9. Export` → `10. Provenance Verification`.

Hồ sơ JSON Provenance luôn ghi rõ: `report_version`, `execution_timestamp_utc`, `dataset_version`, SHA-256 của từng tệp Parquet đã dùng, `sample_size`, `data_status`, `random_seed`, `software_versions`, `limitations`, `spotify_data_used: false`, `pii_excluded: true`, và `secrets_present: false`.
