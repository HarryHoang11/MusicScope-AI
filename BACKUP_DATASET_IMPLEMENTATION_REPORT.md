# BACKUP DATASET IMPLEMENTATION REPORT — MusicScope AI

- **Ngày hoàn tất kiểm toán & triển khai:** `2026-12-05`
- **Workspace:** `D:\CSA\MusicScope AI`
- **Môi trường Python:** `.venv` (`Python 3.14.8`, `librosa 1.0.1`, `soundfile 0.14.0`, `scikit-learn 1.9.1`, `streamlit 1.67.0`)
- **Trạng thái nguồn chính MTG-Jamendo:** `metadata_tracks_count = 55,609`, `license_eligible_count = 36,728`, `pilot_candidates_count = 349`, `audio_status = BLOCKED`, `trained_model_available = False`, `spotify_allowed = False` (giữ nguyên toàn vẹn Phase 2, không giả lập hay ghi đè).
- **Trạng thái tích hợp tập dự phòng:** **`VERIFIED (GTZAN Audio + Features + ML Benchmark) / METADATA VERIFIED (MagnaTagATune & FMA Small)`**

---

## 1. Tóm tắt Quy trình 7 Giai đoạn

### Giai đoạn 1 — Kiểm toán Repository Gốc
- Ghi nhận đầy đủ kiến trúc thực tế tại [BACKUP_DATASET_AUDIT.md](BACKUP_DATASET_AUDIT.md).
- Bảo toàn 100% bất biến kiểm thử hiện có: `15` route tiếng Việt trong `src/i18n/vi.py`, banner chặn MTG-Jamendo, schema `librosa_v1_65f` và `0` dữ liệu/đặc trưng Spotify.

### Giai đoạn 2 — Kiểm chứng Nguồn, Giấy phép, Checksum & Toàn vẹn Audio Thực tế

| Tập dữ liệu | Nguồn xác minh HTTP | Tình trạng Tải cục bộ | Giấy phép & Giới hạn | Kết quả Kiểm toán Toàn vẹn |
|---|---|---|---|---|
| **MTG-Jamendo (Primary)** | Repo `cafd8e20c2` (`55,609` tracks metadata) | Metadata cục bộ xác minh; `0` audio cục bộ (`BLOCKED`) | Track-level Creative Commons + metadata `CC BY-NC-SA 4.0` | `36,367` track sạch hợp lệ dùng nhãn thể loại trong `metadata_catalog.parquet`; audio pilot chưa mở khóa. |
| **MagnaTagATune (Backup Priority 1)** | `mirg.city.ac.uk` (`HTTP 200` cho CSV & `mp3.zip.001..003`, tổng `2,972,769,864` bytes) | Đã tải & khớp SHA-256 `annotations_final.csv` (`21,517,373` B, `99b94e95...`) và `clip_info_final.csv` (`8,608,397` B, `cb6108a1...`). Audio `~2.77 GiB` chưa tải/giải nén do giới hạn tốc độ tải tuần tự `0.16–0.30 MB/s` (`~0` tệp `.mp3` cục bộ). | Nghiên cứu học thuật (Magnatune / Law et al., ISMIR 2009) | `25,863` clip tổng, `21,642` clip có nhãn (`4,221` clip có `0` tag), `188` thẻ đa nhãn, `230` nghệ sĩ. Phát hiện **45 nghệ sĩ giao nhau** nếu dùng tách thư mục `0-b / c / d-f`; adapter bắt buộc chia `GroupShuffleSplit` theo `artist_id` (`0` trùng lặp). |
| **GTZAN (Backup Priority 2)** | Gốc `opihi.cs.uvic.ca` lỗi `ConnectTimeout`; mirror Hugging Face `marsyas/gtzan` (`HTTP 200`) | **Đã tải & giải nén đầy đủ** `genres.tar.gz` (`1,226,192,050` B, SHA-256 LFS `b28cc067...`, MD5 `4c13f740...`) tại `data/backup/gtzan/genres/`. | Benchmark học thuật phi thương mại (**không có giấy phép nguồn mở chính thức**) | Lọc sạch `1,000` tệp sidecar macOS `._*`. Trên `1,000` tệp `.wav` (`22,050 Hz`): **`999` tệp hợp lệ**, **`1` tệp lỗi `jazz/jazz.00054.wav`** (`FAIL_SOUNDFILE_DECODE`), và **`14` tệp trùng byte SHA-256** (gồm cặp khác nhãn `metal.00058.wav == rock.00016.wav`). |
| **FMA Small (Backup Priority 3)** | `github.com/mdeff/fma` & `os.unil.cloud.switch.ch/fma/` (`HTTP 200`) | **Đã tải & giải nén** `fma_metadata.zip` (`358,412,441` B, **SHA-1 khớp chính thức `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`**). Đã xóa `echonest.csv` & `raw_echonest.csv` để tuân thủ quy tắc cấm Spotify. Gói `fma_small.zip` (`7,679,594,875` B) chưa tải cục bộ. | Metadata `CC BY 4.0`; Audio `Creative Commons` theo track (Defferrard et al., ISMIR 2017) | `tracks.csv` lọc tập `small`: **`8,000` bản nhạc**, `2,309` nghệ sĩ, `8` thể loại cân bằng, `0` nghệ sĩ giao nhau giữa `train/validation/test` gốc. |

