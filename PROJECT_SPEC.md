# MusicScope AI — Đặc tả Dự án (Project Specification)

**Mã tài liệu:** MSAI-PS-001  
**Phiên bản:** 2.0 (Phase 1 Baseline — Tiếng Việt)  
**Ngày cập nhật:** 2026-11-28  
**Trạng thái tổng thể:** `PROPOSED` (Chưa tải dữ liệu, chưa trích xuất đặc trưng, chưa huấn luyện mô hình)

---

## 1. Thông tin định danh dự án

- **Tên dự án:** MusicScope AI `[VERIFIED]`
- **Lĩnh vực:** Science / Technology / Artificial Intelligence (Audio Data Science & Machine Learning) `[VERIFIED]`
- **Ngôn ngữ lập trình:** Python `[VERIFIED]`
- **Giao diện người dùng:** Streamlit `[VERIFIED]`
- **Nguồn dữ liệu chính:** MTG-Jamendo Dataset (`https://mtg.github.io/mtg-jamendo-dataset/`, `https://github.com/MTG/mtg-jamendo-dataset`) `[VERIFIED]`
- **Tuyên bố độc lập với Spotify:** MusicScope AI là nền tảng nghiên cứu và học tập độc lập. Dự án tuyệt đối **không** sử dụng Spotify Content, Spotify Web API hoặc Spotify Audio Features làm dữ liệu đầu vào, nhãn, dữ liệu huấn luyện, dữ liệu kiểm thử hay dữ liệu đối chiếu thực nghiệm `[VERIFIED]`.

---

## 2. Mục tiêu dự án

Xây dựng nền tảng phân tích dữ liệu âm thanh có khả năng kiểm chứng và tái lập (reproducible), thực hiện đầy đủ 8 năng lực cốt lõi `[PROPOSED]`:

1. Khám phá và trực quan hóa dữ liệu âm nhạc (EDA, phân phối, tương quan, kiểm định thống kê).
2. Phân tích và trích xuất đặc trưng âm thanh độc lập bằng `Librosa` (Tempo, RMS Energy, Zero Crossing Rate, Spectral Centroid, Spectral Bandwidth, Spectral Rolloff, MFCC, Chroma).
3. Phân cụm âm nhạc không giám sát bằng thuật toán **K-Means** (Elbow Method, Silhouette Score, phân tích thành phần thể loại hậu kiểm).
4. Giảm chiều dữ liệu bằng **PCA** (explained variance, trực quan hóa 2D, so sánh hiệu năng trước và sau giảm chiều).
5. Phân loại đa nhãn thể loại âm nhạc (**Multi-label Classification**) phản ánh đúng bản chất một bài nhạc có nhiều genre tags.
6. Đánh giá và so sánh khách quan hiệu suất của baseline và ít nhất hai mô hình Machine Learning trên tập dữ liệu phân tách theo nghệ sĩ (artist-disjoint).
7. Xây dựng giao diện tương tác đa trang bằng **Streamlit** minh bạch nguồn dữ liệu, giấy phép và giới hạn mô hình.
8. Cho phép người dùng tải lên file âm thanh cục bộ hợp lệ (khi đã triển khai các giai đoạn sau) để trích xuất đặc trưng theo đúng schema và dự đoán thể loại theo thời gian thực, không lưu giữ dữ liệu tải lên mặc định.

---

## 3. Phạm vi dự án (Scope)

