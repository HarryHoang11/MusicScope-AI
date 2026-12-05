# MusicScope AI — Nền tảng Phân tích Âm nhạc, Xử lý Tín hiệu & Học máy Đa nhãn

> **Trạng thái Nghiên cứu & Dữ liệu Hiện tại (`2026-11-28`)**
> - **Siêu dữ liệu & Giấy phép MTG-Jamendo:** `SIÊU DỮ LIỆU ĐÃ XÁC MINH` (`55.609` bản nhạc, `3.565` nghệ sĩ, `195` nhãn, `36.664` bản nhạc khớp catalog hợp lệ / `36.728` bản ghi giấy phép hợp lệ tổng thể, `349` ứng viên Pilot)
> - **Thu thập Audio Pilot (`Phase 2.1`):** `ĐANG BỊ CHẶN (BLOCKED)` (`data/interim/raw_30s_audio-10.tar` chưa tồn tại; `0` tệp MP3 cục bộ)
> - **Giải quyết Truy cập Nguồn Chính thức (`Phase 2.2`):** `GIẢI QUYẾT MỘT PHẦN (PARTIALLY_RESOLVED)` (siêu dữ liệu GitHub mở; kênh CDN audio trả HTTP `403` / cần nhóm duy trì cấp quyền)
> - **Mô hình Học máy (`models/trained/`):** `MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN | CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ`
> - **Trạng thái Triển khai:** Hoàn thiện toàn bộ giao diện, báo cáo, notebook tiếng Việt và cấu hình sẵn sàng phát hành lên GitHub / Streamlit Community Cloud

---

## 1. Tổng quan & Nguyên tắc Khoa học