Các manifest kiểm toán được lưu tại:
- `data/manifests/mtg_jamendo_manifest.json`
- `data/manifests/magnatagatune_manifest.json`
- `data/manifests/gtzan_manifest.json`
- `data/manifests/fma_small_manifest.json`

---

### Giai đoạn 3 — Hệ thống Dataset Adapters Độc lập
Đã triển khai tại `src/data/adapters/` kèm cấu hình `configs/datasets/datasets_registry.yaml`:
- `src/data/adapters/base_adapter.py`: hợp đồng `BaseDatasetAdapter`, `DatasetDescriptor`, `DatasetVerificationManifest`, `assign_artist_grouped_splits()`, `audit_audio_paths()`, `compute_file_digest()`.
- `src/data/adapters/mtg_adapter.py`: `MTGJamendoAdapter` bọc read-only siêu dữ liệu MTG-Jamendo và trạng thái `BLOCKED`.
- `src/data/adapters/magnatagatune_adapter.py`: `MagnaTagATuneAdapter` giữ nguyên 188 thẻ hoặc Top-k, chặn rò rỉ nghệ sĩ (`0` trùng giữa `train=15,886 / validation=2,646 / test=3,110`).
- `src/data/adapters/gtzan_adapter.py`: `GTZANAdapter` lọc sidecar `._*`, loại tệp hỏng theo kiểm định SoundFile/Librosa, cache SHA-256 archive.
- `src/data/adapters/fma_adapter.py`: `FMAAdapter` đọc `tracks.csv` multi-index, xác minh SHA-1 chính thức và phân tách nghệ sĩ.
- `src/data/adapters/dataset_registry.py`: `get_adapter()`, `inspect_all_datasets()`, `build_cross_dataset_summary_df()` với cờ `cross_taxonomy_comparable=False`.

---

### Giai đoạn 4 — Pipeline Trích xuất Đặc trưng & Bộ nhớ đệm (`src/feature_extraction/pipeline.py`)
Thực thi thực tế trên toàn bộ **1,000 ứng viên `.wav` của GTZAN** (`n_workers=6`, `target_sr=22050`, cửa sổ `30s`, `342.4s` tổng thời gian xử lý):
- **Kết quả trích xuất thực tế (`data/processed/cache/gtzan/extraction_status.json`):**
  - `extracted_count`: **`999`** bản nhạc (`65` đặc trưng bảng `librosa_v1_65f`: MFCC 1–13, Chroma 1–12, Spectral Centroid/Bandwidth/Rolloff/Contrast, ZCR, RMS, Tempo, Onset Strength).
  - `failed_count`: **`1`** (`jazz.00054.wav` ghi nhận chi tiết trong `failed_tracks.csv`, không làm sập pipeline).
  - `tempo_reliable_count`: **`999`**, `mel_cached`: **`True`** (`mel_spectrograms.npz`, shape `[64, 128]` `float16`, `13,046,877` B).
  - `features.parquet`: `601,995` B (`features_sha256 = 5b0e6536565cd3758ddd0c97e3ab6fcd9cdd983543b1b03966690e29894201ff`).

---

### Giai đoạn 5 — Đánh giá Học máy Độc lập trên Dữ liệu Audio Thật (`src/classification/benchmark.py` & `src/evaluation/metrics.py`)
- Mở rộng `src/evaluation/metrics.py` bổ sung `map` cho đa nhãn và `evaluate_single_label_predictions()` (`Accuracy`, `Balanced Accuracy`, `Macro/Micro/Weighted F1`, `Precision`, `Recall`, `mAP`, bảng từng lớp, ma trận nhầm lẫn `C × C`).
- Thực thi benchmark độc lập trên tập GTZAN thật (`seed=42`, chuẩn hóa chỉ khớp trên `train`, chọn mô hình chỉ trên `validation`, lưu artifact tại `models/experiments/gtzan/`):
  - **Kiểm toán chống rò rỉ trước huấn luyện:** Loại `2` hàng trùng SHA-256 khác nhãn (`metal.00058` / `rock.00016`) + `13` bản sao trùng byte -> **`984` track duy nhất** (`train=688`, `validation=147`, `test=149`).
  - **Trạng thái Backend tùy chọn:** `scikit-learn 1.9.1` (`AVAILABLE`); `xgboost` (`DEPENDENCY_UNAVAILABLE` — chưa cài đặt); `torch` (`DEPENDENCY_UNAVAILABLE` — chưa cài đặt); thay thế nhánh phổ bằng `MelSpectrogramMLP` (CPU scikit-learn `MLPClassifier` trên tóm tắt Log-Mel 192 chiều).
  - **Kết quả thực tế trên tập kiểm thử độc lập `Test` (`evaluation_report.json`):**