### 3.1 Trong phạm vi (In Scope) `[PROPOSED]`
- Kiểm toán metadata, kiểm định artist-disjoint splits và xây dựng license manifest cho MTG-Jamendo.
- Thiết kế và triển khai kiến trúc hai nhánh dữ liệu (**Nhánh A** — Audio Feature Dataset; **Nhánh B** — Audio + Metadata + Labels) liên kết 1-1 qua `track_id`.
- Triển khai pipeline xử lý tín hiệu âm thanh và trích xuất 61 đặc trưng số bằng `Librosa` / `SoundFile` trên tập Pilot (300–500 tracks) và tập Development (1,500–3,000 tracks) nếu đủ điều kiện bản quyền và lưu trữ.
- Phân tích thống kê mô tả, tương quan Pearson/Spearman, hiệu chỉnh đa kiểm định Benjamini–Hochberg.
- Huấn luyện phân cụm K-Means, giảm chiều PCA, và phân loại đa nhãn với `scikit-learn`.
- Đóng gói giao diện Streamlit, biểu đồ Plotly/Matplotlib, bộ kiểm thử tự động `pytest` (unit, integration, leakage tests) và chức năng xuất bảng kết quả CSV/JSON.

### 3.2 Ngoài phạm vi (Out of Scope) `[PROPOSED]`
- Tải toàn bộ kho audio thô 508 GB (`raw_30s/audio`) hoặc 156 GB (`raw_30s/audio-low`) trong Phase 1 hoặc lưu trữ audio trong Git/deployment package.
- Sử dụng bất kỳ dữ liệu nào từ Spotify (audio preview, metadata, Spotify Audio Features) hoặc gán tên các đặc trưng Librosa là Spotify Audio Features.
- Sử dụng cho mục đích thương mại khi chưa có chấp thuận bằng văn bản từ Jamendo S.A.
- Sinh nhạc (music generation), phát trực tuyến nhạc thương mại, hoặc suy diễn cảm xúc chủ quan/sinh trắc học người nghe.
- Deep learning end-to-end trên spectrogram thô ở phiên bản v1 (chỉ dùng Scikit-learn trên đặc trưng bảng trích xuất từ Librosa).

---

## 4. Yêu cầu chức năng (Functional Requirements)

| Mã | Yêu cầu chức năng | Mô tả chi tiết | Mức ưu tiên | Trạng thái |
|---|---|---|---|---|
| **FR-01** | Tiếp nhận & kiểm định dữ liệu | Đọc TSV chính thức, `audio_licenses.txt`, kiểm tra SHA-256 và lập `manifests` | Bắt buộc | `PROPOSED` |
| **FR-02** | Xây dựng Nhánh B | Lưu `track_id`, `artist_id`, `genre_tags`, `instrument_tags`, `mood_theme_tags`, `official_split_id`/`split_name`, `audio_relative_path`, `license` | Bắt buộc | `PROPOSED` |
| **FR-03** | Trích xuất đặc trưng Nhánh A | Trích xuất 61 đặc trưng số bằng `Librosa` từ audio đạt license gate và lưu bảng Parquet/CSV | Bắt buộc | `PROPOSED` |
| **FR-04** | Kiểm định toàn vẹn & chống leakage | Kiểm tra khóa duy nhất `track_id`, chặn trùng `artist_id` và audio SHA-256 xuyên split; dừng ngay nếu lỗi | Bắt buộc | `PROPOSED` |
| **FR-05** | Khám phá dữ liệu (EDA) | Tính thống kê mô tả, histogram/boxplot, tương quan Pearson/Spearman với kiểm định giả thuyết | Bắt buộc | `PROPOSED` |
| **FR-06** | Phân cụm K-Means | Chuẩn hóa `StandardScaler`, khảo sát `K=2..10`, vẽ Elbow & Silhouette, profile cụm và thành phần genre hậu kiểm | Bắt buộc | `PROPOSED` |
| **FR-07** | Giảm chiều PCA | Tính phương sai giải thích từng thành phần & tích lũy, chiếu 2D, so sánh trước và sau PCA | Bắt buộc | `PROPOSED` |
| **FR-08** | Phân loại đa nhãn | Multi-hot encoding từ tập nhãn chọn trên `train`, so sánh baseline và ≥2 mô hình bằng 6 nhóm metric chuẩn | Bắt buộc | `PROPOSED` |
| **FR-09** | Giao diện Streamlit | Cung cấp các trang: Tổng quan, Khám phá dữ liệu, Phân cụm & PCA, Phòng thí nghiệm ML, Đánh giá & Tải file âm thanh | Bắt buộc | `PROPOSED` |
| **FR-10** | Phân tích file tải lên | Cho phép upload file hợp lệ (WAV/FLAC/MP3/OGG), trích xuất cùng schema 61 đặc trưng và dự đoán đa nhãn, xóa file tạm sau xử lý | Nên có (Phase 3–4) | `PROPOSED` |
| **FR-11** | Minh bạch nguồn & giấy phép | Hiển thị thông tin CC BY-NC-SA 4.0, Apache-2.0, license từng track và cảnh báo giới hạn mô hình trên UI | Bắt buộc | `PROPOSED` |

