# BÁO CÁO TƯƠNG THÍCH LINUX & PYTHON 3.12 (STREAMLIT COMMUNITY CLOUD)

- **Môi trường kiểm chứng thực tế:** WSL Linux (`x86_64`), **CPython `3.12.16`** (cấp phát qua `uv 0.13.15` sạch, không dùng chung `.venv` Windows), thư viện hệ thống âm thanh `libsndfile 1.2.2` / `ffmpeg`.
- **Đối chứng cục bộ:** Windows 11, **Python `3.14.8`** (`.venv`).

---

## 1. Phát hiện & Xử lý Lỗi Nghiêm trọng Từ Thực nghiệm Linux Python 3.12

Trong lần thử nghiệm đầu tiên trên Linux Python `3.12.16` với ràng buộc cũ của `requirements.txt` (`scikit-learn>=1.6.0,<2.0.0`):
1. Bộ cài giải phân giải `scikit-learn==1.10.0` và `streamlit==1.68.0`.
2. Khi chạy `joblib.load()` trên gói trọng số GTZAN v2 cục bộ (`models/experiments/gtzan_v2/model_bundle.joblib`, vốn được huấn luyện trên `scikit-learn==1.9.1`), Python 3.12 phát sinh lỗi:
   ```text
   TypeError: __cinit__() takes exactly 4 positional arguments (3 given)
   ```
   bên trong Cython `sklearn/tree/_tree.pyx` của `ExtraTreesClassifier` (`HybridSoftVoting_257d`), kèm `10` cảnh báo giải tuần tự hóa (`InconsistentVersionWarning`).
3. **Biện pháp khắc phục đã triển khai (Cả 2 lớp):**
   - **Tầng phụ thuộc (`requirements.txt` & `pyproject.toml`):** Siết ràng buộc sang **`scikit-learn>=1.9.1,<1.10.0`** và **`streamlit>=1.67.0,<2.0.0`**, đồng bộ khớp hoàn toàn giữa hai tệp (`test_platform_security_phase8_3.py` Pass `5/5`).
   - **Tầng runtime (`src/classification/gtzan_v2_trainer.py` & `src/services/backup_dataset_service.py`):** Bọc `joblib.load()` trong `try/except Exception` tại `predict_gtzan_v2_poc_from_waveform()`, và đối chiếu `software_versions.scikit_learn` trong `get_canonical_poc_model_status()` để chủ động đặt `available=False`, `sklearn_compatible=False` khi phát hiện lệch minor version thay vì crash Trang `10`.

---

## 2. Kết quả Cài đặt & Phiên bản Gói Trên Linux Python 3.12.16 (`requirements.txt`)

Lệnh kiểm tra: `uv venv /tmp/ms_py312 --python 3.12 --clear` -> `uv pip install -r requirements.txt pytest` -> `uv pip check`:
- **`uv pip check`:** `Checked 69 packages in 1ms — All installed packages are compatible` (`0` xung đột).
- **Phiên bản thực tế đã cài đặt trên Linux `3.12.16`:**
  - `streamlit==1.68.0`, `scikit-learn==1.9.1`, `pandas==3.1.2`, `numpy==2.5.5`, `scipy==1.18.1`
  - `librosa==1.0.1`, `soundfile==0.14.0`, `numba==0.68.1`, `soxr==1.2.0`
  - `plotly==7.2.0`, `matplotlib==3.11.2`, `seaborn==0.13.2`, `pyarrow==26.0.1`, `statsmodels==0.15.0`, `joblib==1.6.0`, `PyYAML==6.0.4`, `requests==2.34.2`, `pytest==9.2.0`.

---

## 3. Ma trận Kiểm chứng Mô phỏng Cloud (Case A & Case B trên Linux Python `3.12.16`)

### 3.1 Case A — Minimal Lightweight Cloud (`/tmp/cloud_sim_case_a`, `270` tệp, **`17.773 MiB`**)
*Loại trừ: `data/backup/`, `data/raw/`, `data/interim/`, `data/manifests/*.csv`, `data/processed/cache/`, `data/processed/cache_v2/`, `fma_small/precomputed_features.parquet`, `models/experiments/gtzan/`, `models/experiments/gtzan_v2/`, `dist/`, `notebooks/`, toàn bộ `reports/` **ngoại trừ `reports/archive_readiness_audit.json`**.*

