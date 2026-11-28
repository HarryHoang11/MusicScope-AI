# MusicScope AI — Master Implementation Baseline (Phase 0 Audit)

**Thời điểm kiểm toán:** 2026-11-28  
**Workspace:** `D:\CSA\MusicScope AI`  
**Trạng thái ban đầu trước triển khai Master Implementation:**

## 1. Môi trường & Công cụ `[VERIFIED]`

- **Python trong `.venv`:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe` — **Python 3.14.8** (64-bit).
- **Dung lượng đĩa trống ổ `D:`:** `52,325,654,528` bytes (`~48.73 GiB`).
- **Thư viện đã có trong `.venv` lúc bắt đầu Phase 0:** `pandas 3.1.1`, `numpy 2.5.5`, `scipy 1.18.1`, `scikit-learn 1.9.1`, `librosa 1.0.1`, `soundfile 0.14.0` (`libsndfile 1.2.2`), `plotly 7.2.0`, `matplotlib 3.11.2`, `streamlit 1.67.0`, `PyYAML 6.0.4`, `pyarrow 26.0.1`, `pytest 9.2.0`, `joblib 1.6.0`, `requests 2.34.2`.
- **Thư viện thuộc Technology Stack còn thiếu trong `.venv` lúc bắt đầu Phase 0:** `seaborn`, `statsmodels`, `nbformat`, `nbconvert`, `ipykernel` (chỉ cài bổ sung từ cache wheel cục bộ bằng `--upgrade-strategy only-if-needed`, không nâng cấp hàng loạt gói đã khóa). Không có `playwright`, `kaleido`, `reportlab` và `ffmpeg`.

## 2. Trạng thái Dữ liệu & Báo cáo Phase 2 / 2.1 / 2.2 `[VERIFIED]`

- **Metadata chính thức MTG-Jamendo (commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`):** Đã tải 31 tệp vào `data/raw/metadata/` (`55,609` tracks trong `raw_30s_cleantags_50artists.tsv`, `3,565` artists, `195` tags = `95` genre + `41` instrument + `59` mood/theme).
- **Artist-disjoint split (`data/splits/split_audit.json`):** `split-0` đạt `0` giao nhau `artist_id` và `track_id` (`PASS`), nhưng có **25 nhóm SHA-256 audio trùng byte xuyên split** (`62` tracks ở `autotagging`, `60` tracks ở `autotagging_genre`).
- **License Audit (`data/manifests/audio_licenses.csv`):** Đã phân loại `55,701` bản ghi (`ELIGIBLE = 36,728`, `EXCLUDED / REQUIRES_REVIEW = 18,973` gồm toàn bộ `ND` và `License Art Libre`).
- **Pilot Candidates (`data/manifests/pilot_candidates_proposed.csv`):** `349` tracks bucket `10` (`train=211`, `validation=61`, `test=77`), đã loại trừ `ND` và trùng SHA-256 xuyên split.
- **Tình trạng Audio Pilot thực tế:** `data/interim/raw_30s_audio-10.tar` **`MISSING`** (`0` file `.mp3` trong `data/raw/audio/` và `data/interim/audio_pilot/`). Phase 2.1 Gate = **`BLOCKED`**, Phase 2.2 = **`PARTIALLY_RESOLVED`**, chuyển Phase 3 = **`BLOCKED`**.

## 3. Mã nguồn & Kiểm thử hiện có lúc bắt đầu Phase 0 `[VERIFIED]`

- **Modules đã triển khai (`src/`):** `src/ingestion/` (`metadata.py`, `licenses.py`, `channels.py`, `pilot.py`, `archive_pilot.py`), `src/validation/splits.py`, `src/audio/validator.py`.
- **Thư mục đích chưa có mã nguồn:** `app.py`, `dashboard/`, `pages/`, `src/preprocessing/`, `src/feature_extraction/`, `src/statistical_analysis/`, `src/clustering/`, `src/dimensionality_reduction/`, `src/classification/`, `src/evaluation/`, `src/visualization/`, `src/reporting/`, `src/services/`, `notebooks/`, `outputs/`, `data/synthetic/`.
- **Bộ kiểm thử nền ban đầu:** `21 passed` trong `.venv` (`tests/leakage/`, `tests/unit/`).

## 4. Cam kết bảo toàn trong Master Implementation

1. Không xóa hay ghi đè các báo cáo Phase 2/2.1/2.2 và các manifest gốc (`audio_licenses.csv`, `exclusions.csv`, `pilot_candidates_proposed.csv`, `pilot_actual.csv`, `pilot_missing.csv`, `split_audit.json`, `download_manifest.json`).
2. Không tự động đổi trạng thái Phase 2.1 thành `PASS` hoặc huấn luyện mô hình trên dữ liệu audio chưa xác minh.
3. Mọi minh họa chạy trên dữ liệu tổng hợp (`data/synthetic/`) đều gắn nhãn rõ **`SYNTHETIC DATA — FOR UI/TESTING ONLY`** và tách biệt hoàn toàn khỏi MTG-Jamendo.
