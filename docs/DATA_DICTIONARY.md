# MusicScope AI — Từ điển Dữ liệu & Đặc trưng (Data Dictionary)

> **Quy tắc bảo toàn schema:** Tên cột vật lý trong `.parquet`, `.csv` và DataFrame xử lý bên dưới được giữ nguyên theo chuẩn kỹ thuật gốc để đảm bảo tương thích pipeline. Ở tầng giao diện Streamlit, lớp ánh xạ hiển thị (`src/i18n/vi.py`) tự động chuyển tiêu đề hiển thị sang tiếng Việt.

---

## 1. Danh mục Siêu dữ liệu Đã Xác minh (`data/metadata/metadata_catalog.parquet`)

Độ chi tiết: **1 dòng / 1 bản nhạc** (`55.609` dòng × `24` cột, đối chiếu từ `raw_30s_cleantags_50artists.tsv`).

| Tên cột gốc | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|
| `track_id` | string | Mã định danh duy nhất của bản nhạc Jamendo (VD: `track_0000214`) |
| `artist_id` | string | Mã định danh duy nhất của nghệ sĩ Jamendo |
| `album_id` | string | Mã định danh album (`album_*`) |
| `audio_relative_path` | string | Đường dẫn tương đối theo bucket (`<bucket>/<id>.mp3`) |
| `duration_seconds` | float | Thời lượng bản nhạc công bố trong siêu dữ liệu (giây) |
| `track_title` | string | Tên bản nhạc trích từ `raw.meta.tsv` |
| `artist_name` | string | Tên hiển thị nghệ sĩ trích từ `raw.meta.tsv` |
| `album_name` | string | Tên album trích từ `raw.meta.tsv` |
| `release_date` | string | Ngày phát hành từ `raw.meta.tsv` |
| `genre_tags` | string | Các nhãn thể loại phân tách bởi dấu `|` |
| `instrument_tags` | string | Các nhãn nhạc cụ phân tách bởi dấu `|` |
| `mood_theme_tags` | string | Các nhãn cảm xúc/chủ đề phân tách bởi dấu `|` |
| `n_genre_tags` | int | Số lượng nhãn thể loại |
| `n_instrument_tags` | int | Số lượng nhãn nhạc cụ |
| `n_mood_theme_tags` | int | Số lượng nhãn cảm xúc/chủ đề |
| `n_total_tags` | int | Tổng số nhãn ở cả 3 nhóm |
| `split` | string | Phân hoạch `split-0` chính thức (`train`, `validation`, `test` hoặc `unassigned`) |
| `license_category` | string | Nhóm giấy phép Creative Commons chuẩn hóa |
| `license_status` | string | Trạng thái thẩm định trong `audio_licenses.csv` |
| `eligibility_decision` | string | Quyết định hợp lệ (`ELIGIBLE` / `EXCLUDED` / `REQUIRES_REVIEW`) |
| `license_url` | string | Đường dẫn văn bản pháp lý Creative Commons |
| `is_pilot_candidate` | bool | Đánh dấu `True` cho `349` ứng viên Pilot ở bucket `10` |
| `audio_available_locally` | bool | Trạng thái tệp MP3 giải mã thật cục bộ (hiện `False` toàn bộ) |
| `data_origin` | string | Dấu vết nguồn gốc (`MTG_JAMENDO_OFFICIAL_METADATA`) |

---

## 2. Lược đồ 65 Đặc trưng Âm thanh Librosa (`librosa_v1_65f`)

- **Nhịp điệu (3):** `tempo_bpm` (nhịp/phút), `onset_strength_mean`, `onset_strength_std`
- **Miền thời gian (4):** `rms_mean`, `rms_std`, `zcr_mean`, `zcr_std`
- **Phổ tần (8):** `spectral_centroid_mean/std`, `spectral_bandwidth_mean/std`, `spectral_rolloff_mean/std`, `spectral_contrast_mean/std`
- **Cepstral (26):** `mfcc_01_mean..mfcc_13_mean`, `mfcc_01_std..mfcc_13_std`
- **Hòa âm (24):** `chroma_01_mean..chroma_12_mean`, `chroma_01_std..chroma_12_std`

---

## 3. Bộ Dữ liệu Tổng hợp Cô lập (`data/synthetic/synthetic_audio_features.parquet`)

Chứa `240` bản ghi giả lập tách biệt nghệ sĩ theo tập `train`/`validation`/`test`, gắn cờ `is_synthetic = True` và `data_origin = "SYNTHETIC DATA — FOR UI/TESTING ONLY"` phục vụ riêng cho kiểm thử tự động và xem trước giao diện. Tuyệt đối không trộn lẫn với dữ liệu nghiên cứu thật.
