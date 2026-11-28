# MusicScope AI — Báo cáo Tổng kết Phase 2 (Data Acquisition, License Audit & Pilot Validation)

**Ngày báo cáo:** 2026-11-28  
**Trạng thái tổng thể Phase 2:** `PARTIALLY COMPLETED — AUDIO ACQUISITION BLOCKED (KHÔNG ĐỦ ĐIỀU KIỆN CHUYỂN PHASE 3)`

> **Tuyên bố trung thực:** Phase 2 đã hoàn tất toàn bộ phần cô lập môi trường, tải & kiểm định metadata chính thức, kiểm toán `artist-disjoint split` & SHA-256 xuyên split, kiểm toán giấy phép toàn bộ 55,701 track, lập phương án ứng viên Pilot và chạy 15/15 unit/leakage tests. Tuy nhiên, **khâu tải audio thực tế bị chặn (`BLOCKED`)** do các kênh phân phối chính thức của MTG-Jamendo đều trả HTTP 403 / 404 hoặc không chứa audio. Do đó **chưa có tệp MP3 nào được tải về**, chưa thể kiểm chứng giải mã trên MP3 Jamendo thực tế, và **chưa chuyển sang Phase 3**.

---

## 1. Môi trường Python `[VERIFIED]`

- **Python Launcher & Venv:** Đã tạo môi trường ảo cô lập bằng `py -m venv .venv` (không dùng Windows Store alias `python` và không sửa đổi global Python).
- **Trình thông dịch thực tế:** `D:\CSA\MusicScope AI\.venv\Scripts\python.exe` — **Python 3.14.8** (`tags/v3.14.8:8e6e75d`, 64-bit AMD64).
- **Dung lượng đĩa trống trên ổ `D:` tại thời điểm kiểm tra kênh tải:** `52,331,614,208` bytes (`48.74 GiB`).

## 2. Dependency Versions `[VERIFIED]`

