# MusicScope AI — Kiến trúc Hệ thống & Phân chia Module

**Trạng thái:** `PROPOSED` (Thiết kế kiến trúc Phase 1 — chưa triển khai code ứng dụng)

## 1. Cấu trúc thư mục chuẩn

```text
MusicScope AI/
├── app/                         # Giao diện Streamlit (Module 11)
│   ├── pages/                   # Các trang phân tích tương tác (Phase 3-4)
│   └── components/              # UI widgets dùng chung (biểu đồ, thông báo bản quyền)
├── src/                         # Logic nghiệp vụ, xử lý dữ liệu và ML tách biệt khỏi UI
│   ├── ingestion/               # Module 1: Data ingestion (metadata, license audit, manifests)
│   ├── audio/                   # Module 2: Audio processing (decode, validate, resample, crop)
│   ├── features/                # Module 3: Feature extraction (Librosa 61-feature Branch A)
│   ├── validation/              # Module 4: Data validation (schema, nulls, leakage gate)
│   ├── eda/                     # Module 5: Exploratory Data Analysis (stats, correlations, FDR)
│   ├── clustering/              # Module 6: Clustering (K-Means, Elbow, Silhouette, post-hoc profile)
│   ├── dimensionality/          # Module 7: Dimensionality reduction (PCA, variance, loadings, before/after)
│   ├── modeling/                # Module 8: Classification (Multi-label baselines, OVR models, thresholding)
│   ├── evaluation/              # Module 9: Model evaluation (Micro/Macro F1, Hamming, Subset Acc, reports)
│   └── visualization/           # Module 10: Visualization (Plotly/Matplotlib builders)
├── data/
│   ├── raw/
│   │   ├── metadata/            # TSV chính thức MTG-Jamendo + audio_licenses.txt (Phase 2)
│   │   └── audio/               # MP3 cục bộ đã qua license gate (gitignored)
│   ├── manifests/               # selected_tracks.csv, audio_licenses.csv, exclusions.csv
│   ├── interim/                 # Cache/tạm thời khi giải nén kiểm tra (gitignored)
│   ├── processed/               # Nhánh A (music_features.parquet) & Nhánh B (audio_label_manifest.parquet)
│   └── splits/                  # Danh sách track_id chính thức từ split-0 sau kiểm tra artist-disjoint
├── models/
│   ├── artifacts/               # Saved sklearn Pipelines + feature schema + thresholds (.joblib)
│   └── experiments/             # Experiment manifests (.json)
├── notebooks/                   # Notebook khám phá dữ liệu & kiểm chứng ý tưởng (không chứa logic production)
├── reports/
│   ├── figures/                 # Biểu đồ xuất ra
│   └── metrics/                 # Bảng tổng hợp kết quả đánh giá (.csv/.json)
├── tests/
│   ├── unit/                    # Unit tests cho từng module src/
│   ├── integration/             # Pipeline end-to-end tests
│   └── leakage/                 # Kiểm thử tự động chống artist leakage & preprocessing leakage
├── configs/
│   └── project_config.yaml      # Cấu hình tập trung cho schema, audio, ML và governance
├── docs/
│   ├── ARCHITECTURE.md          # Tài liệu kiến trúc chi tiết (tệp này)
│   └── PHASE2_PLAN.md           # Kế hoạch triển khai chi tiết Phase 2
├── PROJECT_SPEC.md              # Đặc tả dự án (MSAI-PS-001)
├── RESEARCH_PLAN.md             # Kế hoạch nghiên cứu (MSAI-RP-001)
├── DATASET_CARD.md              # Hồ sơ dữ liệu & giấy phép (MSAI-DC-001)
├── ML_DESIGN.md                 # Thiết kế Machine Learning (MSAI-ML-001)
├── ACCEPTANCE_CRITERIA.md       # Tiêu chí nghiệm thu (MSAI-AC-001)
├── pyproject.toml               # Khai báo metadata dự án & tương thích dependency
├── .gitignore                   # Ngăn chặn commit raw audio, secrets, artifacts lớn
└── README.md                    # Chỉ mục tài liệu Phase 1
```

## 2. Trách nhiệm và Ranh giới 11 Module

