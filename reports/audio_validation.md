# MusicScope AI — Báo cáo Kiểm định Audio (Audio Validation Report)

**Ngày cập nhật:** 2026-11-28  
**Trạng thái kiểm định trên MP3 MTG-Jamendo thực tế:** `BLOCKED` / `NOT VERIFIED`  
**Trạng thái bộ kiểm định (`src/audio/validator.py`) trên dữ liệu tổng hợp:** `VERIFIED`

---

## 1. Lý do chưa thể kiểm chứng audio MTG-Jamendo thực tế (`BLOCKED`)

Theo yêu cầu Task 5, mọi kênh phân phối audio chính thức của MTG-Jamendo đã được kiểm tra và đều không tải được archive trong môi trường hiện tại:
1. `https://cdn.freesound.org/mtg-jamendo/raw_30s/audio/raw_30s_audio-10.tar` (`mtg-fast`) -> **HTTP 403** (`Content-Length: 0`).
2. `https://cdn.freesound.org/mtg-jamendo/raw_30s/audio-low/raw_30s_audio-low-10.tar` (`mtg-fast-low`) -> **HTTP 403**.
3. `https://essentia.upf.edu/documentation/datasets/mtg-jamendo/...` (`mtg`) -> redirect sang `cdn.freesound.org` và trả **HTTP 403**.
4. Google Drive IDs trong `data/download/raw_30s_audio_gids.txt` & `autotagging_moodtheme_audio_gids.txt` -> **HTTP 404 (Not Found)**.
5. Zenodo DOI `10.5281/zenodo.3826813` -> **HTTP 200** nhưng chỉ chứa `data.zip` (34.9 MB metadata), **không có tệp audio**.

Do không vượt rào truy cập và không sử dụng mirror bên thứ ba chưa xác minh giấy phép, **0 tệp MP3 MTG-Jamendo** được tải về `data/raw/audio/`. Không giả lập số liệu kiểm định cho audio thực tế.

---

## 2. Kết quả kiểm tra năng lực giải mã trong `.venv`

| Thành phần | Kết quả kiểm tra | Trạng thái | Ghi chú |
|---|---|---|---|
| `soundfile 0.14.0` (`libsndfile 1.2.2`) | Khai báo `'MP3' in soundfile.available_formats() == True` | `VERIFIED` | Đọc được header & mẫu tổng hợp WAV |
| `librosa 1.0.1` | Giải mã & resampling `22050 Hz` mono ổn định trên WAV tổng hợp | `VERIFIED` | Chưa kiểm chứng trên file MP3 Jamendo thật (`NOT VERIFIED`) |
| `ffmpeg` trên hệ thống | Không tìm thấy trên PATH | `VERIFIED` | Chỉ đề xuất cài đặt nếu MP3 Jamendo thực tế lỗi hoặc cần định dạng `.m4a`/`.aac` |
| `src/audio/validator.py` | Kiểm tra tồn tại, kích thước > 0, SHA-256, `sf.info`, `librosa.load`, NaN/Inf, cắt ngắn/lỗi | `VERIFIED` | Đã kiểm chứng qua `tests/unit/test_audio_validation.py` |

---

## 3. Kế hoạch xử lý và khuyến nghị FFmpeg

- **Khi nhận được archive chính thức hợp lệ (`raw_30s_audio-10.tar` hoặc nguồn được chủ dự án cung cấp):** Chạy `src/audio/validator.py` trên toàn bộ 349 tracks ứng viên bucket `10` trong `data/manifests/pilot_candidates_proposed.csv`, đối chiếu khớp 100% SHA-256 với `raw_30s_audio_sha256_tracks.txt`.
- **Khuyến nghị FFmpeg:** **Chưa cần cài đặt hệ thống ngay** trong Phase 2 vì `libsndfile 1.2.2` đã hỗ trợ MP3 natively; chỉ đề xuất cài đặt FFmpeg sau khi chạy kiểm tra giải mã trên tập MP3 Jamendo thực tế nếu phát sinh lỗi decoder hoặc ở Phase 3–4 nếu hỗ trợ upload thêm định dạng `.m4a`/`.aac`/`.opus`.
