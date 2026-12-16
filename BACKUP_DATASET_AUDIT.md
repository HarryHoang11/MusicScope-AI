# BACKUP DATASET AUDIT — KIỂM TOÁN KIẾN TRÚC & KHẢ NĂNG TÍCH HỢP NGUỒN DỮ LIỆU DỰ PHÒNG

- **Dự án:** MusicScope AI (`D:\CSA\MusicScope AI`)
- **Ngày kiểm toán:** `2026-12-05`
- **HEAD Git hiện hành:** `8211f8f7f4619f3440f94b7920f3f9f2e16ca90f` (`69` tệp staged từ Phase 8.4 được bảo toàn nguyên vẹn; chưa sửa kiến trúc)
- **Môi trường phần cứng & runtime xác minh:** Windows 64-bit, `47.34 GB` trống trên `D:`, `Python 3.14.8` (`.venv`), `librosa 1.0.1`, `soundfile 0.14.0`, `scikit-learn 1.9.1`, `scipy 1.18.1`, `numpy 2.5.5`, `pandas 3.1.1`, `streamlit 1.67.0`, `pyarrow 26.0.1`; `torch=False`, `torchaudio=False`, `xgboost=False`, `lightgbm=False`.

---

## 1. Cấu trúc Repository & Khoảng cách giữa Tài liệu Thiết kế (Phase 1) và Mã Thực thi (Phase 2–8.6)

Kiểm tra trực tiếp cây thư mục và mã nguồn ghi nhận cấu trúc thực tế như sau:

