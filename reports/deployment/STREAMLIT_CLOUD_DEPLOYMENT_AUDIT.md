# BÁO CÁO KIỂM TOÁN TRIỂN KHAI STREAMLIT COMMUNITY CLOUD — MUSICSCOPE AI
## Post-Hardening Cloud Readiness Audit (`phase-8-accuracy-reliability`)

- **Dự án:** MusicScope AI
- **Kho mã nguồn cục bộ:** `D:\CSA\MusicScope AI`
- **GitHub Repository:** `https://github.com/HarryHoang11/MusicScope-AI.git`
- **Nhánh làm việc:** `phase-8-accuracy-reliability`
- **Local `HEAD`:** `431b67963add25d0026d11a22feddbe39b4563a5` (sau Phase G2+H)
- **Remote `origin/phase-8-accuracy-reliability`:** `4e1c66786204f49f27eef896fbd51d893068af9c`
- **Trạng thái kiểm toán tổng thể:** **`READY_WITH_DOCUMENTED_LIMITATIONS`** (chờ chủ dự án duyệt & stage/commit có chọn lọc các thay đổi đã xác minh trước khi push).

---

## 1. Tóm tắt Chuyển đổi Trạng thái (Trước Hardening vs Sau Hardening)

| Hạng mục kiểm toán | Trước nhiệm vụ (Audit Đọc-chỉ) | Sau Hardening & Kiểm chứng Thực tế | Bằng chứng xác minh |
|---|---|---|---|
| **Rơi âm thầm về `LinearSVC_Calibrated`** | Page `08`/`09` âm thầm fallback sang `models/experiments/gtzan/` khi thiếu `gtzan_v2/` | **ĐÃ ĐÓNG:** `get_backup_benchmark_report("gtzan")` luôn khóa `gtzan_v2` và trả `None` nếu thiếu bundle hoặc lệch sklearn; UI báo rõ `HybridSoftVoting_257d` không khả dụng | `tests/unit/test_cloud_hardening_phase_b_e.py`, Case A & Case B `AppTest` |
| **Tương thích `scikit-learn` & Linux Python `3.12`** | Chưa kiểm thử Linux Py3.12; `requirements.txt` để `>=1.6.0,<2.0.0` | **ĐÃ PHÁT HIỆN & KHẮC PHỤC:** PyPI cài `scikit-learn==1.10.0` gây lỗi `TypeError: Tree.__cinit__() takes exactly 4 positional arguments (3 given)` khi unpickle bundle `1.9.1`. Đã siết `scikit-learn>=1.9.1,<1.10.0` + `streamlit>=1.67.0,<2.0.0` ở cả `requirements.txt` & `pyproject.toml`, kèm guard `try/except` trong `predict_gtzan_v2_poc_from_waveform()` | WSL Linux Python `3.12.16` (`uv pip check` sạch; real `joblib.load()` pass 0 warnings) |
| **Trạng thái Dataset trên Cloud thiếu `data/backup/`** | Trang `01` hiện `NOT_DOWNLOADED (0 bản nhạc)` gây hiểu lầm | **ĐÃ ĐÓNG:** `_augment_manifest_from_committed_metadata()` trong `backup_dataset_service.py` hợp nhất metadata xác minh (`METADATA_VERIFIED_AUDIO_MISSING`, `0` WAV) và xuất ma trận `capabilities` minh bạch | `Case A` & `Case B` probe + `test_dataset_status_bundle_augments_cloud_metadata_without_backup_dir` |
| **Ghi rác `outputs/exports/` khi render UI** | Trang `04–10` gọi `export_table_with_provenance()` lúc render làm bẩn working tree | **ĐÃ ĐÓNG:** Đổi toàn bộ render-time export sang `build_csv_export_bytes()` thuần bộ nhớ; mặc định `export_table_with_provenance()` ghi vào thư mục tạm OS trừ khi test override `EXPORTS_DIR` | Timestamp nanosecond của `15/15` tệp trong `outputs/exports/` giữ nguyên trước/sau full pytest & 15-route `AppTest` |
| **Test fail trên clean clone / Windows CRLF** | `7` lỗi khi thiếu `data/backup/`, `gtzan_v2`, `.gitattributes`, `libsndfile1`/`ffmpeg` | **ĐÃ ĐÓNG:** Thêm `.gitattributes` (`packages.txt text eol=lf`), thêm `libsndfile1 ffmpeg` vào `.github/workflows/accuracy-regression.yml`, đánh dấu `@pytest.mark.research_local` + `pytest.importorskip("nbformat")` mà **0 test nào bị skip trên môi trường đầy đủ cục bộ** | Windows Py3.14: `274 passed, 0 failed, 0 skipped`; Linux Py3.12 Case B: `259 passed, 15 skipped, 0 failed` |
| **Đường dẫn Windows & Secrets** | Còn chuỗi `D:\CSA\...` rò rỉ trong `corrupted_files` UI | **ĐÃ ĐÓNG:** `_sanitize_manifest_text()` loại bỏ prefix ổ đĩa; scan toàn bộ `app.py`, `src/`, `dashboard/`, `pages/` xác nhận **`0` đường dẫn Windows** và **`0` secrets** | Read-only static scan + `get_optional_secret_status()` |

