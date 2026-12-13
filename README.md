# MusicScope AI — Multi-Source Music Analytics & ML Research Platform

**MusicScope AI** là nền tảng nghiên cứu khoa học dữ liệu âm nhạc, trích xuất đặc trưng âm thanh (`65` đặc trưng bảng + `192d` log-Mel = `257d`), phân tích thống kê, phân cụm/giảm chiều, và học máy phân loại thể loại nhạc xây dựng trên **Python** và **Streamlit** (giao diện Dark-Navy tiếng Việt).

> **Trạng thái nghiên cứu & triển khai (Cập nhật 13/12/2026 — Post Phase 12/13 & Cloud Hardening):**
> - **Siêu dữ liệu chuẩn hóa Canonical Schema v2 (`90,472` bản ghi):** Đã hợp nhất metadata sạch từ 4 nguồn (`MTG-Jamendo`: `55,609`; `MagnaTagATune`: `25,863`; `FMA Small`: `8,000`; `GTZAN`: `1,000`) với `0` dữ liệu synthetic và `0` dữ liệu Spotify trộn lẫn.
> - **Trạng thái Audio & Huấn luyện Mô hình:**
>   - `MTG-Jamendo`: `0` tệp audio cục bộ (`audio_status = BLOCKED`); chưa huấn luyện mô hình production.
>   - `MagnaTagATune` & `FMA Small`: Đã xác minh siêu dữ liệu và license buckets (`METADATA_VERIFIED_AUDIO_MISSING`); chờ cấp/thu thập audio đa nguồn (`0` MP3 cục bộ).
>   - `GTZAN` (`INTERNAL_POC_ONLY` / `RESEARCH_ONLY_UNCLEAR_COPYRIGHT`): Cục bộ có `984` tệp WAV sạch + feature cache v2 (`65F + 192d Mel`) và mô hình POC **`HybridSoftVoting_257d`** (`Test Accuracy = 0.7703`, `Macro-F1 = 0.7660`, split `688 / 148 / 148`). **Không dùng cho production và không tái phân phối thương mại.**
> - **Chế độ Streamlit Community Cloud:** Trên kho Git công khai / Cloud, các tệp audio thô (`data/backup/` ~4.11 GiB) và gói trọng số GTZAN POC (`models/experiments/gtzan_v2/model_bundle.joblib`, `35.03 MiB`) bị **loại trừ khỏi Git theo chính sách dữ liệu**. Ứng dụng vẫn vận hành ổn định `15/15` tuyến đường (route) trên Cloud ở chế độ metadata/synthetic/upload-waveform DSP tức thời, **tuyệt đối không âm thầm fallback về mô hình cũ `LinearSVC_Calibrated`**.
> - **Tách biệt Dữ liệu Tổng hợp (`SYNTHETIC_DEMO`):** Mọi phân tích khám phá khi thiếu dữ liệu audio thật (`240` bản ghi giả lập ở các trang `03–09`, `12–13`) đều được gắn cờ và cảnh báo rõ ràng; dữ liệu synthetic không bao giờ đi vào huấn luyện hoặc kiểm thử mô hình thật.

---

## 1. Kiến trúc 15 Route & Tính năng Chính

- **`app.py`** — Trang chào, cổng kiểm soát dữ liệu thật vs giả lập và trạng thái nền tảng.
- **`01_Overview.py` & `02_Dataset_Explorer.py`** — Kiểm toán tổng hợp 4 bộ dữ liệu (`MTG-Jamendo`, `GTZAN`, `FMA Small`, `MagnaTagATune`), đối chiếu bản quyền Creative Commons / Internal POC và bảng điều phối Canonical Schema v2 (`90,472` bản ghi).
- **`03_Audio_Features.py` — `07_PCA_Analysis.py`** — Phân tích `65` đặc trưng âm thanh, thống kê mô tả, kiểm định giả thuyết / FDR Benjamini-Hochberg, phân cụm K-Means & giảm chiều PCA.
- **`08_Genre_Classification.py` & `09_Model_Evaluation.py`** — Khám phá phân loại thể loại và đánh giá mô hình (`HybridSoftVoting_257d` cho chế độ POC cục bộ khi có bundle + report; cảnh báo minh bạch khi chạy Cloud không có trọng số).
- **`10_Audio_Analyzer.py`** — Tải lên tệp `.wav`/`.mp3`/`.flac`/`.ogg` hoặc dùng âm thanh mẫu để trích xuất `65` đặc trưng DSP & phổ Mel tức thời (`libsndfile1` + `ffmpeg`); hỗ trợ suy luận POC nếu triển khai cục bộ có `model_bundle.joblib`.
- **`11_Research & FAQ` (`11_Research_FAQ.py`)** — Trang hỏi đáp nghiên cứu (`Research & FAQ`) về `65` đặc trưng âm thanh, kiểm soát rò rỉ dữ liệu, chính sách bản quyền và trạng thái mô hình.
- **`12_Listener_Trends.py` & `13_Music_Similarity.py`** — Khám phá xu hướng người nghe (`SYNTHETIC_DEMO`) và tìm kiếm bản nhạc tương đồng theo vector đặc trưng chuẩn hóa.
- **`14_Research_Reports.py`** — Sinh báo cáo khoa học tự động định dạng **PDF** (Matplotlib `PdfPages`, font `DejaVu Sans` tương thích Linux), **Markdown**, **HTML**, **CSV**, **JSON** trong bộ nhớ không ghi rác xuống cây Git.