Đã cài đặt các dependency tương thích với `pyproject.toml` trong `.venv`, kiểm tra import từng gói và khóa toàn bộ 64 gói vào [requirements-lock.txt](file:///d:/CSA/MusicScope%20AI/requirements-lock.txt):

| Thư viện | Phiên bản thực tế | Kiểm tra chức năng |
|---|---|---|
| `librosa` | `1.0.1` | Import OK; trích xuất tín hiệu WAV tổng hợp OK |
| `soundfile` | `0.14.0` (`libsndfile 1.2.2`) | Import OK; `'MP3' in available_formats() == True` |
| `scikit-learn` | `1.9.1` | Import OK |
| `pyarrow` | `26.0.1` | Import OK; kiểm tra tạo `pyarrow.table` thành công (`2` rows) |
| `numpy` / `pandas` / `scipy` | `2.5.5` / `3.1.1` / `1.18.1` | Import OK |
| `streamlit` / `plotly` / `matplotlib` | `1.67.0` / `7.2.0` / `3.11.2` | Import OK |
| `PyYAML` / `joblib` / `requests` / `pytest` | `6.0.4` / `1.6.0` / `2.34.2` / `9.2.0` | Import OK; chạy `pytest` thành công |

## 3. Metadata đã tải `[VERIFIED]`

- Đã tải **31 tệp metadata & checksum chính thức** vào `data/raw/metadata/`, ghi nhận đầy đủ URL nguồn, thời điểm tải UTC và mã SHA-256 từng tệp tại [download_manifest.json](file:///d:/CSA/MusicScope%20AI/data/raw/metadata/download_manifest.json) và [metadata_audit.md](file:///d:/CSA/MusicScope%20AI/reports/metadata_audit.md).
- Các tệp trọng yếu đã xác minh:
  - `data/raw_30s_cleantags_50artists.tsv` (7,807,534 bytes, không phụ thuộc symlink `autotagging.tsv`).
  - `data/autotagging_genre.tsv`, `autotagging_instrument.tsv`, `autotagging_moodtheme.tsv`, `autotagging_top50tags.tsv`, `raw.meta.tsv`, `tag_map.json`.
  - Toàn bộ 15 tệp `data/splits/split-0/*.tsv`.
  - `audio_licenses.txt` (12,686,550 bytes) và các tệp `data/download/*_sha256_*.txt`, `*_gids.txt`.

## 4. Git Commit SHA `[VERIFIED]`

- **Kho nguồn:** `https://github.com/MTG/mtg-jamendo-dataset`
- **Commit SHA đã ghim khi tải:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`
- **Commit Date:** `2026-03-18T15:02:49Z`
- **Thời điểm hoàn tất tải (UTC):** `2026-11-28T02:57:26.562380+00:00`

## 5. Metadata Schema `[VERIFIED]`

- **Encoding:** `utf-8` trên toàn bộ tệp TSV.
- **Header TSV phân loại:** `['TRACK_ID', 'ARTIST_ID', 'ALBUM_ID', 'PATH', 'DURATION', 'TAGS']`; cột tag biến thiên từ cột thứ 6 trở đi (`6..39` cột trên `raw_30s_cleantags_50artists.tsv`, `6..14` cột trên `autotagging_genre.tsv`).
- **Tính duy nhất & hợp lệ:**
  - `raw_30s_cleantags_50artists.tsv`: `55,609` tracks hợp lệ, `3,565` nghệ sĩ duy nhất, `0` `TRACK_ID` trùng, `0` dòng lỗi.
  - `autotagging_genre.tsv`: `55,215` tracks hợp lệ, `3,547` nghệ sĩ duy nhất, `0` trùng, `0` dòng lỗi.
  - `autotagging_instrument.tsv`: `25,135` tracks, `2,006` nghệ sĩ.
  - `autotagging_moodtheme.tsv`: `18,486` tracks, `1,533` nghệ sĩ.
  - `autotagging_top50tags.tsv`: `54,380` tracks, `3,517` nghệ sĩ.
  - `raw.meta.tsv`: header 8 cột (`TRACK_ID, ARTIST_ID, ALBUM_ID, TRACK_NAME, ARTIST_NAME, ALBUM_NAME, RELEASEDATE, URL`), thực tế có **`56,552` dòng dữ liệu duy nhất** (ghi nhận chênh lệch nhỏ so với con số `56,693` ghi trong README upstream).

## 6. Phân bố Labels `[VERIFIED]`

Trên `raw_30s_cleantags_50artists.tsv` (`55,609` tracks):
- **Tổng số tags duy nhất:** `195` (`95` genre + `41` instrument + `59` mood/theme).
- **Tính chất đa nhãn Genre:** `43,494` / `55,215` tracks (~78.77%) mang từ 2 genre tags trở lên; trung bình `2.4598` genre/track.
- **Top 5 Genre tags:** `electronic` (16,480), `soundtrack` (8,094), `pop` (7,805), `ambient` (7,570), `rock` (6,865).
- **Top 5 Instrument tags:** `piano` (7,750), `synthesizer` (7,496), `drums` (6,120), `bass` (5,726), `guitar` (4,804).
- **Top 5 Mood/Theme tags:** `happy` (1,657), `film` (1,502), `energetic` (1,357), `relaxing` (1,350), `emotional` (1,271).

## 7. Artist-Disjoint Audit `[VERIFIED]`

Kết quả kiểm toán lưu tại [split_audit.json](file:///d:/CSA/MusicScope%20AI/data/splits/split_audit.json):
- **`split-0/autotagging`** (`train`: 32,859 tracks / 2,139 artists; `validation`: 11,101 / 713; `test`: 11,565 / 713):
  - Giao `artist_id` (`train∩val`, `train∩test`, `val∩test`): **`0`, `0`, `0`** (`PASS`).
  - Giao `track_id` (`train∩val`, `train∩test`, `val∩test`): **`0`, `0`, `0`** (`PASS`).
- **`split-0/autotagging_genre`** (`train`: 32,572 tracks / 2,131 artists; `validation`: 11,043 / 705; `test`: 11,479 / 710):
  - Giao `artist_id`: **`0`, `0`, `0`** (`PASS`).
  - Giao `track_id`: **`0`, `0`, `0`** (`PASS`).
- **Phát hiện trùng lặp byte audio xuyên split (`WARNING_CROSS_SPLIT_DUPLICATES_FOUND`):** Đối chiếu với `raw_30s_audio_sha256_tracks.txt` (55,701 hashes) phát hiện **25 nhóm SHA-256 audio giống hệt nhau nằm ở nhiều split khác nhau** (ảnh hưởng `62` tracks trong `autotagging` và `60` tracks trong `autotagging_genre`, xác nhận vấn đề nêu tại MTG Issue #52). Các tracks này đã được gắn cờ loại trừ tự động khi chọn Pilot.

## 8. License Audit `[VERIFIED]`

Đã phân tích toàn bộ **55,701** khối track trong `audio_licenses.txt` (0 khối lỗi, 0 đường dẫn trùng lặp), xuất [audio_licenses.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/audio_licenses.csv), [exclusions.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/exclusions.csv) và [license_audit.md](file:///d:/CSA/MusicScope%20AI/reports/license_audit.md):

| Nhóm giấy phép | Số track | Tỷ lệ | Trạng thái | Quyết định |
|---|---:|---:|---|---|
| `CC BY-NC-SA` | 21,399 | 38.42% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| `CC BY-SA` | 9,933 | 17.83% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| `CC BY` | 3,122 | 5.60% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| `CC BY-NC` | 2,274 | 4.08% | `APPROVED_NONCOMMERCIAL_RESEARCH` | `ELIGIBLE` |
| `CC BY-NC-ND` | 15,584 | 27.98% | `REQUIRES_REVIEW` | `EXCLUDED` |
| `CC BY-ND` | 3,303 | 5.93% | `REQUIRES_REVIEW` | `EXCLUDED` |
| `Other` (`License Art Libre`) | 86 | 0.15% | `REQUIRES_REVIEW` | `EXCLUDED` |
| `Missing` | 0 | 0.00% | `MISSING_INVALID` | `EXCLUDED` |

- **Tổng hợp:** `ELIGIBLE = 36,728` (65.94%), `EXCLUDED / REQUIRES_REVIEW = 18,973` (34.06%).
- **Phủ trên `split-0/autotagging_genre` (55,094 tracks):** `train = 21,136/32,572`, `validation = 6,861/11,043`, `test = 8,277/11,479`.
- Theo hướng dẫn Creative Commons về AI training/TDM và quy định thận trọng Task 4, toàn bộ track **ND (`CC BY-ND`, `CC BY-NC-ND`)** bị đánh dấu `REQUIRES_REVIEW` và loại khỏi Pilot.

## 9. Kênh tải Audio `[BLOCKED]`

Kết quả kiểm tra lưu tại [audio_channel_probe.json](file:///d:/CSA/MusicScope%20AI/data/manifests/audio_channel_probe.json):

| Kênh kiểm tra | URL / Tài nguyên | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| MTG Fast (`mtg-fast` full) | `https://cdn.freesound.org/mtg-jamendo/raw_30s/audio/raw_30s_audio-10.tar` | `HTTP 403` (`Content-Length: 0`; cả `requests` và `curl.exe` đều `403`) | `BLOCKED` |
| MTG Fast (`mtg-fast` low) | `https://cdn.freesound.org/mtg-jamendo/raw_30s/audio-low/raw_30s_audio-low-10.tar` | `HTTP 403` | `BLOCKED` |
| MTG UPF (`mtg`) | `https://essentia.upf.edu/documentation/datasets/mtg-jamendo/raw_30s/audio/raw_30s_audio-10.tar` | Redirect về `cdn.freesound.org` -> `HTTP 403` | `BLOCKED` |
| Google Drive (`gids.txt`) | Kiểm tra các ID chính thức trong `raw_30s_audio_gids.txt` (`00`, `01`, `02`, `10`) và `autotagging_moodtheme_audio_gids.txt` | `HTTP 404 (Not Found)` trên `drive.usercontent.google.com` | `BLOCKED` |
| Zenodo (`10.5281/zenodo.3826813`) | `https://zenodo.org/api/records/3826813` | `HTTP 200`, nhưng chỉ chứa `data.zip` (34.9 MB metadata), không có archive audio | `NO AUDIO` |
| Hugging Face cộng đồng (`rkstgr/mtg-jamendo`) | API kiểm tra thông tin | Repo cá nhân bên thứ ba, ghi sai `cardData.license: apache-2.0`, không khớp cấu trúc tar chính thức | `NOT_AUTHORIZED` |

**Kết luận:** Tuân thủ nghiêm ngặt quy tắc không vượt rào truy cập và không tải từ nguồn chưa xác minh bản quyền, **tiến trình tải audio đã dừng hoàn toàn (`BLOCKED`)**.

## 10. Pilot Dataset thực tế `[BLOCKED / PROPOSED CANDIDATE PLAN]`

- **Pilot thực tế đã tải:** **`0` tracks** (`BLOCKED` do Task 5 không tải được archive audio).
- **Kế hoạch ứng viên đề xuất (`PROPOSED` — chưa có audio):** Đã xây dựng bảng [pilot_candidates_proposed.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/pilot_candidates_proposed.csv) cho đúng **1 archive** nhỏ nhất cân bằng cả 3 tập là `raw_30s_audio-10.tar` (4.8 GB công bố):
  - **Tổng ứng viên hợp lệ trong bucket `10`:** **`349` tracks** (nằm trong mục tiêu 300–500 tracks), giữ nguyên phân hoạch `split-0/autotagging_genre`: `train = 211`, `validation = 61`, `test = 77`.
  - Đã loại `154` tracks trong cùng bucket do `ND`/`REQUIRES_REVIEW`; `0` tracks trùng SHA-256 xuyên split. Toàn bộ cột `audio_available_locally` đang mang giá trị `False`.

## 11. Audio Validation `[BLOCKED trên dữ liệu thật / VERIFIED trên test tổng hợp]`

Chi tiết tại [audio_validation.md](file:///d:/CSA/MusicScope%20AI/reports/audio_validation.md):
- **Trên MP3 MTG-Jamendo thực tế:** `BLOCKED` / `NOT VERIFIED` (`data/raw/audio/` có `0` file `.mp3`).
- **Trên module `src/audio/validator.py`:** `VERIFIED` qua kiểm thử tổng hợp (WAV stereo `22050 Hz` -> `PASS`, sai SHA-256 -> `FAIL_CHECKSUM`, file cắt ngắn -> `FAIL_TRUNCATED`, file 0 byte -> `FAIL_EMPTY`, bytes rác -> `FAIL_SOUNDFILE_DECODE`, thiếu file -> `FAIL_MISSING`).
- **FFmpeg:** Không có trên PATH; chưa cần cài đặt ngay vì `libsndfile 1.2.2` khai báo hỗ trợ MP3, nhưng cần giữ trạng thái theo dõi khi giải mã MP3 Jamendo thực tế sau này.

## 12. Test Results `[VERIFIED]`

Đã chạy toàn bộ **15 test cases** bằng `.\.venv\Scripts\python.exe -m pytest -vv` (bao gồm kiểm thử dữ liệu metadata/license/split/pilot thật vừa tải và kiểm thử tổng hợp cho bộ giải mã/lỗi leakage): **15 passed, 0 failed, 0 skipped (10.03s)**.

```text
============================= test session starts =============================
platform win32 -- Python 3.14.8, pytest-9.2.0, pluggy-1.7.0 -- D:\CSA\MusicScope AI\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\CSA\MusicScope AI
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 15 items

tests/leakage/test_split_leakage.py::test_split_audit_raises_on_artist_overlap PASSED [  6%]
tests/leakage/test_split_leakage.py::test_split_audit_raises_on_track_overlap PASSED [ 13%]
tests/leakage/test_split_leakage.py::test_cross_split_checksum_detection PASSED [ 20%]
tests/leakage/test_split_leakage.py::test_real_split_audit_json_passes_id_checks PASSED [ 26%]
tests/unit/test_audio_manifest.py::test_pilot_selector_enforces_license_checksum_and_audio_presence PASSED [ 33%]
tests/unit/test_audio_manifest.py::test_real_pilot_candidates_proposed_has_no_nd_and_all_splits PASSED [ 40%]
tests/unit/test_audio_validation.py::test_audio_validator_synthetic_valid_and_failure_modes PASSED [ 46%]
tests/unit/test_audio_validation.py::test_soundfile_declares_mp3_and_no_unverified_audio_exists PASSED [ 53%]
tests/unit/test_license_parser.py::test_parse_all_license_categories_and_nd_rules PASSED [ 60%]
tests/unit/test_license_parser.py::test_real_license_manifests_integrity PASSED [ 66%]
tests/unit/test_metadata_parser.py::test_parse_autotagging_tsv_variable_columns PASSED [ 73%]
tests/unit/test_metadata_parser.py::test_parse_autotagging_tsv_rejects_bad_header PASSED [ 80%]
tests/unit/test_metadata_parser.py::test_real_downloaded_split0_genre_train_schema PASSED [ 86%]
tests/unit/test_track_uniqueness.py::test_detects_duplicate_track_ids PASSED [ 93%]
tests/unit/test_track_uniqueness.py::test_real_base_metadata_track_id_uniqueness PASSED [100%]

============================= 15 passed in 10.03s =============================
```

## 13. Các vấn đề chưa giải quyết

1. **Tắc nghẽn kênh tải audio chính thức (`BLOCKED`):** Cả `cdn.freesound.org` (`HTTP 403`), `essentia.upf.edu` (`HTTP 403`), `Google Drive` (`HTTP 404`) và `Zenodo` (chỉ có `data.zip`) đều không cho phép tải tệp `.tar` audio từ môi trường này.
2. **Chưa kiểm chứng giải mã MP3 MTG-Jamendo thật (`NOT VERIFIED`):** Chưa xác nhận `soundfile 0.14.0` + `librosa 1.0.1` (không có `ffmpeg`) giải mã 100% file MP3 thực tế của MTG-Jamendo mà không lỗi codec.
3. **25 nhóm SHA-256 audio trùng xuyên split (`VERIFIED` rủi ro):** Tuy `artist_id` tách biệt hoàn toàn, `split-0` tồn tại 25 audio hash giống nhau ở nhiều tập (do re-upload dưới `artist_id` khác). Phải giữ bộ lọc loại bỏ các track này khi mở rộng sang tập Development.
4. **18,973 tracks mang nhãn `ND` / `License Art Libre` (`REQUIRES_REVIEW`):** Cần quyết định phê duyệt pháp lý nếu muốn mở rộng ngoài 36,728 tracks đã được duyệt.
5. **Biến động giấy phép theo thời gian (MTG Issue #56):** Tác giả MTG lưu ý `audio_licenses.txt` phản ánh giấy phép tại thời điểm thu thập dataset; một số bài trên Jamendo có thể đã đổi giấy phép về sau.

## 14. Điều kiện để chuyển Phase 3 (`HIỆN CHƯA ĐẠT — BLOCKED`)

Theo Mục 5.2 của [ACCEPTANCE_CRITERIA.md](file:///d:/CSA/MusicScope%20AI/ACCEPTANCE_CRITERIA.md), **dự án CHƯA ĐƯỢC PHÉP chuyển sang Phase 3** cho tới khi hoàn tất các điều kiện còn thiếu sau:
1. **Có nguồn archive audio hợp lệ và đã xác minh:** Chủ dự án tải thủ công từ trình duyệt (nếu `cdn.freesound.org` cho phép phiên trình duyệt hợp lệ) hoặc liên hệ MTG/Jamendo (`hello@jamendo.com` / maintainers) để lấy đúng tệp **`raw_30s_audio-10.tar`** (4.8 GB) đặt vào `data/interim/` và xác minh khớp SHA-256 chính thức `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a` (trong `raw_30s_audio_sha256_tars.txt`).
2. **Giải nén & kiểm chứng 349 tracks Pilot:** Chạy `src/ingestion/pilot.py` với `audio_root=Path('data/raw/audio')` và `src/audio/validator.py` trên toàn bộ 349 file MP3 thực tế để tạo `data/manifests/selected_tracks.csv` và cập nhật `reports/audio_validation.md` đạt `PASS` (`0` lỗi giải mã, `100%` khớp `raw_30s_audio_sha256_tracks.txt`).
3. **Xác nhận cần `ffmpeg` hay không:** Nếu kiểm định thực tế trên 349 file MP3 thành công 100% với `libsndfile 1.2.2`, không cần cài `ffmpeg`; nếu có lỗi codec MP3, mới đề xuất cài đặt `ffmpeg`.