---

## 5. Yêu cầu phi chức năng (Non-Functional Requirements)

1. **Khả năng tái lập (Reproducibility) `[PROPOSED]`:** Cố định `random_state=42`, lưu `configs/project_config.yaml`, phiên bản thư viện, mã hash dữ liệu và artifact mô hình.
2. **Tính toàn vẹn chống Leakage (Leakage Integrity) `[PROPOSED]`:** Tuyệt đối không đưa `track_id`, `artist_id`, `album_id`, đường dẫn file, metadata văn bản, split info hoặc nhãn vào `X_features`. Mọi transformer học tham số (`SimpleImputer`, `StandardScaler`, `PCA`, `CalibratedClassifierCV`, ngưỡng) chỉ được fit trên `train` (và tuning trên `validation`).
3. **Tuân thủ bản quyền & quyền riêng tư (Governance & Privacy) `[VERIFIED/PROPOSED]`:** Không lưu audio vào Git; không phân phối lại audio bản quyền Jamendo; file người dùng tải lên được xử lý tạm thời và hủy ngay sau suy luận.
4. **Hiệu năng & giới hạn lưu trữ (Performance & Storage) `[VERIFIED]`:** Ổ đĩa `D:` hiện còn `~49.68 GiB` trống (`VERIFIED`), nên thiết kế xử lý từng lô giới hạn (Pilot 300–500 tracks) thay vì tải toàn bộ 508 GB.
5. **Tính mô-đun hóa & khả năng kiểm thử (Modularity & Testability) `[PROPOSED]`:** Tách biệt hoàn toàn giao diện `app/` khỏi 10 module xử lý/ML trong `src/`, kèm bộ test `pytest` độc lập.

---

## 6. Kiến trúc hệ thống và phân chia 11 module

