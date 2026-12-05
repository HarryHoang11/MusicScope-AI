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

Mọi đặc trưng được trích xuất bằng `src/feature_extraction/extractor.py` trên tín hiệu đơn kênh (`sr = 22.050 Hz`, `n_fft = 2048`, `hop_length = 512`, cửa sổ tối đa `30,0 giây`), không sử dụng bất kỳ đặc trưng nào từ Spotify:

- **Nhịp điệu — Rhythm (3):**
  - `tempo_bpm` (`BPM`): Nhịp độ ước lượng qua `librosa.feature.tempo` dựa trên chu kỳ phách trội nhất.
  - `onset_strength_mean`, `onset_strength_std` (`relative`): Trung bình và độ lệch chuẩn cường độ khởi phát dòng phổ (*spectral flux onset strength*), đo mức độ biến đổi năng lượng đột ngột ở đầu nốt/nhịp trống.
- **Miền thời gian — Time-domain (4):**
  - `rms_mean`, `rms_std` (`amplitude`): Trung bình và độ lệch chuẩn năng lượng hiệu dụng `RMS` từng khung, phản ánh mức năng lượng tổng thể và độ tương phản động của bản nhạc.
  - `zcr_mean`, `zcr_std` (`ratio/frame`): Tỷ lệ tín hiệu đổi dấu qua trục 0 trên mỗi khung, thường tăng ở âm thanh giàu thành phần tần số cao hoặc âm gõ không tuần hoàn.
- **Phổ tần — Spectral (8):**
  - `spectral_centroid_mean`, `spectral_centroid_std` (`Hz`): Trọng tâm khối năng lượng phổ theo tần số, đại diện định lượng cho "độ sáng" âm sắc.
  - `spectral_bandwidth_mean`, `spectral_bandwidth_std` (`Hz`): Độ trải rộng của năng lượng phổ quanh trọng tâm phổ.
  - `spectral_rolloff_mean`, `spectral_rolloff_std` (`Hz`): Ngưỡng tần số tích lũy chứa `85%` tổng năng lượng phổ.
  - `spectral_contrast_mean`, `spectral_contrast_std` (`dB`): Độ chênh lệch đỉnh–đáy năng lượng qua các dải tần con, phản ánh độ sắc nét cấu trúc hài âm so với nền ồn.
- **Cepstral (26):** `mfcc_01_mean..mfcc_13_mean`, `mfcc_01_std..mfcc_13_std` (`log-energy`): 13 hệ số cepstral tần số Mel thu qua biến đổi DCT trên phổ log-Mel, mô tả đường bao phổ gắn với nhận dạng âm sắc.
- **Hòa âm — Harmonic (24):** `chroma_01_mean..chroma_12_mean`, `chroma_01_std..chroma_12_std` (`normalized energy`): Năng lượng chuẩn hóa phân bổ trên 12 bậc cao độ bán âm (C đến B), phản ánh cấu trúc hợp âm và điệu tính.

---

## 3. Bộ Dữ liệu Tổng hợp Cô lập (`data/synthetic/synthetic_audio_features.parquet`)

Chứa `240` bản ghi giả lập tách biệt nghệ sĩ theo tập `train`/`validation`/`test`, gắn cờ `is_synthetic = True` và `data_origin = "SYNTHETIC DATA — FOR UI/TESTING ONLY"` phục vụ riêng cho kiểm thử tự động và xem trước giao diện. Tuyệt đối không trộn lẫn với dữ liệu nghiên cứu thật.

---

## 4. Đối chiếu Bảng Giấy phép & Pilot Manifest (`data/manifests/`)

- **`audio_licenses.csv` (`55.701` dòng):** Phân tích từ `audio_licenses.txt`. Có `36.728` bản ghi đạt `eligibility_decision = ELIGIBLE` (`CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA`) và `18.973` bản ghi bị loại / cần rà soát (`CC BY-ND`, `CC BY-NC-ND`, `Other`).
- **Đối chiếu `36.728` vs `36.664`:** Khi giao `36.728` bản ghi hợp lệ với `55.609` bản nhạc trong `raw_30s_cleantags_50artists.tsv` (`metadata_catalog.parquet`), có `36.664` bản nhạc hợp lệ xuất hiện trong clean-tags và `64` bản ghi hợp lệ nằm trong nhóm `92` track IDs không thuộc danh mục clean-tags 50-artists. Đây là chênh lệch phạm vi lọc tự nhiên, không phải lỗi dữ liệu.
- **`pilot_candidates_proposed.csv` (`349` dòng):** Ứng viên Pilot ở bucket `10` (`211` train, `61` validation, `77` test), `0` giao thoa nghệ sĩ/SHA-256 xuyên split, và `audio_available_locally = False` toàn bộ.

---

## 5. Đặc tả Bổ sung Phase 7 (Độ tương đồng & Provenance Báo cáo)

- **Metadata Similarity Feature Pool (`METADATA_NUMERIC_SIMILARITY_FEATURES`):** Chỉ gồm 5 cột số thật từ `metadata_catalog.parquet` (`duration_seconds`, `n_genre_tags`, `n_instrument_tags`, `n_mood_theme_tags`, `n_total_tags`) và không suy diễn thành đặc trưng âm thanh thật.
- **Provenance Metadata Schema (`.json` xuất bởi `generate_research_report`):** Gồm `report_type`, `report_version`, `execution_timestamp_utc`, `data_source`, `dataset_version` (SHA commit MTG-Jamendo), `dataset_fingerprint_sha256`, `sample_size`, `data_status`, `analysis_method`, `analysis_configuration`, `random_seed`, `software_versions`, `limitations`, `spotify_data_used` (`False`), `pii_excluded` (`True`), `secrets_present` (`False`).
