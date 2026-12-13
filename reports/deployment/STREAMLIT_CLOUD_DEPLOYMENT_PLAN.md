# KẾ HOẠCH TRIỂN KHAI STREAMLIT COMMUNITY CLOUD — MUSICSCOPE AI

**Mục tiêu:** Đưa kho lưu trữ sạch `HarryHoang11/MusicScope-AI` lên GitHub và triển khai ứng dụng web phân tích nghiên cứu lên **Streamlit Community Cloud** an toàn, tái lập được, tuân thủ tuyệt đối bản quyền dữ liệu và không làm thất thoát dữ liệu cục bộ.

---

## 1. Chiến lược Nhánh & Quản trị Phiên bản Git

1. **Tình trạng trước thao tác của chủ dự án:**
   - Nhánh làm việc hiện tại: `phase-8-accuracy-reliability` tại `431b67963add25d0026d11a22feddbe39b4563a5`.
   - Remote hiện tại: `origin/phase-8-accuracy-reliability` ở `4e1c66786204f49f27eef896fbd51d893068af9c`.
   - Các thay đổi Phase 12/13 & Phase B–L đang nằm trên working tree (0 staged).
2. **Đóng gói commit có chọn lọc (Chủ dự án thực hiện sau khi rà soát):**
   - **Tuyệt đối không** dùng `git add .` hoặc `git add -A`.
   - Hoàn tác hoặc bỏ qua `6` tệp `outputs/exports/*_provenance.json` (`M` chỉ khác timestamp tiền-hardening).
   - Stage tường minh mã nguồn ứng dụng, cấu hình (`requirements.txt`, `pyproject.toml`, `.gitattributes`, `.github/workflows/accuracy-regression.yml`), `README.md`, mã di cư/kiểm toán (`src/`, `dashboard/`, `pages/`), JSON manifest `data/processed/unified/*.json` (và tùy chọn cặp parquet nghiên cứu `unified/*.parquet` chỉ `3.08 MiB` nếu muốn CI chạy đủ `test_phase13`), các unit/integration tests, và các báo cáo dưới `reports/`.
   - **Xác minh trước khi push:** `git status --short` không chứa `data/backup/`, `data/raw/`, `models/experiments/gtzan_v2/`, `dist/*.zip`, hay `outputs/exports/*`; `git rev-list --objects origin/phase-8-accuracy-reliability..HEAD` không chứa blob >= `50 MiB`.
3. **Đẩy nhánh & Đồng bộ `main`:**
   - Push `phase-8-accuracy-reliability` bằng lệnh thông thường (`git push origin phase-8-accuracy-reliability`). Không force-push trừ khi cần đối chiếu lại — chú ý 3 commit lịch sử viết lại (`2d57b14` -> `9f6e89c` -> `431b679`) đang đi thẳng từ `4e1c667`, nên push sẽ là fast-forward chuẩn!
   - Nếu Streamlit Community Cloud trỏ tới `main`, mở Pull Request từ `phase-8-accuracy-reliability` -> `main` sau khi GitHub Actions `MusicScope AI CI` xanh trên Python `3.12`, `3.13`, `3.14`.

---

## 2. Cấu hình Thiết lập trên Streamlit Community Cloud

Khi tạo app tại `https://share.streamlit.io`:

| Tham số trên giao diện Deploy | Giá trị cấu hình bắt buộc | Giải thích |
|---|---|---|
| **Repository** | `HarryHoang11/MusicScope-AI` | Repo chính thức |
| **Branch** | `phase-8-accuracy-reliability` (hoặc `main` sau merge) | Chứa toàn bộ bản sửa hardening |
| **Main file path** | `app.py` | Điểm vào chuẩn với theme Dark-Navy |
| **Python version** *(Advanced)* | **`3.12`** | Khớp `.devcontainer` và đã kiểm chứng thực tế trên Linux `3.12.16` + `libsndfile1` |
| **Secrets** *(Advanced)* | **Để trống** | App lõi không dùng API key; ngăn rủi ro lộ credentials |