Kiến trúc chi tiết được định nghĩa trong [ARCHITECTURE.md](file:///d:/CSA/MusicScope%20AI/docs/ARCHITECTURE.md) `[PROPOSED]`:

```text
MTG-Jamendo Official Metadata + Audio (per-track CC licensed)
        │
        ▼
[1. Data Ingestion] ──► [4. Data Validation & Artist-Disjoint Gate]
        │                                  │
        ▼                                  ▼
  Nhánh B: audio_label_manifest       DỪNG NẾU LỖI SPLIT / LICENSE
        │
        ▼
[2. Audio Processing] ──► [3. Feature Extraction (Librosa)]
                                           │
                                           ▼
                              Nhánh A: music_features (61 features)
                                           │
            ┌──────────────────────────────┼──────────────────────────────┐
            ▼                              ▼                              ▼
    [5. EDA & Stats]         [6. Clustering & 7. PCA]        [8. Classification]
            │                              │                              │
            └──────────────────────────────┼──────────────────────────────┘
                                           ▼
                             [9. Model Evaluation] ──► [10. Visualization]
                                                                  │
                                                                  ▼
                                                        [11. Streamlit Interface]
```

**Danh mục 11 module kiến trúc `[PROPOSED]`:**
1. `src/ingestion/` — Data ingestion
2. `src/audio/` — Audio processing
3. `src/features/` — Feature extraction
4. `src/validation/` — Data validation
5. `src/eda/` — Exploratory Data Analysis
6. `src/clustering/` — Clustering (K-Means)
7. `src/dimensionality/` — Dimensionality reduction (PCA)
8. `src/modeling/` — Classification (Multi-label)
9. `src/evaluation/` — Model evaluation
10. `src/visualization/` — Visualization
11. `app/` — Streamlit interface

---

## 7. Công nghệ sử dụng và kết quả kiểm tra môi trường (Task 1)

### 7.1 Hiện trạng môi trường thực tế đã kiểm tra `[VERIFIED]`

| Thành phần | Kết quả kiểm tra trên máy (`2026-11-28`) | Trạng thái | Ghi chú kỹ thuật |
|---|---|---|---|
| Thư mục dự án | `D:\CSA\MusicScope AI` (không chứa `.git`, có 6 tệp nháp Phase 1 ban đầu) | `VERIFIED` | Đã bổ sung cấu trúc thư mục chuẩn & config nền tảng |
| Python runtime | `py` và `AppData\Local\Python\bin\python.exe` -> **Python 3.14.8** (64-bit) | `VERIFIED` | **Lưu ý PATH:** lệnh `python` trần trỏ nhầm tới Microsoft Store Alias và báo lỗi; phải dùng `py` hoặc `.venv\Scripts\python.exe` |
| pip & Git | `pip 26.3`, `git version 2.56.0.windows.2` | `VERIFIED` | Hệ thống không bị chỉnh sửa trong Phase 1 |
| Thư viện lõi (global env) | `librosa 1.0.0`, `soundfile 0.14.0` (`libsndfile 1.2.2`), `scikit-learn 1.9.1`, `streamlit 1.66.1`, `pandas 3.0.6`, `numpy 2.5.3`, `scipy 1.18.1`, `plotly 7.1.0`, `matplotlib 3.11.2`, `pytest 9.1.1`, `pyarrow 26.0.0`, `PyYAML 6.0.3`, `joblib 1.6.0` | `VERIFIED` | Kiểm tra import thành công; `libsndfile 1.2.2` báo hỗ trợ `'MP3'`; `librosa 1.0.0` dùng `librosa.feature.tempo` (`librosa.feature.rhythm` gây `AttributeError`) |
| `ffmpeg` | Không tìm thấy trên PATH | `VERIFIED` | `libsndfile 1.2.2` đọc được WAV/FLAC/OGG/MP3 chuẩn, nhưng giải mã MP3 Jamendo thực tế và định dạng khác (`.m4a`/`.aac`) chưa được kiểm chứng (`NOT VERIFIED`) |
| Dung lượng đĩa trống | `D:` còn `~49.68 GiB` (`53,341,814,784` bytes); `C:` còn `~57.87 GiB` | `VERIFIED` | Không đủ chứa toàn bộ 508 GB hoặc 156 GB audio; bắt buộc dùng mẫu giới hạn |

### 7.2 Khuyến nghị cấu hình cho Phase 2 `[PROPOSED]`
- Tạo môi trường ảo cô lập `.venv` thay vì dùng Python toàn cục.
- **Phiên bản Python khuyến nghị:** **Python 3.12.x** (hoặc **3.11.x**) để đạt độ tương thích wheel nhị phân tối ưu nhất với hệ sinh thái audio/scientific và script `Python 3.7+` của MTG-Jamendo, **hoặc** sử dụng chính **Python 3.14.8** trong `.venv` nếu kiểm thử giải mã MP3 thực tế ở Phase 2 đạt 100% ổn định (cùng rà soát `pandas 3.0` Copy-on-Write và API `librosa 1.0.0`).
- Các ràng buộc phiên bản đề xuất được lưu tại [pyproject.toml](file:///d:/CSA/MusicScope%20AI/pyproject.toml) và khóa cố định tại `requirements-lock.txt` sau khi cài `.venv` ở Phase 2.
