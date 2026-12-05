# MusicScope AI — Hồ sơ Dữ liệu & Kiểm toán Giấy phép (Dataset Card)

**Mã tài liệu:** MSAI-DC-001  
**Phiên bản:** 2.0 (Phase 1 Audit — Tiếng Việt)  
**Ngày cập nhật:** 2026-11-28  
**Trạng thái thu thập cục bộ:** `Chưa tải dữ liệu về máy` `[VERIFIED]`

---

## 1. Thông tin định danh nguồn dữ liệu `[VERIFIED]`

- **Tên dataset:** MTG-Jamendo Dataset
- **Đơn vị phát triển:** Music Technology Group (MTG), Universitat Pompeu Fabra (Barcelona)
- **Trang chủ chính thức:** `https://mtg.github.io/mtg-jamendo-dataset/`
- **Kho mã nguồn & metadata chính thức:** `https://github.com/MTG/mtg-jamendo-dataset`
- **DOI lưu trữ (Zenodo):** `10.5281/zenodo.3826813`
- **Công bố khoa học:** Bogdanov, D., Won, M., Tovstogan, P., Porter, A., & Serra, X. (2019). *The MTG-Jamendo Dataset for Automatic Music Tagging*. ICML 2019 Machine Learning for Music Discovery Workshop.

---

## 2. Kết quả kiểm tra trực tiếp nguồn chính thức (Task 2)

### 2.1 Cấu trúc kho lưu trữ và Metadata đã xác minh `[VERIFIED]`
Kiểm tra trực tiếp qua GitHub REST API và tệp raw trên nhánh `master` của `MTG/mtg-jamendo-dataset`:

1. **Các tệp gốc:**
   - `README.md`, `LICENSE` (Apache-2.0), `CITATION.bib`, `audio_licenses.txt` (12,686,550 bytes), `_config.yml`.
   - Thư mục: `data/`, `scripts/`, `stats/`, `derived/`, `results/`, `split/`.
2. **Các tệp metadata chính trong `data/`:**
   - `raw.tsv` (56,639 tracks — tài liệu chính thức).
   - `raw_30s.tsv` (55,701 tracks có thời lượng > 30 giây).
   - `raw_30s_cleantags.tsv` (55,701 tracks sau khi gộp nhãn đồng nghĩa theo `data/tag_map.json`).
   - `raw_30s_cleantags_50artists.tsv` (55,609 tracks — chỉ giữ các tag có ít nhất 50 nghệ sĩ duy nhất).
   - `autotagging.tsv` (31 bytes — **symbolic link** trỏ tới `raw_30s_cleantags_50artists.tsv`, chứa 195 tags). **Lưu ý Windows (`VERIFIED`):** Khi clone trên Windows không bật symlink, tệp này chỉ là văn bản 31 bytes nên code phải đọc trực tiếp `raw_30s_cleantags_50artists.tsv` hoặc tự resolve symlink.
   - `raw.meta.tsv` (56,693 bản ghi metadata Jamendo bổ sung: `TRACK_ID`, `ARTIST_ID`, `ALBUM_ID`, `TRACK_NAME`, `ARTIST_NAME`, `ALBUM_NAME`, `RELEASEDATE`, `URL`).
3. **Các tập con theo nhóm nhãn (Subsets):**
   - `autotagging_genre.tsv`: **55,215 tracks**, **95 genre tags**.
   - `autotagging_instrument.tsv`: **25,135 tracks**, **41 instrument tags**.
   - `autotagging_moodtheme.tsv`: **18,486 tracks**, **59 mood/theme tags**.
   - `autotagging_top50tags.tsv`: **54,380 tracks**, **50 tags** phổ biến nhất.
   - Tổng hợp trong `stats/raw_30s_cleantags_50artists/{genre,instrument,mood_theme}.tsv`: xác nhận chính xác **95 + 41 + 59 = 195 tags** (từ `electronic` 16,480 tracks / 1,546 artists đến `african` 121 tracks / 50 artists ở nhóm genre; `piano` đến `oboe` ở nhóm instrument; `love` đến `holiday` ở nhóm mood/theme).

### 2.2 Cấu trúc Schema tệp TSV & `audio_licenses.txt` `[VERIFIED]`
- **Cấu trúc TSV chuẩn (kiểm chứng từ `scripts/commons.py` và dòng đầu các tệp `.tsv`):**
  Header gồm 6 trường: `TRACK_ID`, `ARTIST_ID`, `ALBUM_ID`, `PATH`, `DURATION`, `TAGS`.
  Từ cột chỉ số `5` trở đi là danh sách các tag ngăn cách bằng ký tự tab (`\t`) có định dạng `<category>---<tag>` (ví dụ `genre---pop\tgenre---rock\tinstrument---voice`). Mỗi tệp không có số cột cố định ở phần `TAGS` nên parser phải tách bằng `csv.reader(..., delimiter='\t')` thay vì `pandas.read_csv` mặc định.