**MusicScope AI** là nền tảng nghiên cứu Khoa học Dữ liệu Âm nhạc (*Music Information Retrieval*) và Phân loại Thể loại Nhạc Đa nhãn dựa trên bộ dữ liệu chính thức **MTG-Jamendo** (`https://github.com/MTG/mtg-jamendo-dataset`, commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`).

Các nguyên tắc cốt lõi được thực thi nghiêm ngặt:
1. **Không ngụy tạo dữ liệu hay kết quả thật:** Dữ liệu giả lập kiểm thử nằm cô lập tại `data/synthetic/` và luôn hiển thị cảnh báo **`DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN`**. `train_and_evaluate_multilabel_suite()` từ chối chạy nếu audio chưa `VERIFIED` (trừ khi truyền `allow_synthetic=True`), còn `save_verified_model_bundle()` từ chối lưu mô hình tổng hợp vào `models/trained/`.
2. **Độc lập hoàn toàn với Spotify:** Trích xuất `65` đặc trưng miền thời gian, phổ tần, nhịp điệu, hòa âm (`Chroma`) và `MFCC` trực tiếp từ tín hiệu âm thanh bằng **Librosa** và **SoundFile** (`0` nội dung hay đặc trưng Spotify).
3. **Tường lửa Chống Rò rỉ Dữ liệu (Anti-Data-Leakage):** Bộ chuẩn hóa `StandardScaler`, phép chiếu `PCA`, từ vựng nhãn `MultiLabelBinarizer` và tinh chỉnh ngưỡng quyết định chỉ được khớp trong phạm vi `train` / `validation`, tách biệt nghệ sĩ (`artist-disjoint`) hoàn toàn trên `split-0`.
4. **Bản địa hóa tiếng Việt toàn diện:** Tập trung chuỗi hiển thị tại `src/i18n/vi.py` cùng từ điển thuật ngữ chuẩn [docs/VIETNAMESE_GLOSSARY.md](docs/VIETNAMESE_GLOSSARY.md), giữ nguyên 100% mã cột gốc (`track_id`, `artist_id`, v.v.) trong pipeline lưu trữ.

---

## 2. Kiến trúc & Cấu trúc Dự án

```text
MusicScope AI/
├── app.py                        # Điểm khởi chạy chính Streamlit Dashboard (Trang chủ)
├── pages/                        # 10 trang phân tích + Research & FAQ + Listener Trends + Music Similarity + Research Reports (tiếng Việt)
├── dashboard/                    # Chủ đề Dark-Navy Modern Scientific Analytics & component tái sử dụng
├── src/
│   ├── i18n/vi.py                # Từ điển Việt hóa tập trung & ánh xạ cột hiển thị
│   ├── config.py                 # Đường dẫn chuẩn & kiểm tra PlatformStatus thời gian thực
│   ├── audio/validator.py        # Kiểm định SHA-256, SoundFile & Librosa
│   ├── ingestion/                # Phân tích metadata TSV, giấy phép CC, split-0 & kiểm toán Pilot .tar
│   ├── preprocessing/            # Trình dựng metadata catalog & fixture tổng hợp tách biệt
│   ├── feature_extraction/       # Bộ trích xuất 65 đặc trưng Librosa độc lập (librosa_v1_65f)
│   ├── statistical_analysis/     # Thống kê mô tả, Kruskal–Wallis, Pearson/Spearman + BH-FDR
│   ├── listener_analytics/       # Phân tích hành vi & xu hướng người nghe Privacy by Design
│   ├── clustering/               # Phân cụm K-Means không giám sát & đối chiếu thể loại hậu nghiệm
│   ├── dimensionality_reduction/ # PCA khớp trên train & so sánh K-Means trước/sau PCA
│   ├── classification/           # Huấn luyện & tinh chỉnh ngưỡng phân loại đa nhãn OVR
│   ├── evaluation/               # Điểm F1 Micro/Macro/Weighted, Hamming Loss, PR-AUC, Ma trận nhầm lẫn
│   ├── visualization/            # Biểu đồ tương tác Plotly & biểu đồ tĩnh độ phân giải cao Matplotlib/Seaborn
│   ├── reporting/                # Sinh tự động 7 báo cáo Markdown, HTML & JSON provenance tiếng Việt
│   └── services/                 # Thống kê suy diễn nâng cao, độ tương đồng âm nhạc, sinh báo cáo PDF/pipeline 10 bước & phân tích tệp tải lên
├── notebooks/                    # 5 Jupyter Notebooks đã thực thi kèm thuyết minh tiếng Việt (01..05)
├── configs/                      # project_config.yaml, audio_config.yaml, feature_config.yaml, model_config.yaml
├── packages.txt                  # Gói hệ thống Linux (libsndfile1, ffmpeg) cho Streamlit Cloud
├── requirements.txt              # Danh sách thư viện tương thích đa nền tảng cho Streamlit Cloud
├── requirements-lock.txt         # Bản đóng băng chính xác môi trường .venv cục bộ (Python 3.14.8)
├── tests/                        # Bộ kiểm thử unit, integration, leakage, i18n, notebook & AppTest
└── docs/                         # Hướng dẫn sử dụng, phát triển, phương pháp luận, từ điển dữ liệu & model card
```

---

## 3. Hướng dẫn Cài đặt & Khởi chạy Cục bộ

Luôn sử dụng môi trường ảo cô lập `.venv` trên Windows:

```powershell
# 1. Kiểm tra Python trong .venv
.\.venv\Scripts\python.exe --version

# 2. Cài đặt đúng phiên bản đã khóa (tùy chọn khi tạo mới môi trường)
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt

# 3. Kiểm tra biên dịch mã nguồn
.\.venv\Scripts\python.exe -m compileall app.py src dashboard pages

# 4. Chạy toàn bộ bộ kiểm thử tự động pytest
.\.venv\Scripts\python.exe -m pytest -vv

# 5. Tái tạo và chạy toàn bộ 5 Jupyter Notebooks
.\.venv\Scripts\python.exe scripts\build_notebooks.py --execute

# 6. Khởi chạy Dashboard tương tác bằng tiếng Việt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

---

## 4. Điều kiện Mở khóa Thực nghiệm Audio Thật (Phase 3+)

1. Tải hợp lệ tệp `raw_30s_audio-10.tar` từ kênh chính thức / nhóm duy trì MTG-Jamendo về `data/interim/raw_30s_audio-10.tar`.
2. Kiểm tra SHA-256 trùng khớp `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a` qua `src/ingestion/archive_pilot.py`.
3. Giải nén an toàn vào `data/interim/audio_pilot/` và xác minh đủ `349` bản nhạc Pilot (`pilot_actual.csv` trạng thái `PASS`).
4. Khi `inspect_platform_status().audio_status == "VERIFIED"`, `extract_pilot_feature_table()` và `train_and_evaluate_multilabel_suite()` sẽ tự động mở khóa huấn luyện trên audio thật.

---

## 5. Hướng dẫn Triển khai lên Streamlit Community Cloud

MusicScope AI đã sẵn sàng cấu hình phát hành công khai lên **Streamlit Community Cloud** (`https://share.streamlit.io/`) với entrypoint `app.py`:

- **Entrypoint chính:** `app.py` (giao diện tối Dark-Navy tại `.streamlit/config.toml`)
- **Thư viện Python:** `requirements.txt` (khai báo dải phiên bản tương thích Linux Python `3.11`/`3.12`; tệp `requirements-lock.txt` giữ bản đóng băng Windows cục bộ)
- **Gói hệ thống Linux (`packages.txt`):** `libsndfile1`, `ffmpeg` (định dạng Unix `LF` phục vụ giải mã âm thanh bằng `soundfile` & `librosa` trên Trang 10)
- **Phiên bản Python đề xuất trên Cloud:** **`3.12`** (chọn trong mục *Advanced settings* trên Streamlit Cloud)
- **Secrets cần thiết:** Không cần (`0` API key hay `.streamlit/secrets.toml`)
- **Dữ liệu sử dụng trên Cloud:** Tự động đọc các tệp tóm tắt đã xác minh và track trong Git (`data/metadata/metadata_catalog.parquet`, `data/splits/split_audit.json`, `data/synthetic/synthetic_audio_features.parquet`, `outputs/tables/verified_license_distribution.csv`, `reports/archive_readiness_audit.json`), tuyệt đối không đưa `data/raw/`, `data/interim/`, `.venv/` hay `models/trained/` lên Git.

### Quy trình Xuất bản cho Chủ Dự án
1. Kiểm tra `git status`, `git commit` và `git push` nhánh `main` lên `https://github.com/HarryHoang11/MusicScope-AI.git`.
2. Truy cập [share.streamlit.io](https://share.streamlit.io/), chọn **Create app**, trỏ tới repo `HarryHoang11/MusicScope-AI`, nhánh `main`, đường dẫn chính `app.py`, chọn **Python 3.12**.
3. Nhấn **Deploy** và kiểm tra URL công khai sau khi hoàn tất.

---

## 6. Danh mục Tài liệu

- **Từ điển Thuật ngữ Khoa học:** [docs/VIETNAMESE_GLOSSARY.md](docs/VIETNAMESE_GLOSSARY.md)
- **Hướng dẫn Sử dụng Dashboard:** [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- **Hướng dẫn Kỹ sư Phát triển:** [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- **Phương pháp luận Nghiên cứu:** [docs/RESEARCH_METHODOLOGY.md](docs/RESEARCH_METHODOLOGY.md)
- **Câu hỏi, Phương pháp & Nguồn Dữ liệu (Research & FAQ):** [docs/RESEARCH_FAQ.md](docs/RESEARCH_FAQ.md)
- **Phương pháp & Từ điển Dữ liệu Người nghe (Phase 6):** [docs/LISTENER_TRENDS_METHODOLOGY.md](docs/LISTENER_TRENDS_METHODOLOGY.md), [docs/LISTENER_DATA_DICTIONARY.md](docs/LISTENER_DATA_DICTIONARY.md)
- **Tài liệu Nâng cấp Phase 7:** [docs/ADVANCED_STATISTICS_METHODOLOGY.md](docs/ADVANCED_STATISTICS_METHODOLOGY.md), [docs/MUSIC_SIMILARITY_METHODOLOGY.md](docs/MUSIC_SIMILARITY_METHODOLOGY.md), [docs/RESEARCH_REPORT_GENERATOR.md](docs/RESEARCH_REPORT_GENERATOR.md)
- **Từ điển Dữ liệu & Đặc trưng:** [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)
- **Hồ sơ Quản trị Mô hình (Model Card):** [docs/MODEL_CARD.md](docs/MODEL_CARD.md)
- **Báo cáo Kiểm toán Gốc & Triển khai:** [PROJECT_SPEC.md](PROJECT_SPEC.md), [DATASET_CARD.md](DATASET_CARD.md), [ML_DESIGN.md](ML_DESIGN.md), [reports/PHASE2_1_FINAL_REPORT.md](reports/PHASE2_1_FINAL_REPORT.md), [reports/VIETNAMIZATION_AUDIT.md](reports/VIETNAMIZATION_AUDIT.md)

---

## 7. Tích hợp Tập dữ liệu Dự phòng Độc lập (Backup Dataset Integration)

Khi kênh audio của **MTG-Jamendo** đang ở trạng thái `BLOCKED`, nền tảng bổ sung lớp adapter độc lập tại `src/data/adapters/` và pipeline caching `src/feature_extraction/pipeline.py` (không trộn hệ nhãn, không giả lập audio, không dùng Spotify):

1. **MagnaTagATune (Ưu tiên 1 — Đa nhãn 188 thẻ):** Đã xác minh siêu dữ liệu chính thức (`25.863` clip / `21.642` clip có nhãn, `270` nghệ sĩ) từ `mirg.city.ac.uk`; áp dụng tách tập `artist-disjoint` (`GroupShuffleSplit`) do phát hiện `45` nghệ sĩ bị rò rỉ nếu dùng tách thư mục `0-b / c / d-f` mặc định. Audio archive (`~2,77 GiB` across `mp3.zip.001..003`) chưa trích xuất cục bộ do giới hạn băng thông tải tuần tự từ máy chủ gốc.
2. **GTZAN Genre Collection (Ưu tiên 2 — Đơn nhãn 10 thể loại):** Đã tải và xác minh SHA-256 từ nguồn mirror Hugging Face `marsyas/gtzan` (`1.000` tệp `.wav` sau khi lọc `1.000` tệp sidecar macOS `._*`), phát hiện `1` tệp lỗi `jazz/jazz.00054.wav` và `14` tệp trùng lặp SHA-256 (bao gồm cặp khác nhãn `metal.00058.wav == rock.00016.wav`) được lọc triệt để trước khi huấn luyện benchmark. Chỉ sử dụng cho benchmark học thuật phi thương mại do không có giấy phép nguồn mở chính thức.
3. **FMA Small (Ưu tiên 3 — Đơn nhãn 8 thể loại, Creative Commons):** Đã xác minh siêu dữ liệu chính thức (`fma_metadata.zip`, SHA-1 khớp `f0df49ffe5f2a6008d7dc83c6915b31835dfe733`, `8.000` bản nhạc `fma_small` từ `2.309` nghệ sĩ) và loại bỏ hoàn toàn các tệp `echonest` liên quan Spotify; gói audio `fma_small.zip` (`~7,15 GiB`) chưa tải cục bộ.
