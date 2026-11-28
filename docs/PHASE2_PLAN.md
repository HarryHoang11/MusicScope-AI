# MusicScope AI — Kế hoạch Triển khai Phase 2: Thu thập & Xác minh Dữ liệu

**Trạng thái:** `PROPOSED` (Lộ trình triển khai cho Phase 2 — chưa thực thi trong Phase 1)

## 1. Mục tiêu Phase 2

Chuẩn bị môi trường cô lập, tải metadata chính thức của MTG-Jamendo, kiểm toán giấy phép từng track, xác minh tính toàn vẹn artist-disjoint split, thu thập một tập Pilot **300–500 track** đạt chuẩn (từ tập dữ liệu nguồn hợp lệ), và kiểm chứng khả năng giải mã audio + trích xuất đặc trưng thực tế trên Windows trước khi mở rộng quy mô.

## 2. Các bước thực hiện theo thứ tự bắt buộc

### Bước 2.1 — Thiết lập môi trường làm việc cô lập
- Tạo virtual environment cục bộ `.venv` bằng Python đã kiểm chứng (`py -m venv .venv`, khuyến nghị đánh giá thêm Python 3.12 nếu gặp vấn đề tương thích thư viện, hoặc xác nhận chạy ổn định trên Python 3.14.8 hiện có).
- Khắc phục xung đột PATH trên Windows (luôn dùng `.\.venv\Scripts\python.exe` thay vì `python` trần trỏ nhầm vào Microsoft Store App Execution Alias).
- Cài đặt dependencies tối thiểu theo `pyproject.toml`, sau đó đóng băng phiên bản thực tế ra `requirements-lock.txt`.
- Kiểm tra dung lượng trống trên ổ `D:` (hiện có ~49.68 GiB `VERIFIED`) đủ cho metadata (~100 MB) và Pilot audio (~1–6 GB tùy bản `audio-low` hay `audio` 320 kbps).

### Bước 2.2 — Tải metadata chính thức và tệp kiểm tra
Tải về `data/raw/metadata/` từ nguồn chính thức `https://github.com/MTG/mtg-jamendo-dataset` (ghi nhận exact commit SHA):
- `data/raw_30s_cleantags_50artists.tsv` (tránh lỗi symlink 31-byte trên Windows khi đọc `autotagging.tsv`).
- `data/autotagging_genre.tsv`, `data/autotagging_instrument.tsv`, `data/autotagging_moodtheme.tsv`.
- `data/raw.meta.tsv`.
- Toàn bộ thư mục `data/splits/split-0/` (và `split-1..4` để đối chiếu).
- `audio_licenses.txt` (12.68 MB).
- `data/download/raw_30s_audio_sha256_tars.txt`, `raw_30s_audio_sha256_tracks.txt`, `raw_30s_audio-low_sha256_tars.txt`, `raw_30s_audio-low_sha256_tracks.txt`, `raw_30s_audio_gids.txt`.

### Bước 2.3 — Kiểm tra Schema & Tính nhất quán Metadata
- Viết parser kiểm tra cấu trúc TSV (lưu ý: `TAGS` là số lượng cột biến thiên từ cột thứ 6 trở đi ngăn cách bởi `\t`, KHÔNG phải một cột CSV chứa chuỗi).
- Kiểm tra tính duy nhất của `TRACK_ID`, kiểu dữ liệu `DURATION` (> 30.0s), tính hợp lệ của `ARTIST_ID`, `ALBUM_ID`, `PATH`.
- Khớp nối `raw_30s_cleantags_50artists.tsv` với `autotagging_genre.tsv`, `autotagging_instrument.tsv`, `autotagging_moodtheme.tsv` và `raw.meta.tsv` bằng `TRACK_ID`.

### Bước 2.4 — Thống kê phân phối nhãn (trên Metadata chính thức)
- Thống kê phân phối 87 genre tags, 40 instrument tags, 56 mood/theme tags trong `split-0` (`train`, `validation`, `test`).
- Tính số track đa nhãn (multi-label cardinality & density) trên tập `train` của `split-0`.
- Đề xuất sơ bộ danh sách 5–8 nhãn genre mục tiêu chỉ dựa trên tần suất track và số lượng `artist_id` trong `split-0/autotagging_genre-train.tsv`.