---

## 2. Xác minh Tính Toàn vẹn Git & Tài sản Được Bảo vệ

- **Nhánh & Commit:** `phase-8-accuracy-reliability` ở `431b67963add25d0026d11a22feddbe39b4563a5`, đi trước `origin` (`4e1c66786204f49f27eef896fbd51d893068af9c`) **`3` commit**.
- **Sạch lịch sử GitHub:** `0` đường dẫn `data/backup/` trong `HEAD`, **`0` blob >= 25 MiB** (do đó `0` blob >= 50 MiB hoặc 100 MiB) trong toàn bộ các commit chưa push `origin..HEAD`.
- **Sao lưu & Tham chiếu khôi phục:** `refs/backup/pre-repair-9a4d015` và bundle `D:\CSA\backups\MusicScope-AI-pre-repair-20261213\musicscope-all-refs.bundle` (`16` refs) còn nguyên vẹn; snapshot trước hardening lưu tại `D:\CSA\backups\MusicScope-AI-pre-cloud-hardening-20261213\`.
- **SHA-256 của 6 tài sản bảo vệ (đối chiếu sau sửa đổi — KHÔNG ĐỔI 100%):**
  - `dist/MusicScope_AI_Complete.zip` (`1,500,082` B): `f8606672d77c2856338e165e218f015ee064f8f92560ab30cabb3b82f1f9b40d`
  - `dist/MusicScope_AI_SHA256.txt` (`94` B): `9cfbbff16f5effbaccac8d5dcd67a6d92862680f2061865f3bd1ffc04896d243`
  - `models/experiments/gtzan_v2/model_bundle.joblib` (`36,730,761` B): `061eaff44aa1b6918213971ee2ef630ecb0908d73606b287b00ba50679c41f67`
  - `data/backup/fma/metadata/fma_metadata/raw_tracks.csv` (`122,246,181` B): `b025dc407ed663c10a0e3fd03b7b98154674bab043dff3ed8883f255010f7147`
  - `data/backup/fma/metadata/fma_metadata/tracks.csv` (`260,414,445` B): `f73260fd112b8cd42bcd4f7c8918fc66b19d9d4c7b97f4faedce524b59e95d6b`
  - `data/backup/fma/metadata/fma_metadata/features.csv` (`951,117,185` B): `a035d04941e15fc3240aadd6880c519471d218329bbfe0e82c17553ba50e9e16`

---

## 3. Khoảng trống Chú ý & Giới hạn Tài liệu hóa Trước Push

1. **Chưa commit / chưa push (đúng theo rào cản an toàn):**
   - Toàn bộ thay đổi Phase 12/13 và hardening triển khai hiện đang ở trạng thái working-tree (`M` + `??`), chưa stage (`staged = 0`), chưa commit, chưa push lên GitHub.
   - `6` tệp `outputs/exports/*_provenance.json` (`M`) mang chênh lệch timestamp tồn dư từ trước khi sửa Phase E — **TUYỆT ĐỐI KHÔNG đưa 6 tệp này vào commit triển khai**.
2. **Quyết định chính sách đối với `gtzan_v2/` (`35.12 MiB`):**
   - Nhánh công khai trên Streamlit Community Cloud **giữ `models/experiments/gtzan_v2/` bị `.gitignore` chặn** theo phạm vi `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` / `INTERNAL_POC_ONLY`. Vì vậy trên bản Cloud công cộng, các trang `08`/`09`/`10` hiển thị minh bạch trạng thái chưa kích hoạt mô hình phân loại thật thay vì phát tán trọng số GTZAN hoặc giả lập kết quả.
3. **Phạm vi dữ liệu audio đa nguồn:**
   - Metadata `90,472` bản ghi đã di cư sạch sang Canonical Schema v2, nhưng **chỉ mới có GTZAN cục bộ có audio thật (`984` WAV sạch)**; `FMA Small` (`8,000`), `MagnaTagATune` (`25,863`), `MTG-Jamendo` (`55,609`) vẫn ở trạng thái chờ audio. Chưa tồn tại mô hình đa nguồn đã huấn luyện.
4. **Một phụ thuộc runtime nhẹ phát hiện khi tách Case A:**
   - Hàm `src/config.py::inspect_platform_status()` đọc trực tiếp `reports/archive_readiness_audit.json` để xác định `pilot_candidates_count == 349` khi vắng `data/manifests/*.csv`. Do đó tệp JSON này **phải nằm trong nhóm file giữ lại trên GitHub/Cloud** (đã ghi rõ trong `GITHUB_DEPLOYMENT_MANIFEST.md`).
