# BÁO CÁO KIỂM TOÁN PHASE 5 — VISUAL QA, ACADEMIC VALIDATION & UX REFINEMENT (MUSIC SCOPE AI)

**Ngày kiểm toán:** 2026-11-28  
**Trạng thái cuối cùng:** **`PHASE5_QA_COMPLETE — AWAITING OWNER REVIEW`**  
**Phân loại mức đạt (Section 12):** **`B — PARTIALLY COMPLETE`**

---

## A. Executive Summary (Tóm tắt Điều hành)

Phase 5 đã kiểm toán toàn diện giao diện 11 trang (cùng `app.py`), nội dung học thuật 17 câu hỏi Research & FAQ, toàn vẹn nguồn dữ liệu MTG-Jamendo, trải nghiệm người dùng/trợ năng và hiệu năng tải. Quá trình kiểm tra bằng Chrome Headless thực tế đã phát hiện và khắc phục kịp thời **4 lỗi thực tế**:
1. Nhãn trạng thái `.ms-pill` trên mobile (`375×812`) bị vỡ dòng theo inline strip → sửa sang `inline-block` bo góc thống nhất.
2. Mã trạng thái `"NOT VERIFIED"` không khớp khóa `"NOT_VERIFIED"` sau `replace(" ", "_")` → bổ sung `"NOT_VERIFIED": "CHƯA XÁC MINH"` trong `src/i18n/vi.py`.
3. Ký tự backtick dư bọc quanh công thức biến `$var_sym$` ở Phần B (`pages/11_Research_FAQ.py`) → loại bỏ để hiển thị KaTeX chuẩn xác.
4. Hàm lọc thể loại trong `src/services/analytics_service.py` chưa `re.escape(genre)` → bổ sung `re.escape()` tránh lỗi regex nếu tên thẻ có ký tự đặc biệt.

Đồng thời đã tăng cường nội dung học thuật `QUANT-02`, `QUANT-07` (phân biệt rõ K-Means với Classification), `QUANT-08` (khẳng định PCA không phải thuật toán phân loại), `QUANT-09` (bổ sung `Subset Accuracy`), đồng bộ nhãn cảnh báo Phase 5 (`DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA` và `AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS`), và bổ sung hướng dẫn đọc nhanh dạng progressive disclosure cho Trang 04–08.

**Lý do xếp mức `B — PARTIALLY COMPLETE` (minh bạch, không nâng hạng giả tạo):** Toàn bộ 71/71 `pytest`, `compileall`, `pip check` và kiểm tra Chrome Headless đa viewport đạt 100%, không có lỗi nghiêm trọng; tuy nhiên các giới hạn xác minh ngoài hệ thống gồm: chưa thể kết nối Chrome DevTools MCP (`DevToolsActivePort` không tồn tại), chưa kiểm thử bằng trình đọc màn hình/bàn phím thực tế, chưa chụp kiểm tra trực quan từng tab phụ của các trang `02–05, 07, 08, 10`, URL `https://www.upf.edu/web/mtg` vẫn trả `HTTP 403` với client tự động, và kho audio thật MTG-Jamendo vẫn đang `BLOCKED`.

---

## B. Visual QA (Bảng Kết quả Toàn bộ Trang Chủ + 11 Trang Phân tích)

Kiểm tra thực tế bằng Google Chrome (`C:\Program Files\Google\Chrome\Application\chrome.exe --headless=new`) kết hợp Streamlit `AppTest` và HTTP `/_stcore/health`:

| Trang / Route | HTTP 200 | Desktop `1366×768` | Mobile `375×812` | Ngoại lệ JS/ST | Ghi chú Visual QA |
|---|---:|---|---|---:|---|
| `/` (Trang chủ) | 200 | `overflowPx=0`, banner OK | `overflowPx=0`, wrap OK | 0 | Hiển thị Dark-Navy & sidebar 12 mục đồng nhất |
| `01 · Tổng quan` | 200 | `overflowPx=0`, PNG OK | `overflowPx=0`, KPI wrap OK | 0 | 4 KPI đầu, banner truy cập audio rõ ràng |
| `02 · Khám phá dữ liệu` | 200 | `overflowPx=0` | `overflowPx=0`, 7 Plotly OK | 0 | Bổ sung `re.escape()` cho bộ lọc genre |
| `03 · Đặc trưng âm thanh` | 200 | `overflowPx=0` | `overflowPx=0` | 0 | Chặn mặc định + toggle xem trước mô phỏng |
| `04 · Phân tích thống kê` | 200 | `overflowPx=0` | `overflowPx=0` | 0 | Thêm expander hướng dẫn Median/IQR/Kruskal–Wallis |
| `05 · Phân tích tương quan` | 200 | `overflowPx=0`, KaTeX OK | `overflowPx=0`, KaTeX OK | 0 | Thêm expander đọc $r$, $\rho$, BH-FDR |
| `06 · Phân cụm K-Means` | 200 | `overflowPx=0`, 4 Plotly + PNG OK | `overflowPx=0` | 0 | Cảnh báo `DỮ LIỆU MÔ PHỎNG` hiển thị rõ |
| `07 · Phân tích thành phần chính` | 200 | `overflowPx=0` | `overflowPx=0` | 0 | Expander ghi rõ PCA không phải phân loại |
| `08 · Phân loại thể loại nhạc` | 200 | `overflowPx=0` | `overflowPx=0` | 0 | Thêm expander đọc Micro/Macro F1 & Subset Accuracy |
| `09 · Đánh giá mô hình` | 200 | `overflowPx=0`, PNG OK | `overflowPx=0` | 0 | Hiển thị `MODEL_BLOCKED_FULL` + `AUDIO PILOT: BLOCKED` |
| `10 · Phân tích tệp âm thanh` | 200 | `overflowPx=0` | `overflowPx=0` | 0 | Tín hiệu mẫu 440 Hz gắn nhãn `DỮ LIỆU MÔ PHỎNG` |
| `11 · Research & FAQ` | 200 | `overflowPx=0`, 56 KaTeX (`0` lỗi), 3 Plotly, PNG sau sửa OK | `overflowPx=0`, pill wrap chuẩn, PNG OK | 0 | Kiểm tra đủ **5 viewport** (`375×812`, `430×932`, `768×1024`, `1366×768`, `1920×1080`) đều `overflowPx=0` và click sidebar từ `/` chuyển đúng `/Research_FAQ` |

---

## C. Academic Review (17 Câu hỏi Research & FAQ + Kiểm tra B1/B2/B3)

| Nhóm câu hỏi | Mã kiểm tra | Chủ đề trọng tâm | Trạng thái thẩm định |
|---|---|---|---|
| Định tính (`7`) | `QUAL-01..07` | Khái niệm định tính, yếu tố thể loại, đa dạng nội tại cùng thể loại, âm sắc (*Timbre*), kết hợp định tính–định lượng, ứng dụng thực tế, giới hạn folksonomy | **ĐẠT** — ≥ 3 câu/đáp, có ví dụ thực tế, phân biệt rõ nhận xét chủ quan với bằng chứng định lượng, kèm nguồn trích dẫn |
| Định lượng (`10`) | `QUANT-01..05` | Định lượng tín hiệu (`x[n]`, $\mu_f, \sigma_f$), Tempo/BPM & Onset Flux, RMS Energy, Spectral Centroid, MFCC 1–13 | **ĐẠT** — công thức chuẩn hóa khớp `extractor.py`, giải thích đủ biến số & đơn vị (`Hz`, `BPM`, `dB`, biên độ) |
| Định lượng (`10`) | `QUANT-06` | Correlation Analysis (`Pearson r`, `Spearman rho`, BH-FDR $q_{(k)}$) | **ĐẠT** — khẳng định rõ tương quan không bao giờ đồng nghĩa nhân quả |
| Định lượng (`10`) | `QUANT-07` | K-Means Clustering (`WCSS`, `Silhouette`) | **ĐẠT** — phân biệt rõ K-Means (không giám sát) với Classification (có giám sát), chặn rò rỉ nhãn |
| Định lượng (`10`) | `QUANT-08` | PCA (`\Sigma v_j = \lambda_j v_j`, `EVR`) | **ĐẠT** — khẳng định rõ **PCA không phải thuật toán phân loại**, chỉ khớp trên `train` |
| Định lượng (`10`) | `QUANT-09` | Precision, Recall, $F_1$, Subset Accuracy, Hamming Loss | **ĐẠT** — công thức chính xác, khẳng định `models/trained/` trống và chưa có điểm đánh giá MTG-Jamendo thật |
| Định lượng (`10`) | `QUANT-10` | Train / Validation / Test & Artist-Disjoint Split | **ĐẠT** — minh họa phép chia rời rạc $A(\cdot) \cap A(\cdot) = \varnothing$ (`0/0/0` trên `split-0`) |
| Đồng bộ tài liệu (`B3`) | 6 tệp | `pages/11_Research_FAQ.py`, `research_faq_content.py`, `RESEARCH_FAQ.md`, `RESEARCH_METHODOLOGY.md`, `DATA_DICTIONARY.md`, `README.md` | **ĐẠT** — đồng bộ thống nhất 100% số liệu & thuật ngữ |