### Bước 2.5 — Kiểm toán Artist-Disjoint Split (Leakage Gate)
Kiểm tra bằng code trên `data/splits/split-0/`:
- `artists(train) ∩ artists(val) == ∅`
- `artists(train) ∩ artists(test) == ∅`
- `artists(val) ∩ artists(test) == ∅`
- `tracks(train) ∩ tracks(val) == ∅`, v.v.
- **Điều kiện DỪNG BẮT BUỘC:** Nếu phát hiện bất kỳ giao nhau nào ở `ARTIST_ID` hoặc `TRACK_ID`, DỪNG NGAY và báo cáo sự cố trước khi thiết kế bất kỳ split thay thế nào.

### Bước 2.6 — Xây dựng License Manifest từng Track
- Parse `audio_licenses.txt` (cấu trúc khối 4 dòng: `path`, `title by artist: jamendo_url`, `license_text: cc_url`, dòng trống) thành bảng `data/manifests/audio_licenses.csv`.
- Thống kê tỷ lệ các biến thể Creative Commons (`CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA`, `CC BY-NC-ND`, `CC BY-ND`, `CC0`, hoặc lỗi/thiếu).
- Xác định quy tắc lọc hợp lệ cho mục đích nghiên cứu học thuật phi thương mại (ví dụ: loại bỏ mọi track thiếu thông tin license hoặc có điều khoản không tương thích với trích xuất đặc trưng / thí nghiệm ML; ghi nhận rõ trạng thái `CC BY-NC-ND` nếu xuất hiện để chủ dự án phê duyệt phạm vi xử lý phái sinh).
- Xuất `data/manifests/exclusions.csv` ghi rõ mọi track bị loại.

### Bước 2.7 — Tuyển chọn & Tải Pilot Dataset (300–500 tracks)
- Giải quyết kênh tải hợp lệ: trong Phase 1 đã ghi nhận `cdn.freesound.org` và `zenodo.org` trả về HTTP `403` với `requests.get` thông thường (`VERIFIED`). Trong Phase 2 cần kiểm tra tải 1 archive nhỏ nhất khả dụng qua kênh chính thức (`raw_30s_audio_gids.txt` trên Google Drive bằng `gdown`, hoặc tải thủ công qua trình duyệt từ nguồn chính thức MTG-Jamendo / Zenodo DOI `10.5281/zenodo.3826813`, tuyệt đối không vượt rào bảo mật).
- Do mỗi archive (`00.tar`..`99.tar`) chứa khoảng 1% số track theo hậu tố `track_id % 100` (~550 tracks mỗi tar), chỉ cần giải nén **1 tar archive** (ví dụ `00.tar`, ~5.4 GB bản 320 kbps hoặc ~1.5 GB bản `audio-low` nếu kênh hỗ trợ) để lấy mẫu **300–500 tracks** đạt đủ:
  1. Đạt license gate;
  2. Khớp SHA-256 trong `sha256_tracks.txt`;
  3. Có mặt trong `split-0` (`train`/`val`/`test`) và bảo toàn nguyên vẹn phân hoạch `split-0` (không chia lại ngẫu nhiên theo track!);
  4. Có đủ đại diện nhãn mục tiêu ở cả 3 tập `train`, `validation`, `test`.
- Ghi nhận sự khác biệt tên file nếu dùng `audio-low` (`xx/<id>.low.mp3` so với `xx/<id>.mp3` trong TSV).

### Bước 2.8 — Kiểm tra Khả năng đọc Audio & Dung lượng Lưu trữ
- Dùng `soundfile` (`libsndfile 1.2.2`) và `librosa.load` đọc thử toàn bộ 300–500 file MP3 Pilot trên Windows (khi chưa có `ffmpeg`).
- Ghi nhận tỷ lệ decode thành công, số file hỏng/0 giây, thời gian đọc trung bình/track, kiểm tra SHA-256 trùng lặp xuyên split, và đo dung lượng đĩa thực tế trước/sau giải nén để quyết định khả năng mở rộng lên tập Development (1,500–3,000 tracks) ở Phase 3.

## 3. Điều kiện chuyển từ Phase 2 sang Phase 3

Phase 2 chỉ được nghiệm thu khi có đầy đủ:
1. `.venv` sạch và `requirements-lock.txt` chạy được `pytest`.
2. `manifests/audio_licenses.csv` bao phủ 100% tập Pilot (0 track thiếu/mơ hồ license).
3. Báo cáo `split_audit.json` xác nhận 0 trùng lặp `artist_id`, `track_id` và audio SHA-256 giữa `train`/`val`/`test`.
4. Pilot 300–500 tracks giải mã thành công, SHA-256 khớp 100% và đủ hỗ trợ tối thiểu cho tập nhãn đóng băng trên `train`.
5. Không có file audio thô nào nằm ngoài `.gitignore` hoặc bị đưa vào vùng chuẩn bị commit.