1. **Tài liệu đặc tả nền tảng đã đọc:**
   - [PROJECT_SPEC.md](PROJECT_SPEC.md) (`MSAI-PS-001`): định nghĩa mục tiêu, 11 module, 61 đặc trưng (`librosa_v1_61f`), cấm Spotify/audio thô trong Git.
   - [DATASET_CARD.md](DATASET_CARD.md) (`MSAI-DC-001`): kiểm toán chi tiết schema TSV biến thiên cột (`TRACK_ID, ARTIST_ID, ALBUM_ID, PATH, DURATION, TAGS`), `audio_licenses.txt`, `split-0` artist-disjoint, và giới hạn `HTTP 403`/`404` của MTG-Jamendo.
   - [ML_DESIGN.md](ML_DESIGN.md) (`MSAI-ML-001`): tường lửa leakage `FORBIDDEN_MODEL_COLUMNS`, K-Means không giám sát + hậu kiểm, PCA fit chỉ trên `train`, `DummyPriorBaseline` + `LogisticRegression_OVR` + `RandomForest_OVR` + `LinearSVC_Calibrated_OVR`.
   - [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md), [RESEARCH_PLAN.md](RESEARCH_PLAN.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/MODEL_CARD.md](docs/MODEL_CARD.md), [configs/*.yaml](configs/project_config.yaml).
2. **Thư mục giữ chỗ cũ vs Mã chạy thực tế:**
   - Các thư mục Phase 1 `app/{components,pages}/.gitkeep`, `src/{eda,features,modeling,dimensionality}/.gitkeep` hiện trống.
   - Mã chạy thực tế nằm tại `app.py`, `pages/01..14`, `dashboard/`, `src/{config,audio,ingestion,preprocessing,feature_extraction,validation,statistical_analysis,clustering,dimensionality_reduction,classification,evaluation,visualization,reporting,i18n,listener_analytics,services}`.
3. **Sai lệch Schema Đặc trưng (`61f` vs `65f`):**
   - Tài liệu Phase 1 (`PROJECT_SPEC.md`, `ML_DESIGN.md`, `configs/project_config.yaml`) ghi `librosa_v1_61f` (61 đặc trưng).
   - Mã nguồn thực tế trong [configs/feature_config.yaml](configs/feature_config.yaml) và [src/feature_extraction/extractor.py](src/feature_extraction/extractor.py) đã mở rộng chuẩn hóa thành **`librosa_v1_65f`** (`65` đặc trưng = +`onset_strength_mean/std`, +`spectral_contrast_mean/std`). Hệ thống mới phải tái sử dụng chuẩn `65f` và đồng bộ tài liệu nếu cần.

---

## 2. Kiểm toán Pipeline Hiện hành (Data -> Features -> ML -> Evaluation -> UI)

### 2.1 Ingestion, Metadata Schema, Taxonomy & Validation (`BLOCKED` ở Audio MTG)
- `src/ingestion/`: `metadata.py`, `licenses.py`, `pilot.py`, `channels.py`, `archive_pilot.py` gắn chặt với định dạng MTG-Jamendo (`TRACK_ID`, `artist_id`, `split-0` 5 tệp TSV, `audio_licenses.txt`).
- `src/preprocessing/dataset_builder.py`: xây dựng `metadata_catalog.parquet` (`55,609` tracks, `36,664` hợp lệ trong catalog / `36,728` bản ghi giấy phép đủ điều kiện, `349` Pilot `211/61/77`, `0` audio cục bộ) và fixture tổng hợp `synthetic_audio_features.parquet` (`240` mẫu, `is_synthetic=True`).
- `src/validation/splits.py`: thực thi `audit_split_partitions()` và `audit_cross_split_checksums()` phát hiện trùng lặp nghệ sĩ / bản thu xuyên phân hoạch.
- **Khoảng trống:** Chưa có lớp trừu tượng (`DatasetAdapter` / `DatasetRegistry`) để nạp, chuẩn hóa manifest, kiểm toán license và quản lý trạng thái (`METADATA_ONLY`, `AUDIO_BLOCKED`, `AUDIO_VERIFIED`, `FEATURES_EXTRACTED`, `MODEL_TRAINED`) độc lập cho **MagnaTagATune**, **GTZAN**, và **FMA** mà không ép chung taxonomy.

### 2.2 Audio Processing & Feature Extraction (`src/audio/validator.py`, `src/feature_extraction/extractor.py`)
- **Tái sử dụng tốt:** `validate_audio_file()` kiểm tra tồn tại, dung lượng > 0, SHA-256, metadata `SoundFile`, giải mã `Librosa` (`sr=22050, mono=True`), phát hiện NaN/Inf và cắt ngắn. `extract_features_from_waveform()` trích xuất đủ `65` đặc trưng (MFCC 1..13, Chroma 1..12, Spectral Centroid/Bandwidth/Rolloff/Contrast, ZCR, RMS, Tempo, Onset Strength) trên cửa sổ trung tâm tối đa 30s.
- **Khoảng trống cho Giai đoạn 4:**
  - Chưa trích xuất được **Mel Spectrogram** lưu cache (cần cho đánh giá CNN / phân tích phổ đa dataset mà vẫn tối ưu dung lượng RAM/P2000 4GB VRAM).
  - `extract_pilot_feature_table()` chỉ đọc `pilot_actual.csv` cứng cho MTG-Jamendo; chưa hỗ trợ feature cache tổng quát theo `dataset_id` + `feature_config_id` + SHA-256 checksum, và chưa ghi nhận danh sách file lỗi có kiểm soát (`failed_tracks` manifest) thay vì nổ ngay giữa batch lớn (`RuntimeError` dừng toàn bộ vòng lặp).
  - Chưa ghi nhận cờ độ tin cậy của ước lượng Tempo (`tempo_reliable` khi tín hiệu quá tĩnh/ngắn).

### 2.3 Machine Learning, Evaluation & Inference (`src/classification/multilabel.py`, `src/evaluation/metrics.py`)
- **Tái sử dụng tốt:** `assert_artist_and_track_disjoint()`, `FORBIDDEN_MODEL_COLUMNS`, `tune_thresholds_on_validation()`, `DummyPriorBaseline` / `LogisticRegression_OVR` / `RandomForest_OVR` / `LinearSVC_Calibrated_OVR`, `bootstrap_metric_intervals()`, và `save_verified_model_bundle()` (chặn lưu mô hình tổng hợp).
- **Khoảng trống cho Giai đoạn 5:**
  1. Chỉ hỗ trợ multi-label phân tách `genre_tags`; chưa có nhánh **Single-label Multi-class Evaluation** kèm ma trận nhầm lẫn $C \times C$ cho **GTZAN** (10 thể loại) hay FMA top-genre.
  2. Chưa xuất tổng hợp **`mAP` (mean Average Precision)** ở từ điển `aggregate` và per-class metrics chung cho single/multi-label.
  3. Chưa hỗ trợ đánh giá kiến trúc **XGBoost** hoặc **CNN trên Mel Spectrogram** (lưu ý môi trường `.venv` hiện chưa cài `torch` và `xgboost`; nếu chưa cài hoặc thiếu tensor Mel Spectrogram phải báo `DEPENDENCY_UNAVAILABLE` trung thực, hoặc cung cấp kiến trúc NumPy/PyTorch tương thích sạch có cổng kiểm tra dependency mà không phá `requirements.txt` Cloud hoặc thêm API trả phí).
  4. Chưa lưu chuẩn hóa `models/experiments/<dataset_id>/` (`model_config.json` + `evaluation_report.json`) độc lập cho từng dataset và chặn so sánh điểm trực tiếp xuyên taxonomy nếu thiếu giải thích cảnh báo.

### 2.4 Giao diện Streamlit, Bảo mật & Bộ Kiểm thử (`117/117 PASS`)
- **Ràng buộc tương thích cực kỳ quan trọng từ Audit Tests:**
  - [tests/unit/test_localization_vi.py](tests/unit/test_localization_vi.py#L23-L57) khẳng định chặt `len(NAV_PAGES) == 15` và `len(PAGE_TEXT) == 15`, cùng các khóa `STATUS_TEXT` cố định. Không xóa hay hạ chuẩn test cũ! Do đó tích hợp Streamlit cho **Dataset Status**, **Dataset Comparison**, **Feature Extraction Status**, **Model Evaluation**, và **Research Metrics** nên tích hợp sạch vào các trang hiện có (`pages/01_Overview.py`, `pages/02_Dataset_Explorer.py`, `pages/03_Audio_Features.py`, `pages/08_Genre_Classification.py`, `pages/09_Model_Evaluation.py`) qua component dùng chung `dashboard/components/`, giữ nguyên toàn vẹn `15` tuyến điều hướng và chủ đề Dark-Navy.
  - [tests/unit/test_cloud_deployment_readiness.py](tests/unit/test_cloud_deployment_readiness.py) kiểm tra mọi top-level import trong runtime phải được khai báo trong `requirements.txt` -> Mọi dependency tùy chọn như `torch` hoặc `xgboost` KHÔNG được import trần ở top-level nếu không có trong `requirements.txt` (phải import lười hoặc kiểm tra qua `importlib` / gói `sklearn` chuẩn có sẵn).

---

## 3. Khả năng Tái sử dụng & Kế hoạch Kiến trúc Giai đoạn 2–7

| Hạng mục | Tái sử dụng nguyên vẹn | Mở rộng / Xây mới |
|---|---|---|
| Kiểm định Audio & SHA-256 | `src/audio/validator.py`, `compute_file_sha256()` | Kiểm tra trùng SHA-256 đa tập, kiểm tra sample rate & lỗi batch có log manifest |
| Đặc trưng Librosa `65f` | `FEATURE_DEFINITIONS`, `extract_features_from_waveform()` | Mel Spectrogram cache `.npz`/`.npy`, tempo confidence flag, feature cache theo `dataset_id` |
| Dataset Adapters *(Mới)* | Nối đọc MTG từ `src/config.py` & `dataset_builder.py` | `src/data/adapters/{base_adapter,mtg_adapter,magnatagatune_adapter,gtzan_adapter,fma_adapter,dataset_registry}.py` |
| ML & Evaluation | `assert_no_leakage_columns()`, `evaluate_multilabel_predictions()`, `DummyPrior/LR/RF/LinearSVC` | Single-label evaluator + confusion matrix, `mAP` trong aggregate, pipeline benchmark đa dataset + optional XGBoost/CNN (`PyTorch`/sklearn MLP fallback chỉ rõ backend) + `models/experiments/` |
| UI Streamlit | Dark-Navy CSS (`theme.py`), `render_kpi_card()`, `render_plotly_chart()`, `PAGE_TEXT["01","03","08","09"]` | Bảng trạng thái đa nguồn dữ liệu, so sánh taxonomy/split/license, trạng thái trích xuất cache, đánh giá mô hình thật vs `CHƯA CÓ MODEL ARTIFACT` |
| QA & Docs | Toàn bộ `117` test hiện hữu | Bổ sung unit + integration test đầy đủ cho adapters, extraction cache, ML single/multi-label, UI smoke, cập nhật `DATASET_CARD.md`, `ML_DESIGN.md`, `README.md`, và xuất `BACKUP_DATASET_IMPLEMENTATION_REPORT.md` |

---

## 4. Kết luận Giai đoạn 1

Kiến trúc hiện tại của **MusicScope AI** có nền tảng chống rò rỉ dữ liệu, Việt hóa, kiểm thử (`117/117`) và phân tách `MTG_JAMENDO` vs `SYNTHETIC` rất vững chắc. Điểm nghẽn duy nhất khiến hệ thống phụ thuộc hoàn toàn vào MTG-Jamendo là **thiếu tầng Adapter đa dataset**, **thiếu cơ chế feature cache + batch error isolation**, **thiếu benchmark single-label + mAP cho các bộ dữ liệu như GTZAN**, và **chưa tích hợp hiển thị trạng thái nguồn dữ liệu dự phòng trên Streamlit**.

Chuyển sang **Giai đoạn 2: Xác minh thực chứng nguồn tải, giấy phép và tệp tin chính thức của MagnaTagATune, GTZAN và FMA**.