---

## D. Data Integrity (Đối chiếu Số liệu Đã Xác minh & Tính Toàn vẹn Phase 2)

| Hạng mục số liệu | Giá trị chuẩn | Tệp kiểm chứng thực tế | Trạng thái |
|---|---:|---|---|
| Tổng bản nhạc Clean-tags | `55.609` | `data/metadata/metadata_catalog.parquet` (`SHA-256` bất biến) | KHỚP 100% |
| Nghệ sĩ duy nhất | `3.565` | `metadata_catalog.parquet` (`artist_id.nunique()`) | KHỚP 100% |
| Tổng số tags duy nhất | `195` (`95` genre / `41` instrument / `59` mood) | `metadata_catalog.parquet` & `metadata_audit.md` | KHỚP 100% |
| Hồ sơ giấy phép `audio_licenses` | `55.701` (`36.728` hợp lệ / `18.973` ND & khác) | `data/manifests/audio_licenses.csv` & `license_audit.md` | KHỚP 100% |
| Giao hợp lệ với Clean-tags | `36.664` (chênh `64` IDs do `92` tracks ngoài clean-tags) | Giao giữa `audio_licenses.csv` và `metadata_catalog.parquet` | KHỚP 100% |
| Ứng viên Pilot (Bucket 10) | `349` (`Train 211 / Validation 61 / Test 77`) | `data/manifests/pilot_candidates_proposed.csv` | KHỚP 100% |
| Audio đã giải nén / xác minh | `0` / `0` (Real decoding & ML thật: **Chưa thực hiện**) | `inspect_platform_status()` & `AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS` | KHỚP 100% |
| Bộ dữ liệu mô phỏng cô lập | `240` bản ghi | `data/synthetic/synthetic_audio_features.parquet` | Luôn gắn cảnh báo `DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA` |

---

## E. UX & Accessibility

- **Cải tiến UX:** Bổ sung 4 hộp hướng dẫn thu gọn (`st.expander` progressive disclosure) ở Trang `04`, `05`, `06`, `07`, `08` giúp học sinh hiểu cách đọc chỉ số mà không làm rối giao diện chính; loại bỏ ký tự backtick lỗi quanh biến toán học Phần B; rút gọn nhãn bước 7 sơ đồ quy trình tránh ngắt từ xấu.
- **Cải tiến Trợ năng (Accessibility):**
  - Mọi nhãn trạng thái toàn cục trong `dashboard/components/status.py`, thẻ 10 bước Phần D và chú giải Plotly `research_pipeline_diagram` đều mang tiền tố ngữ nghĩa rõ ràng (`SUCCESS ✓`, `WARNING ◐`, `BLOCKED ✕`), không phụ thuộc duy nhất vào màu sắc, kèm thuộc tính `role="status"` / `role="alert"`.
  - Bổ sung `.katex-display { overflow-x: auto; max-width: 100%; }`, `overflow-wrap: anywhere` và `min-height: 36px` với `:focus-visible` rõ nét cho các nút điều hướng nhanh `.ms-toc-link` trên mobile.

---

## F. Performance (Kết quả Đo Thực tế)