Hệ thống Cloud sẽ tự đọc:
- `packages.txt` (`libsndfile1`, `ffmpeg`, xuống dòng `LF` đảm bảo bởi `.gitattributes`)
- `requirements.txt` (`streamlit>=1.67.0,<2.0.0`, `scikit-learn>=1.9.1,<1.10.0`, ...)
- `.streamlit/config.toml` (`theme.base = "dark"`, `enableXsrfProtection = true`, `gatherUsageStats = false`, `maxUploadSize = 50`).

---

## 3. Quy trình Nghiệm thu Ngay Sau Khi Deploy Lên Cloud (Live Smoke Checklist)

1. **Khởi động & Trang `app.py` / Sidebar:**
   - Xác nhận banner hiển thị chính xác `Audio MTG: 0 (BLOCKED)`, `Synthetic: TÁCH BIỆT`, và `GTZAN POC` nêu rõ trạng thái chưa nạp trọng số trên Cloud công khai.
2. **Trang `01_Overview.py` & `02_Dataset_Explorer.py`:**
   - Kiểm tra 4 thẻ dữ liệu hiện đúng `METADATA_VERIFIED_AUDIO_BLOCKED` (`MTG-Jamendo`: `55,609`) và `METADATA_VERIFIED_AUDIO_MISSING` (`FMA Small`: `8,000`, `MagnaTagATune`: `25,863`, `GTZAN`: `1,000` discovered / `984` eligible metadata, `0 WAV` trên Cloud).
   - Kiểm tra expander `Canonical Schema v2` hiển thị `90,472` bản ghi thống nhất.
3. **Trang `04`–`07`, `12`, `13` (Phân tích Khám phá & Tải xuống CSV):**
   - Kiểm tra đồ thị Plotly, KaTeX ở Trang `11`, bảng tương đồng Trang `13`, và bấm thử nút tải CSV để xác nhận xuất trực tiếp từ bộ nhớ không ghi lỗi quyền ổ đĩa.
4. **Trang `08_Genre_Classification.py` & `09_Model_Evaluation.py`:**
   - Xác nhận hiển thị thông báo `HybridSoftVoting_257d` (`INTERNAL_POC_ONLY`) không khả dụng trên bản triển khai công cộng và **không bao giờ hiển thị số liệu hay tên `LinearSVC_Calibrated` làm mô hình thay thế**.
5. **Trang `10_Audio_Analyzer.py`:**
   - Thử tải lên một tệp `.wav`/`.mp3` ngắn (`< 50 MB`) hoặc bấm phân tích âm thanh mẫu tích hợp; xác nhận trích xuất `65` đặc trưng DSP + spectrogram hoạt động bình thường và khung dự đoán POC hiện cảnh báo an toàn thay vì crash.
6. **Trang `14_Research_Reports.py`:**
   - Tạo báo cáo và tải tệp `.pdf` kiểm tra font tiếng Việt / `DejaVu Sans` không mất chữ, kích thước hợp lệ (~`165 KB`).

---

## 4. Kế hoạch Dự phòng & Khôi phục Sự cố (Rollback Plan)

- **Nếu GitHub push phát hiện tệp ngoài ý muốn trước khi đẩy:** Hủy staging hoặc `git reset --soft 4e1c667...` cục bộ **không bao giờ** đụng tới `data/backup/` hay bundle sao lưu ngoài repo `D:\CSA\backups\`.
- **Nếu bản deploy Cloud gặp sự cố phụ thuộc gói mới trên PyPI:** Khóa tạm phiên bản cụ thể trong `requirements.txt` dựa theo tổ hợp Linux Python `3.12.16` đã kiểm chứng (`streamlit==1.68.0`, `scikit-learn==1.9.1`, `pandas==3.1.2`, `numpy==2.5.5`).
- **Nếu cần quay về ảnh gốc lịch sử trước khi sửa Phase G2+H:** Tham chiếu cục bộ `refs/backup/pre-repair-9a4d015` và gói bundle tại `D:\CSA\backups\MusicScope-AI-pre-repair-20261213\musicscope-all-refs.bundle` luôn sẵn sàng ngoài GitHub.
