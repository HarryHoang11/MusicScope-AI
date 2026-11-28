# MusicScope AI — Báo cáo Tổng kết Phase 2.1 (Audio Pilot Unlock & Integrity Verification)

**Ngày báo cáo:** 2026-11-28  
**Final Gate:** **`BLOCKED`** (Chưa có archive `data/interim/raw_30s_audio-10.tar` để giải nén và kiểm chứng Pilot 349 tracks)

---

## 1. Tóm tắt các chỉ số bắt buộc

| Hạng mục | Kết quả thực tế | Trạng thái | Ghi chú / Bằng chứng |
|---|---|---|---|
| **Archive checksum** | Chưa tính được vì file chưa tồn tại (mong đợi: `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a`) | `BLOCKED` (`MISSING`) | Kiểm tra tại `data/interim/raw_30s_audio-10.tar` |
| **Archive file count** | `0` (không có archive để liệt kê) | `NOT VERIFIED` | Đã sẵn sàng logic kiểm toán path traversal/symlink trong `src/ingestion/archive_pilot.py` |
| **Extracted file count** | `0` | `BLOCKED` | Không giải nén khi archive thiếu hoặc sai checksum |
| **Matched track count** | `0` | `BLOCKED` | [pilot_actual.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/pilot_actual.csv) (0 dòng dữ liệu) |
| **Missing track count** | `349` (chưa tải/chưa có trong archive) | `VERIFIED` | [pilot_missing.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/pilot_missing.csv) (`ARCHIVE_NOT_EXTRACTED`) |
| **License-approved track count** | `349` trên manifest ứng viên (`0` xác nhận trên file đĩa) | `VERIFIED` (manifest) / `BLOCKED` (đĩa) | Đối chiếu từ [audio_licenses.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/audio_licenses.csv) |
| **Train/Validation/Test distribution** | Thực tế trên đĩa: `0 / 0 / 0` (Ứng viên: `211 / 61 / 77`) | `BLOCKED` | Bảo toàn phân hoạch `split-0/autotagging_genre` |
| **Audio decoding success/failure** | `0` thành công / `0` thất bại (MP3 MTG-Jamendo thật) | `BLOCKED` / `NOT VERIFIED` | [audio_validation.md](file:///d:/CSA/MusicScope%20AI/reports/audio_validation.md) giữ nguyên trạng thái `BLOCKED` |
| **Duplicate SHA-256 count** | `0` trên đĩa (`NOT VERIFIED`); `0` trên 349 ứng viên bucket `10` | `VERIFIED` (metadata) / `NOT VERIFIED` (đĩa) | Đã loại trước 25 nhóm (60 tracks) trùng xuyên split tại [split_audit.json](file:///d:/CSA/MusicScope%20AI/data/splits/split_audit.json) |
| **Pytest results** | **19 passed, 0 failed, 0 skipped (2.72s)** | `VERIFIED` | Xem log nguyên văn ở Mục 4 |
| **Final Gate** | **`BLOCKED`** | `BLOCKED` | Chưa đủ điều kiện mở khóa Pilot cho Phase 3 |

---

## 2. Chi tiết kiểm tra từng Task

### Task 1 & Task 2 — Archive Acquisition & Content Audit
- Kiểm tra đường dẫn `D:\CSA\MusicScope AI\data\interim\raw_30s_audio-10.tar`: **không tồn tại (`exists=False`)**.
- Dung lượng trống ổ `D:` tại thời điểm kiểm tra: `52,328,865,792` bytes (`~48.74 GiB`) — đủ chỗ cho 1 tệp 4.8 GB và phần giải nén tạm.
- Không tải từ mirror bên thứ ba không xác minh bản quyền và không thực hiện kỹ thuật vượt HTTP 403/404.
- Đã hoàn thiện bộ kiểm toán an toàn tại [src/ingestion/archive_pilot.py](file:///d:/CSA/MusicScope%20AI/src/ingestion/archive_pilot.py) để tự động chặn: sai SHA-256, path traversal (`..`), absolute path, symlink/hardlink, device file, vượt ngân sách dung lượng và ghi đè file hiện có.

### Task 3 & Task 4 — Pilot Track Matching & Audio Validation
- Đã đối chiếu [pilot_candidates_proposed.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/pilot_candidates_proposed.csv) (`349` tracks) khi không có archive trên đĩa:
  - Xuất [pilot_actual.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/pilot_actual.csv): `0` tracks khớp.
  - Xuất [pilot_missing.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/pilot_missing.csv): `349` tracks ghi rõ `missing_reason=ARCHIVE_NOT_EXTRACTED`, `audio_available_locally=False`.
  - Xuất [pilot_integrity_audit.md](file:///d:/CSA/MusicScope%20AI/reports/pilot_integrity_audit.md).
- Giữ nguyên [audio_validation.md](file:///d:/CSA/MusicScope%20AI/reports/audio_validation.md) (không ghi đè) vì chưa có tệp MP3 Jamendo nào trên đĩa (`0` file).

### Task 5 — Pilot Quality Gate (`BLOCKED`)
Đánh giá đủ 9 điều kiện bắt buộc:
- `[FAIL]` 1. Archive SHA-256 khớp (`MISSING`)
- `[FAIL]` 2. Không có path traversal (chưa có archive để kiểm tra)
- `[FAIL]` 3. Track matching chính xác (`0/349` khớp trên đĩa)
- `[FAIL]` 4. License status được duyệt cho các file đã giải nén (`0` file trên đĩa)
- `[PASS]` 5. Không có artist leakage (`0` giao nhau trong `split-0`)
- `[PASS]` 6. Không có track leakage (`0` giao nhau trong `split-0`)
- `[PASS]` 7. Không có audio SHA-256 duplicate xuyên split (trên ứng viên bucket `10`; cần xác nhận lại trên file đĩa sau giải nén)
- `[FAIL]` 8. Audio decoding thành công (`0` file giải mã trên đĩa)
- `[FAIL]` 9. Có track hợp lệ ở train, validation và test (`0/0/0` trên đĩa)

---

## 3. Hướng dẫn cho chủ dự án tự cung cấp Archive hợp lệ

Để mở khóa Pilot Audio (349 tracks) mà không vi phạm bản quyền hoặc vượt rào truy cập:
1. Tải đúng tệp chính thức **`raw_30s_audio-10.tar`** (~4.8 GB) từ phiên trình duyệt hợp lệ hoặc kênh phân phối được MTG/Jamendo cấp quyền (`https://mtg.github.io/mtg-jamendo-dataset/`, liên hệ `hello@jamendo.com` hoặc nhóm duy trì MTG nếu cần quyền truy cập).
2. Đặt tệp vào đúng đường dẫn:
   `D:\CSA\MusicScope AI\data\interim\raw_30s_audio-10.tar`
3. Kiểm tra khớp đúng mã SHA-256 chính thức trước khi chạy tiếp Phase 2.1:
   `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a`

---

## 4. Kết quả kiểm thử Pytest `[VERIFIED]`

Lệnh chạy: `.\.venv\Scripts\python.exe -m pytest -vv` (19/19 tests PASS; trong đó 4 tests mới tại [test_archive_pilot.py](file:///d:/CSA/MusicScope%20AI/tests/unit/test_archive_pilot.py) kiểm thử toàn bộ quy trình checksum, path traversal/abs/symlink, no-overwrite/budget, matching, missing tracks, audio integrity và cross-split duplicate detection trên dữ liệu tar/WAV tổng hợp):

```text
============================= test session starts =============================
platform win32 -- Python 3.14.8, pytest-9.2.0, pluggy-1.7.0 -- D:\CSA\MusicScope AI\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\CSA\MusicScope AI
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 19 items

tests/leakage/test_split_leakage.py::test_split_audit_raises_on_artist_overlap PASSED [  5%]
tests/leakage/test_split_leakage.py::test_split_audit_raises_on_track_overlap PASSED [ 10%]
tests/leakage/test_split_leakage.py::test_cross_split_checksum_detection PASSED [ 15%]
tests/leakage/test_split_leakage.py::test_real_split_audit_json_passes_id_checks PASSED [ 21%]
tests/unit/test_archive_pilot.py::test_archive_checksum_verification PASSED [ 26%]
tests/unit/test_archive_pilot.py::test_archive_path_validation_rejects_traversal_abs_and_symlink PASSED [ 31%]
tests/unit/test_archive_pilot.py::test_safe_extraction_budget_and_no_overwrite PASSED [ 36%]
tests/unit/test_archive_pilot.py::test_matching_missing_audio_integrity_and_cross_split_duplicate_detection PASSED [ 42%]
tests/unit/test_audio_manifest.py::test_pilot_selector_enforces_license_checksum_and_audio_presence PASSED [ 47%]
tests/unit/test_audio_manifest.py::test_real_pilot_candidates_proposed_has_no_nd_and_all_splits PASSED [ 52%]
tests/unit/test_audio_validation.py::test_audio_validator_synthetic_valid_and_failure_modes PASSED [ 57%]
tests/unit/test_audio_validation.py::test_soundfile_declares_mp3_and_no_unverified_audio_exists PASSED [ 63%]
tests/unit/test_license_parser.py::test_parse_all_license_categories_and_nd_rules PASSED [ 68%]
tests/unit/test_license_parser.py::test_real_license_manifests_integrity PASSED [ 73%]
tests/unit/test_metadata_parser.py::test_parse_autotagging_tsv_variable_columns PASSED [ 78%]
tests/unit/test_metadata_parser.py::test_parse_autotagging_tsv_rejects_bad_header PASSED [ 84%]
tests/unit/test_metadata_parser.py::test_real_downloaded_split0_genre_train_schema PASSED [ 89%]
tests/unit/test_track_uniqueness.py::test_detects_duplicate_track_ids PASSED [ 94%]
tests/unit/test_track_uniqueness.py::test_real_base_metadata_track_id_uniqueness PASSED [100%]

============================= 19 passed in 2.72s ==============================
```
