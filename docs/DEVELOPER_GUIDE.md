# MusicScope AI — Hướng dẫn Dành cho Kỹ sư Phát triển

## 1. Môi trường & Quản lý Thư viện

- **Phiên bản Python:** Môi trường phát triển `.venv` sử dụng `Python 3.14.8` (trên Streamlit Community Cloud chọn `Python 3.12`). Không dùng alias Python của Windows Store.
- **Tệp phụ thuộc:**
  - `pyproject.toml`: Khai báo chuẩn cấu trúc gói (`src*`, `dashboard*`) và khoảng phiên bản thư viện.
  - `requirements.txt`: Danh sách runtime tối giản tương thích container Linux trên Streamlit Community Cloud (`streamlit`, `pandas`, `numpy`, `scipy`, `statsmodels`, `scikit-learn`, `librosa`, `soundfile`, `plotly`, `matplotlib`, `seaborn`, `pyarrow`, `PyYAML`, `joblib`, `requests`).
  - `requirements-lock.txt`: Bản `pip freeze` đầy đủ cho môi trường phát triển cục bộ `.venv`.
  - `packages.txt`: Gói Debian hệ thống (`libsndfile1`, `ffmpeg`, chuẩn xuống dòng `LF`).

---

## 2. Kiến trúc Mô-đun (`src/`)

- `src/i18n/vi.py`: Trung tâm quản lý chuỗi giao diện tiếng Việt, danh mục điều hướng `NAV_PAGES`, từ điển nhãn trạng thái `STATUS_TEXT` và ánh xạ cột hiển thị `COLUMN_DISPLAY_MAP` (chỉ đổi tên ở tầng UI, không đụng schema lưu trữ).
- `src/config.py`: Định nghĩa đường dẫn gốc `PROJECT_ROOT`, cấu hình YAML và `inspect_platform_status()` (có cơ chế fallback tự động sang `data/metadata/metadata_catalog.parquet` và `outputs/tables/verified_license_distribution.csv` khi deploy từ Git clone).
- `src/audio/validator.py`: Kiểm định tệp âm thanh (`AudioValidationResult`, SHA-256, giải mã hai lớp SoundFile + Librosa, kiểm tra hữu hạn/cắt xén/thời lượng).
- `src/ingestion/`: Đọc TSV siêu dữ liệu MTG-Jamendo, chuẩn hóa giấy phép CC, kiểm toán rò rỉ `split-0` (`split_audit.json`) và kiểm tra bảo mật kho lưu trữ `.tar` (`archive_pilot.py`).
- `src/preprocessing/dataset_builder.py`: Gộp siêu dữ liệu chính thức thành `metadata_catalog.parquet`; chặn rò rỉ cột định danh/nhãn qua `assert_no_leakage_columns()`; sinh `synthetic_audio_features.parquet` tách biệt nghệ sĩ theo tập chia.
- `src/feature_extraction/extractor.py`: Trích xuất 65 đặc trưng âm học (`FEATURE_NAMES`, `librosa.feature.tempo`) và chặn chạy trên Pilot nếu `pilot_actual.csv` rỗng.
- `src/statistical_analysis/`, `src/clustering/`, `src/dimensionality_reduction/`: Các pipeline phân tích thống kê, BH-FDR, K-Means không dùng nhãn và PCA chỉ khớp trên `train`.
- `src/classification/multilabel.py` & `src/evaluation/metrics.py`: Pipeline OVR đa nhãn, cổng chặn huấn luyện/lưu mô hình thật khi `audio_status != "VERIFIED"`.
- `src/visualization/`, `src/reporting/`, `src/services/`: Lớp vẽ biểu đồ Plotly/Matplotlib, sinh báo cáo Markdown/HTML/JSON tiếng Việt và facade giao tiếp cho `pages/*.py`.

---

## 3. Quy trình Kiểm thử Bắt buộc Trước khi Phát hành

```powershell
.\.venv\Scripts\python.exe -m compileall -q app.py src dashboard pages
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -vv
.\.venv\Scripts\python.exe scripts\build_notebooks.py --execute
```

Tất cả kiểm thử phải đạt 100%, không bỏ qua hay nới lỏng assertion, và tuyệt đối không đưa `data/raw/`, `data/interim/`, `.venv/`, secrets hoặc mô hình tổng hợp lên GitHub.