---

## 2. Yêu cầu Hệ thống & Môi trường Hỗ trợ

- **Python:** **`>=3.12,<3.15`** (khuyến nghị **Python `3.12`** cho Streamlit Community Cloud & Dev Container; đã kiểm chứng thực tế trên cả Windows Python `3.14.8` và WSL Linux Python `3.12.16`).
- **Thư viện hệ thống Linux (`packages.txt`):** `libsndfile1`, `ffmpeg`.
- **Ràng buộc thư viện chính (`requirements.txt`):**
  - `streamlit>=1.67.0,<2.0.0` (hỗ trợ đầy đủ `width="stretch"` và tham số biểu đồ hiện đại).
  - `scikit-learn>=1.9.1,<1.10.0` (ngăn lỗi không tương thích pickle `Tree.__cinit__` trên `1.10.x`).
  - `numpy>=2.0.0,<3.0.0`, `pandas>=2.2.0,<4.0.0`, `scipy>=1.14.0,<2.0.0`, `statsmodels>=0.14.0,<1.0.0`, `librosa>=1.0.0,<2.0.0`, `soundfile>=0.13.0,<1.0.0`, `plotly>=6.0.0,<8.0.0`, `matplotlib>=3.9.0,<4.0.0`, `pyarrow>=18.0.0`.
- **Secrets:** Ứng dụng lõi **không yêu cầu bất kỳ API key hay `.streamlit/secrets.toml` nào**. Không sử dụng Spotify Web API.

---

## 3. Hướng dẫn Cài đặt & Chạy Cục bộ

### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

### Linux / Dev Container (Python 3.12)
```bash
sudo apt-get update && sudo xargs apt-get install -y --no-install-recommends < packages.txt
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Kiểm thử Tự động
```bash
# Kiểm thử đầy đủ trên môi trường cục bộ (khi có dữ liệu nghiên cứu & dev dependencies)
pytest

# Trên clone Git sạch (không có data/backup/ và model_bundle.joblib):
# Các bài test gắn @pytest.mark.research_local sẽ tự động skip an toàn.
```

---

## 4. Hướng dẫn Triển khai Streamlit Community Cloud

1. **Repository:** `HarryHoang11/MusicScope-AI`
2. **Branch:** `phase-8-accuracy-reliability` (hoặc `main` sau khi owner merge nhánh đã được phê duyệt).
3. **Main file path:** `app.py`
4. **Python version (Advanced settings):** **`3.12`**
5. **Dependencies tự động:** `requirements.txt` (Python packages) + `packages.txt` (`libsndfile1`, `ffmpeg`, giữ chuẩn `LF` nhờ `.gitattributes`).
6. **Cấu hình giao diện & bảo mật (`.streamlit/config.toml`):** Dark-Navy theme (`#0B1120` / `#22D3EE`), `gatherUsageStats = false`, `enableXsrfProtection = true`, `maxUploadSize = 50`.
7. **Secrets:** Để trống (không cần cấu hình `GEMINI_API_KEY` hay secret bên ngoài).

---

## 5. Tài liệu & Báo cáo Kiểm toán Liên quan

- Kiểm toán triển khai Cloud: [STREAMLIT_CLOUD_DEPLOYMENT_AUDIT.md](reports/deployment/STREAMLIT_CLOUD_DEPLOYMENT_AUDIT.md)
- Kế hoạch triển khai & vận hành: [STREAMLIT_CLOUD_DEPLOYMENT_PLAN.md](reports/deployment/STREAMLIT_CLOUD_DEPLOYMENT_PLAN.md)
- Danh mục tệp GitHub & chính sách loại trừ: [GITHUB_DEPLOYMENT_MANIFEST.md](reports/deployment/GITHUB_DEPLOYMENT_MANIFEST.md)
- Báo cáo tương thích Linux Python 3.12: [CLOUD_COMPATIBILITY_REPORT.md](reports/deployment/CLOUD_COMPATIBILITY_REPORT.md)
- Tổng hợp thực thi hardening: [OVERNIGHT_EXECUTION_REPORT.md](reports/deployment/OVERNIGHT_EXECUTION_REPORT.md)
- Chi tiết phục hồi lịch sử GitHub (Phase G2+H): [PHASE_H_POST_REPAIR_REPORT.md](reports/github-recovery/PHASE_H_POST_REPAIR_REPORT.md)