- `python -m compileall -q app.py src dashboard pages tests`: **Exit 0**.
- `15/15` route Streamlit `AppTest`: **0 exception, 0 ghi tệp vào `outputs/exports/`, 0 fallback `LinearSVC_Calibrated`**.
  - Thời gian render nổi bật: `app.py` (`0.85s`), `01_Overview` (`1.92s`), `02_Dataset_Explorer` (`1.07s`), `08_Genre_Classification` (`0.17s`), `09_Model_Evaluation` (`0.21s`), `10_Audio_Analyzer` (`0.25s`), `14_Research_Reports` (`0.17s`).
- `get_dataset_status_bundle()` trả về trung thực: `mtg_jamendo = METADATA_VERIFIED_AUDIO_BLOCKED`, `gtzan / fma_small / magnatagatune = METADATA_VERIFIED_AUDIO_MISSING`, `audio_available = False`, `model_available = False`, `synthetic_records = 0`.
- `predict_gtzan_v2_poc_from_waveform()` với sóng sin `440 Hz` (3 giây): trả `available=False`, `best_model="HybridSoftVoting_257d"`, `0` crash.
- `generate_research_report("dataset_overview")`: sinh PDF hợp lệ **`165,177 bytes`** (`%PDF`).
- Pytest trọng điểm (`test_cloud_hardening_phase_b_e`, `test_cloud_deployment_readiness`, `test_platform_security_phase8_3`, `test_streamlit_smoke`): **`38 passed, 0 failed in 33.92s`**.

### 3.2 Case B — Full Git-Eligible Cloud Repo (`/tmp/cloud_sim_case_b`, `515` tệp, **`66.813 MiB`**)
*Chứa Group A + Group B + Group D (gồm `unified/`, `cache_v2/`, `precomputed_features.parquet`); **LOẠI TRỪ** toàn bộ `data/backup/`, `data/raw/`, `data/interim/`, `data/manifests/*.csv`, `models/experiments/gtzan_v2/`, `dist/`.*

- `python -m compileall -q app.py src dashboard pages tests`: **Exit 0**.
- `15/15` route Streamlit `AppTest`: **0 exception, 0 ghi tệp vào `outputs/exports/`, 0 fallback `LinearSVC_Calibrated`**.
  - `gtzan` capability: `metadata_available=True`, `audio_available=False`, `features_available=True` (`cache_v2` hiện hữu), `model_available=False` (vì `model_bundle.joblib` bị loại khỏi Git).
- `generate_research_report("dataset_overview")`: sinh PDF **`165,175 bytes`**.
- **Thử nghiệm nạp bundle thật read-only trên Linux Python `3.12.16` (`scikit-learn==1.9.1`):**
  `joblib.load()` + `predict_gtzan_v2_poc_from_waveform()` trên `HybridSoftVoting_257d` thành công với **`0` warnings** (`predicted_genre: "classical"`, `confidence: 0.5305`, `model_sha256: 061eaff4...`).
- **Full `pytest -rs` trên bản clone Cloud sạch `Case B` (Linux Python `3.12.16`):**
  **`259 passed, 0 failed, 15 skipped, 4 warnings in 151.24s (0:02:31)`** (Exit `0`).
  - 15 skip minh bạch gồm: `5` test GTZAN `research_local` cần WAV / `gtzan_v2` bị `.gitignore` (`test_phase7_integration` x3, `test_phase9_acceptance` x1, `test_synthetic_separation_phase6` x1), `5` test đọc manifest MTG cục bộ không commit (`test_archive_pilot`, `test_audio_manifest`, `test_license_parser`, `test_metadata_parser`, `test_track_uniqueness`), `5` test đọc notebook yêu cầu `nbformat` dev optional (`test_notebooks.py`; vẫn pass `9/9` khi có `[dev]`).

---

## 4. Kết luận Tương thích Hệ điều hành & Nền tảng

1. **Line endings (`packages.txt`):** `.gitattributes` ép `packages.txt text eol=lf` và `*.sh text eol=lf`, triệt tiêu rủi ro Windows `core.autocrlf=true` làm hỏng `packages.txt` trên Debian Cloud.
2. **Đường dẫn tệp & Render PDF:** `0` đường dẫn Windows trong mã nguồn runtime (`app.py`, `src/`, `dashboard/`, `pages/`). Font PDF `DejaVu Sans` thuộc `matplotlib` chạy gốc trên Debian không cần Microsoft TrueType fonts.
3. **Mạng & Ổ đĩa Read-Only / Ephemeral:** Mọi export CSV trên trang `04–10` đi qua `BytesIO` (`build_csv_export_bytes()`), không ghi ra cây Git `outputs/exports/`. Không gọi dịch vụ ngoài hoặc Spotify API khi render.