- **Cấu trúc `audio_licenses.txt` (kiểm chứng 20 dòng đầu):**
  Mỗi track là một khối 4 dòng:
  1. Đường dẫn tương đối (`14/214.mp3`).
  2. Tên bài hát + nghệ sĩ + URL Jamendo (`Intro chiante by David TMX from Jamendo: http://www.jamendo.com/track/214`).
  3. Mô tả giấy phép Creative Commons và URL cụ thể (`Available under a Creative Commons Attribution-Non-Commercial-Share-Alike license: http://creativecommons.org/licenses/by-nc-sa/2.0/`).
  4. Dòng trống phân tách.

### 2.3 Cấu trúc Official Splits & Cơ chế phân chia `[VERIFIED]`
- Thư mục `data/splits/` gồm 5 phân hoạch chính thức: `split-0`, `split-1`, `split-2`, `split-3`, `split-4`.
- Mỗi split chứa đầy đủ 15 tệp (`train`, `validation`, `test` cho `autotagging`, `autotagging_genre`, `autotagging_instrument`, `autotagging_moodtheme`, `autotagging_top50tags`).
- Tài liệu chính thức ghi nhận sau lọc split còn **55,525 tracks** với **87 genre**, **40 instrument** và **56 mood/theme tags** đảm bảo mọi tag đều xuất hiện ở cả 3 tập.
- Kiểm tra mã nguồn `scripts/data_split.py` (`VERIFIED`): script gộp toàn bộ track theo `ARTIST_ID`, xáo trộn danh sách nghệ sĩ và chia tỷ lệ mặc định `60% train / 20% test / 20% validation`, đồng thời lọc tag theo ngưỡng tối thiểu `10-5-5` nghệ sĩ và `40-20-20` track trên `train-test-validation`. Do chia ở cấp `artist_id`, thuật toán thiết kế theo nguyên tắc **artist-disjoint**.

### 2.4 Đóng gói tệp Audio và dung lượng lưu trữ `[VERIFIED]`
- Thư mục `data/download/` chứa danh sách 100 tệp `.tar` đánh số `00` đến `99` (chia bucket theo 2 chữ số cuối của `track_id`, ví dụ `14/214.mp3` nằm ở archive `14`):
  - `raw_30s/audio` (320 kbps MP3): **508 GB** (100 tar, ~4.8–5.6 GB/tar, có `raw_30s_audio_gids.txt` trên Google Drive và file SHA-256).
  - `raw_30s/audio-low` (mono LAME VBR 2): **156 GB** (100 tar, ~1.56 GB trung bình/tar; **lưu ý kỹ thuật:** tên file bên trong là `xx/<id>.low.mp3`, khác đuôi `.mp3` trong TSV, và không có tệp `_gids.txt` Google Drive đi kèm).
  - Ngoài ra có `raw_30s/melspecs` (229 GB) và `autotagging-moodtheme` (152 GB full / 46 GB low).

---

## 3. Quy định Giấy phép & Ràng buộc Pháp lý

### 3.1 Giấy phép các thành phần MTG-Jamendo `[VERIFIED]`
| Thành phần | Giấy phép chính thức | Ràng buộc bắt buộc |
|---|---|---|
| Mã nguồn & script trong repo MTG | **Apache License 2.0** | Giữ nguyên thông báo bản quyền khi tham khảo |
| Metadata (`.tsv`, tags, splits) | **CC BY-NC-SA 4.0** | Ghi công nguồn (Attribution), **phi thương mại (NonCommercial)**, chia sẻ tương tự (ShareAlike) |
| Từng file audio MP3 | **Creative Commons riêng từng bài** (trong `audio_licenses.txt`) | Bắt buộc kiểm toán và lưu manifest giấy phép cho từng `track_id` trước khi tải/xử lý/hiển thị |
| Điều khoản tổng thể của dataset | **Chỉ dùng cho nghiên cứu học thuật & phi thương mại** | Mọi ứng dụng thương mại (kể cả quảng cáo, affiliate, tích hợp sản phẩm) phải có văn bản cho phép trước từ Jamendo S.A. (`hello@jamendo.com`) |

