# MusicScope AI — Báo cáo Tổng kết Phase 2.2: Official Dataset Access Resolution

**Ngày báo cáo:** 2026-11-28  
**Quyết định cuối cùng (Section 11):** **`B. PARTIALLY_RESOLVED`** *(Đã xác minh đầy đủ thông tin nguồn chính thức, lịch sử kỹ thuật và liên hệ cấp phép, nhưng kênh tải archive audio vẫn đang bị chặn/chưa khả dụng và cần phản hồi từ nhóm duy trì MTG / Jamendo)*  
**Trạng thái Audio Pilot & Cổng chuyển Phase 3:** **`BLOCKED`** (`ACCESS_RESOLVED = False`, `AUDIO_PILOT_VERIFIED = False`, **KHÔNG được chuyển sang Phase 3**)

---

## 1. Các nguồn đã kiểm tra

1. **Hồ sơ nội bộ đã đối chiếu:** [PHASE2_FINAL_REPORT.md](file:///d:/CSA/MusicScope%20AI/reports/PHASE2_FINAL_REPORT.md), [PHASE2_1_FINAL_REPORT.md](file:///d:/CSA/MusicScope%20AI/reports/PHASE2_1_FINAL_REPORT.md), [audio_channel_probe.json](file:///d:/CSA/MusicScope%20AI/data/manifests/audio_channel_probe.json), [metadata_audit.md](file:///d:/CSA/MusicScope%20AI/reports/metadata_audit.md), [license_audit.md](file:///d:/CSA/MusicScope%20AI/reports/license_audit.md), [pilot_candidates_proposed.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/pilot_candidates_proposed.csv), [audio_licenses.csv](file:///d:/CSA/MusicScope%20AI/data/manifests/audio_licenses.csv), [DATASET_CARD.md](file:///d:/CSA/MusicScope%20AI/DATASET_CARD.md), [ML_DESIGN.md](file:///d:/CSA/MusicScope%20AI/ML_DESIGN.md). *(Lưu ý vị trí thực tế trên đĩa: `audio_channel_probe.json` nằm tại `data/manifests/`, còn `DATASET_CARD.md` và `ML_DESIGN.md` nằm tại thư mục gốc).*
2. **Trang chủ & Kho chính thức MTG-Jamendo:** `https://mtg.github.io/mtg-jamendo-dataset/`, `https://github.com/MTG/mtg-jamendo-dataset` (cùng lịch sử commit của `README.md` và `scripts/download/download.py`).
3. **Cổng UPF / Essentia / Freesound CDN:** `https://www.upf.edu/web/mtg`, `https://www.upf.edu/web/mtg/mtg-jamendo-dataset`, `https://www.upf.edu/web/mtg/datasets`, `https://essentia.upf.edu/documentation/datasets/mtg-jamendo/`, `https://cdn.freesound.org/mtg-jamendo/`.
4. **Google Drive IDs chính thức:** `data/download/raw_30s_audio_gids.txt` và `autotagging_moodtheme_audio_gids.txt`.
5. **Zenodo & Bài báo gốc:** `https://zenodo.org/api/records/3826813`, `https://zenodo.org/api/records/3250499` (kiểm tra chéo kết quả tìm kiếm), `https://repositori.upf.edu/handle/10230/42015`.
6. **Mirror cộng đồng bên thứ ba (chỉ kiểm tra metadata API, không tải):** `rkstgr/mtg-jamendo` trên Hugging Face.

---

## 2. Bằng chứng xác minh nguồn (`VERIFIED`)

- **GitHub & GitHub Pages chính thức (`HTTP 200`):** Xác nhận kho `MTG/mtg-jamendo-dataset` (commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`, ngày `2026-03-18T15:02:49Z`). Lưu ý: HTTP 200 của trang GitHub Pages/metadata **chỉ xác minh được metadata, không phải bằng chứng tải được audio archive**.
- **Lịch sử commit chính thức trên `MTG/mtg-jamendo-dataset`:**
  - Commit `5e80e0c000` (`2022-12-23T12:51:25Z`): *"Disable option to download from GDrive"* — xác nhận nhóm duy trì đã vô hiệu hóa tùy chọn `--from gdrive` trong `scripts/download/download.py`.
  - Commit `4f88388a8a` (`2025-07-02T09:04:19Z`): *"Add copyright/licensing notice that Jamendo requested"* — xác nhận bổ sung yêu cầu chỉ dùng cho nghiên cứu học thuật/phi thương mại và địa chỉ liên hệ cấp phép Jamendo (`hello@jamendo.com`).
- **Zenodo `3826813` (`HTTP 200`):** Chỉ chứa 1 tệp duy nhất `data.zip` (`34,922,051` bytes, `md5:039ce10f267f6e4e9f72837c76d72b2f` — metadata/splits) và danh sách tác giả UPF MTG (`Bogdanov, Dmitry`, `Minz, Won`, `Tovstogan, Philip`, `Porter, Alastair`). Không có audio archive.
- **Loại bỏ kết quả tìm kiếm nhiễu (`zenodo.org/record/3250499`):** Kiểm tra API trực tiếp xác nhận `3250499` là ảnh sinh học (*Hyphessobrycon*), **không liên quan tới MTG-Jamendo**.
- **Mirror bên thứ ba (`rkstgr/mtg-jamendo`):** Không thuộc nhóm MTG, gắn sai giấy phép tổng thể `apache-2.0` và chia lại thành `data/train/0.tar..`, không chứng minh được tính nguyên vẹn SHA-256/license gốc -> **loại bỏ**.

---

## 3. Trạng thái từng kênh truy cập (Phân loại chuẩn Task 1)

| Kênh / Tài nguyên | URL / Tham chiếu | Kết quả thực tế | Phân loại bắt buộc |
|---|---|---|---|
| GitHub Metadata & Splits (`MTG/mtg-jamendo-dataset`) | `https://github.com/MTG/mtg-jamendo-dataset`, `https://mtg.github.io/mtg-jamendo-dataset/` | `HTTP 200` (chỉ có TSV metadata, splits, scripts, `audio_licenses.txt`) | **`OFFICIAL_AND_ACCESSIBLE`** *(chỉ metadata, không có audio)* |
| Zenodo Metadata Archive (`3826813`) | `https://zenodo.org/api/records/3826813` | `HTTP 200` — chỉ có `data.zip` (34.9 MB metadata), không có `.tar` audio | **`OFFICIAL_AND_ACCESSIBLE`** *(metadata)* / **`OFFICIAL_BUT_UNAVAILABLE`** *(audio)* |
| MTG Fast CDN (`mtg-fast` full & low) | `https://cdn.freesound.org/mtg-jamendo/raw_30s/audio/raw_30s_audio-10.tar` & `audio-low-10.tar` | `HTTP 403` (`Content-Length: 0`, cả `requests` và `curl.exe`) | **`OFFICIAL_BUT_BLOCKED`** |
| MTG UPF Essentia Redirect (`mtg`) | `https://essentia.upf.edu/documentation/datasets/mtg-jamendo/` | Redirect sang `cdn.freesound.org` và trả `HTTP 403` | **`OFFICIAL_BUT_BLOCKED`** |
| Official Google Drive IDs (`_gids.txt`) | `https://drive.google.com/uc?export=download&id=1yph1S9X8KeX7ApMtB-cwxxC1EENcvx_X` (và `00.tar`) | `HTTP 404 (Not Found)` trên `drive.usercontent.google.com` | **`OFFICIAL_BUT_UNAVAILABLE`** |
| Trang chủ MTG trên UPF | `https://www.upf.edu/web/mtg` (`HTTP 403`), `/mtg-jamendo-dataset` (`HTTP 404`), `/datasets` (`HTTP 404`) | Không truy cập được trang chi tiết bằng HTTP tự động | **`UNVERIFIED`** |
| Liên hệ trực tiếp MTG Maintainers & Jamendo | `docs/MTG_DATASET_ACCESS_REQUEST.md` + `hello@jamendo.com` / MTG GitHub | Cần chủ dự án gửi thư xin hướng dẫn/cấp quyền tải chính thức | **`REQUIRES_OWNER_PERMISSION`** |

---

## 4. Quyền sử dụng và các điều kiện cần lưu ý

1. **Metadata (`CC BY-NC-SA 4.0`) & Mã nguồn MTG (`Apache-2.0`):** Chỉ phục vụ nghiên cứu học thuật và phi thương mại.
2. **Từng track audio (`audio_licenses.txt`):** Trong 55,701 bản ghi, chỉ `36,728` tracks (`CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA`) được duyệt cho ứng viên Pilot (`349` tracks trong bucket `10`). Toàn bộ `18,973` tracks mang điều khoản `CC BY-ND`, `CC BY-NC-ND` hoặc `License Art Libre` đang ở trạng thái `REQUIRES_REVIEW` / `EXCLUDED`.
3. **Cấm thương mại & phân phối lại:** Mọi mục đích thương mại cần văn bản chấp thuận trước từ Jamendo S.A. (`hello@jamendo.com`); tuyệt đối không đưa MP3 vào Git hay phát tán ra ngoài.
4. **Độc lập với Spotify:** Không sử dụng Spotify Content hay Spotify Audio Features trong bất kỳ bước nào.

---

## 5. Trạng thái email xin quyền truy cập

- Đã soạn thảo bản nháp tiếng Anh đầy đủ tại [docs/MTG_DATASET_ACCESS_REQUEST.md](file:///d:/CSA/MusicScope%20AI/docs/MTG_DATASET_ACCESS_REQUEST.md).
- **Trạng thái:** **`DRAFT_READY — NOT SENT`** (tuân thủ nghiêm quy tắc không tự gửi email; chờ chủ dự án điền thông tin cá nhân/tổ chức và gửi tới nhóm duy trì MTG / `hello@jamendo.com`).

---

## 6. Khả năng tiếp nhận Archive (`archive_readiness_audit.json`)

Kết quả kiểm tra thực tế lưu tại [archive_readiness_audit.json](file:///d:/CSA/MusicScope%20AI/reports/archive_readiness_audit.json):
- **Dung lượng ổ `D:` trống:** `52,328,267,776` bytes (`48.73 GiB`) — `disk_sufficient_for_pilot = true` (đủ cho archive 4.8 GB và giải nén tạm).
- **Thư mục `data/interim/`:** Đã tồn tại, hiện chỉ có `.gitkeep`; `data/interim/audio_pilot` chưa có file nào (`extract_dir_empty_or_absent = true`).
- **SHA-256 cấu hình mong đợi cho `raw_30s_audio-10.tar`:** `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a`.
- **Manifest ứng viên Pilot:** Sẵn sàng `349` tracks (`train=211`, `validation=61`, `test=77`), 100% có SHA-256 track hợp lệ dài 64 hex và đã loại trừ trùng xuyên split/ND.
- **Trạng thái archive hiện tại:** **`MISSING`** (`data/interim/raw_30s_audio-10.tar` chưa tồn tại).

---

## 7. Các thay đổi code (Task 5 — Automated Gate)

Đã cải tiến [src/ingestion/archive_pilot.py](file:///d:/CSA/MusicScope%20AI/src/ingestion/archive_pilot.py) và bổ sung test tại [test_archive_pilot.py](file:///d:/CSA/MusicScope%20AI/tests/unit/test_archive_pilot.py):
- Thêm hàm `inspect_archive_readiness(...)` phân loại rạch ròi 4 trạng thái chuẩn: **`MISSING`**, **`INVALID_CHECKSUM`**, **`INVALID_ARCHIVE`** (bắt lỗi tar hỏng `tarfile.TarError`/`EOFError`, path traversal, absolute path, symlink/hardlink, device file, vượt ngân sách/đĩa, xung đột ghi đè), và **`VALID_ARCHIVE`**.
- Củng cố `validate_pilot_extracted_audio(...)` để khi `validated_count == 0` luôn trả về `all_passed = False` và `validation_status = "BLOCKED_NO_AUDIO"` (không bao giờ coi thiếu audio là validation thành công).
- Thêm chuẩn hóa `logging` chi tiết, hàm `check_archive_staging_readiness(...)` và `export_readiness_report(...)` đảm bảo có thể chạy lại an toàn (idempotent, không ghi đè).

---

## 8. Unit Test Results `[VERIFIED]`

Chạy `.\.venv\Scripts\python.exe -m pytest -vv`: **21 passed, 0 failed, 0 skipped (5.62s)** (bao gồm 2 bài test mới kiểm tra đủ 4 trạng thái `MISSING`/`INVALID_CHECKSUM`/`INVALID_ARCHIVE`/`VALID_ARCHIVE`, `BLOCKED_NO_AUDIO` khi thiếu audio, logging, chạy lại an toàn và staging readiness trên workspace):

```text
============================= test session starts =============================
platform win32 -- Python 3.14.8, pytest-9.2.0, pluggy-1.7.0 -- D:\CSA\MusicScope AI\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\CSA\MusicScope AI
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 21 items

tests/leakage/test_split_leakage.py::test_split_audit_raises_on_artist_overlap PASSED [  4%]
tests/leakage/test_split_leakage.py::test_split_audit_raises_on_track_overlap PASSED [  9%]
tests/leakage/test_split_leakage.py::test_cross_split_checksum_detection PASSED [ 14%]
tests/leakage/test_split_leakage.py::test_real_split_audit_json_passes_id_checks PASSED [ 19%]
tests/unit/test_archive_pilot.py::test_archive_checksum_verification PASSED [ 23%]
tests/unit/test_archive_pilot.py::test_archive_path_validation_rejects_traversal_abs_and_symlink PASSED [ 28%]
tests/unit/test_archive_pilot.py::test_safe_extraction_budget_and_no_overwrite PASSED [ 33%]
tests/unit/test_archive_pilot.py::test_matching_missing_audio_integrity_and_cross_split_duplicate_detection PASSED [ 38%]
tests/unit/test_archive_pilot.py::test_inspect_archive_readiness_states_and_missing_audio_never_passes PASSED [ 42%]
tests/unit/test_archive_pilot.py::test_real_staging_readiness_on_workspace PASSED [ 47%]
tests/unit/test_audio_manifest.py::test_pilot_selector_enforces_license_checksum_and_audio_presence PASSED [ 52%]
tests/unit/test_audio_manifest.py::test_real_pilot_candidates_proposed_has_no_nd_and_all_splits PASSED [ 57%]
tests/unit/test_audio_validation.py::test_audio_validator_synthetic_valid_and_failure_modes PASSED [ 61%]
tests/unit/test_audio_validation.py::test_soundfile_declares_mp3_and_no_unverified_audio_exists PASSED [ 66%]
tests/unit/test_license_parser.py::test_parse_all_license_categories_and_nd_rules PASSED [ 71%]
tests/unit/test_license_parser.py::test_real_license_manifests_integrity PASSED [ 76%]
tests/unit/test_metadata_parser.py::test_parse_autotagging_tsv_variable_columns PASSED [ 80%]
tests/unit/test_metadata_parser.py::test_parse_autotagging_tsv_rejects_bad_header PASSED [ 85%]
tests/unit/test_metadata_parser.py::test_real_downloaded_split0_genre_train_schema PASSED [ 90%]
tests/unit/test_track_uniqueness.py::test_detects_duplicate_track_ids PASSED [ 95%]
tests/unit/test_track_uniqueness.py::test_real_base_metadata_track_id_uniqueness PASSED [100%]

============================= 21 passed in 5.62s ==============================
```

---

## 9. Remaining Blockers

1. **Chưa có kênh tải audio hoạt động trực tiếp (`OFFICIAL_BUT_BLOCKED` / `OFFICIAL_BUT_UNAVAILABLE`):** `cdn.freesound.org` & `essentia.upf.edu` trả `HTTP 403`; Google Drive IDs trả `HTTP 404`; Zenodo chỉ chứa metadata `data.zip`.
2. **Email xin quyền/hướng dẫn tải chưa được gửi (`REQUIRES_OWNER_PERMISSION`):** Chờ chủ dự án gửi [docs/MTG_DATASET_ACCESS_REQUEST.md](file:///d:/CSA/MusicScope%20AI/docs/MTG_DATASET_ACCESS_REQUEST.md) và nhận phản hồi/archive chính thức `raw_30s_audio-10.tar`.
3. **Chưa kiểm chứng giải mã MP3 MTG-Jamendo thực tế trên Windows (`NOT VERIFIED`):** Phụ thuộc việc nhận được file MP3 thật sau khi mở khóa tải audio.

---

## 10. Quyết định chuyển giai đoạn

- **Quyết định Phase 2.2 (Section 11):** **`B. PARTIALLY_RESOLVED`** — Đã hoàn tất xác minh toàn diện nguồn chính thức, lịch sử kỹ thuật, chuẩn bị thư xin truy cập và nâng cấp cổng tự động, nhưng vẫn còn vướng mắc về tính khả dụng/quyền tải archive audio.
- **Trạng thái Quality Gate (`Section 9`):**
  - `ACCESS_RESOLVED`: **KHÔNG ĐẠT (`False`)** — chưa có kênh truy cập audio hoạt động hoặc phản hồi cấp phép từ chủ sở hữu.
  - `AUDIO_PILOT_VERIFIED`: **KHÔNG ĐẠT (`BLOCKED`)** — chưa có archive thật, chưa giải nén, chưa giải mã audio thật.
- **Kết luận chuyển Phase:** **KHÔNG ĐƯỢC PHÉP CHUYỂN SANG PHASE 3.** Dự án chỉ tiếp tục sang mở khóa Pilot (Phase 2.1 -> Phase 3) sau khi chủ dự án cung cấp hợp lệ `data/interim/raw_30s_audio-10.tar` và `inspect_archive_readiness` đạt `VALID_ARCHIVE` kèm `evaluate_pilot_quality_gate` đạt `PASS`.