| Mô hình | Đặc trưng đầu vào | Validation Macro-F1 | Test Accuracy | Test Macro-F1 | Test Micro-F1 | Test mAP |
|---|---|---:|---:|---:|---:|---:|
| **`LinearSVC_Calibrated`** *(Best trên Val)* | `librosa_65f` | **`0.7268`** | `0.7047` | `0.6898` | `0.7047` | `0.7636` |
| **`RandomForest`** | `librosa_65f` | `0.6756` | **`0.7315`** | **`0.7307`** | **`0.7315`** | **`0.8032`** |
| **`LogisticRegression`** | `librosa_65f` | `0.7108` | `0.6913` | `0.6823` | `0.6913` | `0.7658` |
| **`MelSpectrogramMLP`** | `log_mel_summary_192d` | `0.4944` | `0.5302` | `0.5286` | `0.5302` | `0.6117` |
| **`DummyPriorBaseline`** | `librosa_65f` | `0.0185` | `0.1007` | `0.0183` | `0.1007` | `0.1000` |

- **F1 từng thể loại (`LinearSVC_Calibrated` trên Test):** `classical` (`0.9286`), `metal` (`0.8667`), `jazz` (`0.7879`), `blues` (`0.7742`), `pop` (`0.7500`), `hiphop` (`0.7059`), `reggae` (`0.6875`), `country` (`0.5625`), `disco` (`0.5185`), `rock` (`0.3158`). *(Với `RandomForest`: `classical=0.9333`, `metal=0.9333`, `jazz=0.8387`, `rock=0.6154`).*

---

### Giai đoạn 6 — Tích hợp Giao diện Streamlit (`dashboard/components/backup_datasets.py`)
Tích hợp trực tiếp vào `4` trang hiện có (giữ nguyên toàn vẹn `15` route trong `NAV_PAGES`, Dark-Navy theme `#0B1120` / `#22D3EE` và `width="stretch"` chuẩn Streamlit `1.67`):
- `pages/01_Overview.py`: **Dataset Status & Cross-Dataset Comparison** + nhật ký kiểm toán bản quyền, tệp hỏng & rò rỉ.
- `pages/03_Audio_Features.py`: **Feature Extraction Status** + khám phá phân bố đặc trưng GTZAN thật + bảng `failed_tracks.csv`.
- `pages/08_Genre_Classification.py`: Bảng xếp hạng mô hình tập dự phòng + trạng thái backend + cổng chặn trung thực cho các tập chưa có audio (`magnatagatune`, `fma_small`).
- `pages/09_Model_Evaluation.py`: KPI đánh giá chi tiết (`Macro-F1`, `Micro-F1`, `Precision`, `Recall`, `mAP`, `Accuracy`), bảng F1 từng lớp, Heatmap Ma trận nhầm lẫn `10 × 10` và nút tải `evaluation_report.json`.

---

### Giai đoạn 7 — Kiểm thử & Tài liệu
- **Kiểm tra biên dịch & phụ thuộc:** `python -m compileall -q app.py src dashboard pages tests` -> exit `0`; `pip check` -> `No broken requirements found.`
- **Toàn bộ bộ kiểm thử tự động (`python -m pytest -vv`):** **`135 passed in 109.22s (0 failed, 0 skipped)`** — giữ nguyên toàn bộ kiểm thử cũ và bổ sung `tests/unit/test_dataset_adapters.py`, `tests/unit/test_feature_cache_and_mel.py`, `tests/unit/test_ml_benchmark_and_single_label.py`, `tests/integration/test_backup_datasets_e2e.py`.
- **Cập nhật tài liệu:** [README.md](README.md), [DATASET_CARD.md](DATASET_CARD.md), [ML_DESIGN.md](ML_DESIGN.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## 2. Giới hạn Mở Còn Lại (Trung thực & Minh bạch)
1. **MTG-Jamendo audio (`BLOCKED`):** Vẫn `0` tệp audio cục bộ hợp lệ; mô hình chính trên MTG-Jamendo giữ nguyên trạng thái `MODEL_NOT_TRAINED`.
2. **MagnaTagATune & FMA Small audio:** Siêu dữ liệu và checksum đã xác minh đầy đủ, nhưng `0` tệp audio cục bộ được giải nén do kích thước gói nén lớn (`2.77 GiB` tốc độ `0.16–0.30 MB/s` cho MTT và `7.15 GiB` cho FMA Small); UI hiển thị trung thực `METADATA_VERIFIED_AUDIO_MISSING` và không huấn luyện mô hình giả.
3. **GTZAN License & Artist Overlap:** Không có giấy phép nguồn mở chính thức và thiếu `artist_id` trong metadata gốc (chỉ giảm thiểu trùng lặp byte SHA-256, không thể chặn trùng nghệ sĩ hoàn toàn như MagnaTagATune/FMA); chỉ sử dụng cho mục đích nghiên cứu/benchmark học thuật.
4. **Optional ML Backends:** `xgboost` và `torch` chưa cài đặt trong `.venv`, được ghi nhận rõ `DEPENDENCY_UNAVAILABLE` mà không ngụy tạo kết quả.