### 3.2 Quy tắc lọc giấy phép từng track `[PROPOSED]`
1. Trước khi tải hoặc trích xuất đặc trưng cho bất kỳ track nào, bắt buộc đối chiếu `track_id`/`PATH` với `audio_licenses.txt`.
2. Track nào thiếu thông tin license, URL hỏng hoặc mang điều khoản xung đột với mục đích nghiên cứu/trích xuất đặc trưng sẽ bị đánh dấu `license_permitted = False` và đưa vào `exclusions.csv`.
3. **Cảnh báo `ND` (NoDerivatives):** Nếu trong `audio_licenses.txt` (khi kiểm toán đầy đủ ở Phase 2) xuất hiện các bài hát mang giấy phép `CC BY-NC-ND` hoặc `CC BY-ND`, cần tách nhóm riêng và kiểm tra xem việc trích xuất vector đặc trưng/lưu mô hình công khai có được phép hay không trước khi đưa vào tập phát hành công khai.
4. Tuyệt đối **không** đưa file audio MP3 vào Git, bộ cài ứng dụng hoặc trang web công khai.

### 3.3 Chính sách tách biệt tuyệt đối với Spotify `[VERIFIED]`
- Kiểm tra chính sách nhà phát triển Spotify (`developer.spotify.com/policy`): Spotify nghiêm cấm sử dụng Spotify Platform hoặc Spotify Content (bao gồm metadata và audio features) để huấn luyện hoặc đưa vào mô hình AI/ML.
- Quy định dự án MusicScope AI: **tuyệt đối không** dùng Spotify Content hoặc Spotify Audio Features làm dữ liệu đầu vào, nhãn, dữ liệu train/test hay dữ liệu đối chiếu thực nghiệm; không gọi đặc trưng `Librosa` là Spotify Audio Features.

---

## 4. Thiết kế Hai Nhánh Dữ liệu `[PROPOSED]`

### Nhánh A — Audio Feature Dataset (`data/processed/music_features.parquet`)
Lưu bảng đặc trưng số trích xuất độc lập từ tín hiệu audio bằng `Librosa` (`config_id: librosa_v1_61f`):
- **Cột định danh & provenance (bắt buộc loại bỏ khỏi `X_features`):** `track_id`, `artist_id`, `source_dataset`, `source_metadata_file`, `audio_license_id`, `audio_checksum_sha256`, `extractor_name`, `extractor_version`, `feature_config_id`, `extraction_status`, `duration_seconds`, `sample_rate_hz`.
- **61 đặc trưng số đầu vào (`X_features`):**
  - Nhịp điệu (1): `tempo_bpm`
  - Năng lượng & miền thời gian (4): `rms_mean`, `rms_std`, `zcr_mean`, `zcr_std`
  - Đặc trưng phổ (6): `spectral_centroid_mean`, `spectral_centroid_std`, `spectral_bandwidth_mean`, `spectral_bandwidth_std`, `spectral_rolloff_mean`, `spectral_rolloff_std`
  - Cepstral (26): `mfcc_01_mean`..`mfcc_13_mean`, `mfcc_01_std`..`mfcc_13_std`
  - Hòa âm (24): `chroma_01_mean`..`chroma_12_mean`, `chroma_01_std`..`chroma_12_std`

### Nhánh B — Audio + Metadata + Labels (`data/processed/audio_label_manifest.parquet`)
Lưu đầy đủ 8 nhóm thông tin bắt buộc theo quy định dự án:
1. `track_id` (khóa chính, liên kết 1-1 với Nhánh A)
2. `artist_id` (khóa kiểm toán artist-disjoint, **không** dùng làm đặc trưng mô hình)
3. `genre_tags` (danh sách nhãn thể loại)
4. `instrument_tags` (danh sách nhãn nhạc cụ)
5. `mood_theme_tags` (danh sách nhãn tâm trạng/chủ đề)
6. `official_split_id` & `split_name` (`train` / `validation` / `test`)
7. `audio_relative_path` (chỉ lưu nội bộ trên máy cục bộ)
8. `license_name`, `license_url`, `jamendo_track_url`, `license_permitted`, `exclusion_reason`

---

## 5. Giới hạn, Rủi ro và Các điểm chưa thể xác minh

### 5.1 Điểm chưa thể xác minh trong Phase 1 `[NOT VERIFIED]`
1. **Phân bố giấy phép thực tế trong `audio_licenses.txt`:** Chưa tải toàn bộ tệp 12.68 MB về máy để thống kê chính xác có bao nhiêu bài dùng `CC BY-NC-SA`, `CC BY-NC-ND`, `CC BY`, hay bị thiếu dòng.
2. **Tỷ lệ trùng lặp `artist_id` thực tế trong các tệp `data/splits/split-0..4/*.tsv`:** Mới đọc logic `scripts/data_split.py`; chưa tải các tệp TSV của `split-0..4` để chạy kiểm tra tập giao bằng Python.
3. **Kênh tải tệp `.tar` audio khả dụng thực tế:** Trong phiên kiểm tra `2026-11-28`, yêu cầu tự động `requests.get` tới `cdn.freesound.org/mtg-jamendo/...` (`mtg-fast`, cũng là đích redirect của `essentia.upf.edu`) và `zenodo.org/record/3826813` đều nhận **HTTP 403** (`VERIFIED`). Khả năng tải qua Google Drive (`raw_30s_audio_gids.txt` với `gdown`) hoặc tải thủ công qua trình duyệt từ nguồn chính thức hiện **chưa được kiểm chứng** (`NOT VERIFIED`).
4. **Khả năng giải mã MP3 Jamendo thực tế trên Windows:** Máy hiện có `libsndfile 1.2.2` báo hỗ trợ MP3 nhưng chưa có `ffmpeg`; cần kiểm chứng trên tệp MP3 Jamendo thật ở Phase 2.