| # | Module | Thư mục | Đầu vào | Đầu ra | Ràng buộc chính |
|---|---|---|---|---|---|
| 1 | Data ingestion | `src/ingestion/` | TSV chính thức, `audio_licenses.txt`, `sha256` | `manifests/*.csv`, Nhánh B thô | Kiểm tra SHA256; không bỏ qua license gate; không dùng dữ liệu Spotify |
| 2 | Audio processing | `src/audio/` | File audio cục bộ hoặc bytes upload | Mảng sóng chuẩn hóa (`sr=22050`, mono, window 30s) | Xác thực dung lượng/định dạng/duration; xóa tạm file upload sau xử lý |
| 3 | Feature extraction | `src/features/` | Tín hiệu audio đã chuẩn hóa | Nhánh A (`music_features.parquet`, 61 đặc trưng) | Thuần Librosa; gắn `feature_config_id`; tuyệt đối không gán nhãn Spotify |
| 4 | Data validation | `src/validation/` | Nhánh A, Nhánh B, `splits/` | Báo cáo kiểm định Pass/Fail | Chặn trùng `track_id`, chặn trùng `artist_id`/`sha256` xuyên split (STOP-AND-REPORT) |
| 5 | Exploratory Data Analysis | `src/eda/` | Nhánh A + Nhánh B (`train`/analysis) | Bảng thống kê, ma trận tương quan, Benjamini-Hochberg | Không suy diễn nhân quả; giữ bản sao đặc trưng thô |
| 6 | Clustering | `src/clustering/` | Ma trận số đã scale từ Nhánh A | Nhãn cụm, Elbow/Silhouette/DB, profile cụm | Không dùng nhãn thể loại khi fit; phân tích thành phần genre chỉ thực hiện post-hoc |
| 7 | Dimensionality reduction | `src/dimensionality/` | Ma trận số đã scale | Thành phần PCA, explained variance, loadings, so sánh trước/sau | Không fit PCA trên validation hoặc test |
| 8 | Classification | `src/modeling/` | `X_features` (`train`/`val`), `Y_genre` | Sklearn Pipeline đã fit, ngưỡng validation, artifact | Tách biệt hoàn toàn ID/path/metadata khỏi `X`; chỉ chỉnh ngưỡng trên validation |
| 9 | Model evaluation | `src/evaluation/` | Dự đoán trên `val`/`test` | Micro/Macro F1, Precision, Recall, Hamming Loss, Subset Acc | Chỉ đánh giá test một lần sau khi đóng băng mô hình & ngưỡng |
| 10 | Visualization | `src/visualization/` | Bảng kết quả từ EDA, PCA, Clustering, Eval | Đối tượng Plotly Figure / Matplotlib | Hiển thị đơn vị, chú giải, không hardcode số liệu |
| 11 | Streamlit interface | `app/` | Artifacts đã lưu, dữ liệu đã validate, upload người dùng | Ứng dụng web tương tác đa trang | Không chứa logic fit/train nặng trực tiếp; hiển thị rõ nguồn, giấy phép và giới hạn |

## 3. Luồng dữ liệu giữa Hai Nhánh

1. **Tải & Kiểm định nguồn (`src/ingestion` -> `src/validation`)**: đọc TSV chính thức (`split-0`), phân tích `audio_licenses.txt`, đối chiếu checksum và xác nhận không giao nhau `artist_id` giữa `train`, `validation`, `test`.
2. **Xây dựng Nhánh B (`audio_label_manifest`)**: lưu `track_id`, `artist_id`, `genre_tags`, `instrument_tags`, `mood_theme_tags`, `official_split_id`/`split_name`, `audio_relative_path`, và thông tin `license`.
3. **Xử lý Audio & Xây dựng Nhánh A (`src/audio` -> `src/features`)**: giải mã các track đạt chuẩn từ Nhánh B, trích xuất 61 đặc trưng số bằng Librosa và liên kết 1-1 qua `track_id`.
4. **Phân tích & Mô hình hóa (`src/eda`, `src/clustering`, `src/dimensionality`, `src/modeling`, `src/evaluation`)**: loại bỏ toàn bộ cột định danh/nhãn/provenance qua tường lửa leakage trước khi đưa `X_features` vào K-Means, PCA và Multi-label Classification.
5. **Trình diễn (`src/visualization` -> `app/`)**: đọc các kết quả đã kiểm chứng hoặc chạy inference trên file người dùng tải lên qua cùng pipeline trích xuất đặc trưng.

## 4. Kiến trúc Mở rộng cho Tập Dữ liệu Dự phòng (`src/data/adapters/` & Feature Cache)

1. **`src/data/adapters/` (`base_adapter.py`, `mtg_adapter.py`, `magnatagatune_adapter.py`, `gtzan_adapter.py`, `fma_adapter.py`, `dataset_registry.py`)**: Cung cấp hợp đồng thống nhất (`DatasetDescriptor`, `DatasetVerificationManifest`, `load_metadata`, `inspect_status`) trong khi giữ nguyên tuyệt đối hệ phân loại nhãn gốc và tách tập không rò rỉ của từng bộ dữ liệu.
2. **`src/feature_extraction/pipeline.py`**: Thực hiện giải mã audio một lượt kèm kiểm tra SoundFile/Librosa, tính `65` đặc trưng bảng (`librosa_v1_65f`), đánh giá `tempo_reliable`, tùy chọn lưu nén `mel_spectrograms.npz` (`64×128 float16`), ghi nhật ký lỗi không bỏ sót `failed_tracks.csv` và tái sử dụng cache theo `audio_sha256` + kích thước tệp tại `data/processed/cache/<dataset_id>/`.
3. **`src/classification/benchmark.py` & `src/services/backup_dataset_service.py`**: Điều phối đánh giá đơn nhãn / đa nhãn cô lập theo từng `dataset_id`, xuất artifact chuẩn RFC-JSON vào `models/experiments/<dataset_id>/` và cấp dữ liệu đã xác minh cho `dashboard/components/backup_datasets.py`.