- Nhập thư viện nặng (`streamlit`, `plotly`, `librosa`, `sklearn`, `pandas`): **`2.395s`**; nhập mô-đun dự án `src.*`: **`0.107s`**.
- Đọc `metadata_catalog.parquet` (`55.609 × 24`): **`0.052s`** (lần đầu) và **`0.014s`** (lần hai); bộ nhớ DataFrame `24.85 MB`.
- Đọc `synthetic_audio_features.parquet` + tính `get_verified_overview_metrics()`: **`0.117s`**.
- Quyết định kiến trúc cache: giữ nguyên `load_metadata_catalog()` không gắn `@st.cache_data` nhằm bảo toàn khả năng monkeypatch trong kiểm thử cô lập sạch Git clone (`test_cloud_deployment_readiness.py`), trong khi tốc độ đọc thực tế chỉ ~14–52 ms.

---

## G. Regression & Test Results

- `.\.venv\Scripts\python.exe -m compileall -q app.py src dashboard pages tests`: **Exit `0`**.
- `.\.venv\Scripts\python.exe -m pip check`: **Exit `0`** (`No broken requirements found.`).
- `.\.venv\Scripts\python.exe -m pytest -vv` (`task-1204`, chạy sau edit mã cuối cùng): **`71 passed in 34.72s`**, **`0 failed`**, **`0 skipped`**.
- Chrome Headless visual spot check sau sửa cuối (`task-1210` trên cổng `8505`): `overflowPx=0`, `katex=56` (`katexErr=0`), `plotly=3`, `exc=0`, `hasNotVerifiedRaw=False`.

---

## H. Remaining Limitations (Các Vấn đề Chưa Thể Xác minh / Tồn tại)

1. Chrome DevTools MCP không kết nối trực tiếp do máy chủ thiếu `DevToolsActivePort`; đã kiểm chứng thay thế bằng Google Chrome `--headless=new` qua CDP cô lập cho toàn bộ 12 route (`1366×768` & `375×812`) và 5 viewport trên Trang 11, nhưng các tab con bên trong Trang `02–05, 07, 08, 10` mới được kiểm tra luồng chính qua `pytest AppTest` chứ chưa chụp ảnh mọi trạng thái con trên Chrome.
2. Kiểm tra điều hướng bàn phím đầy đủ (Tab order toàn trang) và trình đọc màn hình thực tế (NVDA/JAWS) chưa thực hiện trực tiếp.
3. Liên kết `https://www.upf.edu/web/mtg` trả `HTTP 403` cho script `urllib` tự động (11/12 URL còn lại trả `HTTP 200`).
4. Nguồn audio thật MTG-Jamendo vẫn bị chặn (`AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS`; `0` tệp giải mã, `models/trained/` trống).

---

## I. Modified & Added Files (Tổng hợp So với Commit `c07a1d5`)

- **Đã thêm (`8` tệp):** `pages/11_Research_FAQ.py`, `src/services/research_faq_content.py`, `docs/RESEARCH_FAQ.md`, `tests/unit/test_research_faq.py`, `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.md`, `reports/RESEARCH_FAQ_IMPLEMENTATION_AUDIT.json`, `reports/PHASE5_VISUAL_QA_AUDIT.md`, `reports/PHASE5_VISUAL_QA_AUDIT.json`.
- **Đã sửa (`19` tệp tracked):** `README.md`, `app.py`, `dashboard/components/status.py`, `dashboard/theme.py`, `docs/DATA_DICTIONARY.md`, `docs/RESEARCH_METHODOLOGY.md`, `docs/USER_GUIDE.md`, `pages/04_Statistical_Analysis.py`, `pages/05_Correlation_Analysis.py`, `pages/06_KMeans_Clustering.py`, `pages/07_PCA_Analysis.py`, `pages/08_Genre_Classification.py`, `pages/09_Model_Evaluation.py`, `pages/10_Audio_Analyzer.py`, `src/i18n/vi.py`, `src/services/analytics_service.py`, `src/visualization/plotly_charts.py`, `tests/dashboard/test_streamlit_smoke.py`, `tests/unit/test_localization_vi.py`.

---

## J. Git Safety Confirmation

- **Không commit, không push, không deploy, không merge/rebase/reset/checkout.**
- Toàn bộ checksum SHA-256 của 14 tệp bằng chứng Phase 2, Phase 2.1, Phase 2.2, `manifests/`, `splits/`, `metadata_catalog.parquet` và `synthetic_audio_features.parquet` đối chiếu trước và sau Phase 5 **giống nhau tuyệt đối**.
- `git diff --check`: **`0` lỗi**. Mọi thay đổi chỉ nằm trên working tree chờ chủ dự án rà soát.