### 5.2 Giới hạn dữ liệu & Triển khai `[VERIFIED/PROPOSED]`
- Nhãn do người tải lên Jamendo cung cấp nên có nhiễu, thiếu sót hoặc không đồng nhất giữa các nghệ sĩ.
- Không thể lưu trữ toàn bộ 508 GB / 156 GB trên ổ `D:` (còn 49.68 GiB trống), nên giai đoạn Pilot bắt buộc giới hạn 300–500 tracks từ 1 archive `.tar` duy nhất.
- Triển khai web công khai phải giữ ở chế độ phi thương mại và tuyệt đối không kèm tệp audio gốc.

---

## 6. Trạng thái thu thập dữ liệu (cuối Phase 1) `[VERIFIED]`

| Hạng mục | Trạng thái | Ghi chú |
|---|---|---|
| Kiểm tra trang chủ & GitHub repo chính thức | `VERIFIED` | Đã kiểm chứng cây thư mục, scripts, schema TSV, tag counts, licenses |
| Tải metadata `.tsv` & `audio_licenses.txt` về máy | `NOT VERIFIED` (Chưa thực hiện) | Theo quy định Phase 1, sẽ thực hiện ở Bước 2.2 của Phase 2 |
| Kiểm tra artist-disjoint split bằng code trên dữ liệu tải về | `NOT VERIFIED` (Chưa thực hiện) | Sẽ thực hiện ở Bước 2.5 của Phase 2 |
| Tải Pilot audio (300–500 tracks) & trích xuất đặc trưng | `NOT VERIFIED` (Chưa thực hiện) | Sẽ thực hiện ở Phase 2–3 |

---

## 7. Hồ sơ Tập dữ liệu Dự phòng Độc lập (Backup Datasets)

Nhằm duy trì năng lực nghiên cứu và kiểm chứng pipeline học máy âm thanh khi kênh audio MTG-Jamendo vẫn bị chặn (`BLOCKED`), hệ thống định danh các tập dữ liệu dự phòng tại `configs/datasets/datasets_registry.yaml` qua adapter độc lập (`src/data/adapters/`):

| Tập dữ liệu | Vai trò | Bài toán & Hệ nhãn gốc | Trạng thái Giấy phép | Kiểm soát Tính toàn vẹn & Rò rỉ |
|---|---|---|---|---|
| **MagnaTagATune** | Dự phòng Ưu tiên 1 | Đa nhãn `188` thẻ (`25.863` clip; `21.642` có nhãn) | Nghiên cứu học thuật (Magnatune / Law et al., ISMIR 2009) | Xác minh `annotations_final.csv` & `clip_info_final.csv`; phát hiện `45` nghệ sĩ giao nhau trên folder split mặc định -> bắt buộc chia theo nhóm nghệ sĩ (`0` trùng nghệ sĩ). |
| **GTZAN** | Dự phòng Ưu tiên 2 | Đơn nhãn `10` thể loại (`1.000` tệp `.wav`, `22.050 Hz`) | Benchmark học thuật (không có giấy phép nguồn mở chính thức) | Mirror HF `marsyas/gtzan` khớp SHA-256 `b28cc067...`; lọc bỏ `1.000` AppleDouble `._*`, phát hiện `1` tệp lỗi `jazz.00054.wav` và `14` tệp trùng byte SHA-256; không có `artist_id` trong metadata gốc. |
| **FMA Small** | Dự phòng Ưu tiên 3 | Đơn nhãn `8` thể loại (`8.000` track trong `tracks.csv`) | Metadata `CC BY 4.0`; Audio `Creative Commons` theo track | Xác minh SHA-1 `fma_metadata.zip` (`f0df49ff...`); loại bỏ hoàn toàn tệp `echonest.csv`/`raw_echonest.csv` do nguồn gốc Spotify; giữ nguyên `train`/`validation`/`test` không trùng nghệ sĩ. |

> **Quy tắc bắt buộc:** Tuyệt đối **không hợp nhất** hay **so sánh trực tiếp** các chỉ số Accuracy/F1 thô giữa các hệ phân loại có bản chất và số lớp khác nhau (`MTG-Jamendo`, `MagnaTagATune`, `GTZAN`, `FMA Small`).
