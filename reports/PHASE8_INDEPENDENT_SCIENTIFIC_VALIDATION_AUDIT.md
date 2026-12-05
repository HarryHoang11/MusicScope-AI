# BÁO CÁO KIỂM TOÁN ĐỘC LẬP PHASE 8 — INDEPENDENT SCIENTIFIC VALIDATION, REPRODUCIBILITY & RELEASE READINESS AUDIT

**Dự án:** MusicScope AI (`D:\CSA\MusicScope AI`)  
**Ngày kiểm toán:** 2026-11-28  
**Nhánh / HEAD nền (không thay đổi):** `main` / `c07a1d5fa40ed706fe791125a492735f943be88f`  
**Phân loại Kiểm toán (Section 16):** **`B — CONDITIONALLY VERIFIED`**  
**Trạng thái Cuối cùng:** **`PHASE8_COMPLETE — AWAITING OWNER REVIEW`**

---

## 1. Executive Summary

Cuộc kiểm toán độc lập Phase 8 đã đánh giá thực chứng các mô-đun thống kê suy diễn, độ tương đồng âm nhạc, phân tích người nghe, bộ sinh báo cáo khoa học & PDF đa trang, tính toàn vẹn provenance, quyền riêng tư/bảo mật, khả năng tái lập, trợ năng DOM và khả năng triển khai Linux cho **MusicScope AI** mà không mặc định tin vào báo cáo Phase 7.

Quá trình kiểm chứng thực tế bằng bộ test toán học độc lập viết từ nguyên lý gốc ([tests/validation/test_statistical_independent_validation.py](../tests/validation/test_statistical_independent_validation.py), [tests/validation/test_similarity_and_analytics_validation.py](../tests/validation/test_similarity_and_analytics_validation.py)) kết hợp giải nén stream PDF và xem trực quan bằng Google Chrome PDFium đã **phát hiện 5 sai lỗi thực tế (1 lỗi nghiêm trọng về căn chỉnh ghép cặp trong `paired_t`, 1 lỗ hổng bỏ qua chuỗi đồng thuận `"False"/"0"/"no"`, 3 lỗi nhất quán HTML/PDF & tọa độ tiêu đề PDF)** và toàn bộ đã được khắc phục tối thiểu, sau đó kiểm chứng lại với **`103/103 passed`** (`0 failed`, `0 skipped`).

**Lý do xếp mức `B — CONDITIONALLY VERIFIED` (trung thực tuyệt đối theo Section 16):** Toàn bộ mã nguồn thống kê, similarity, provenance, PDF, privacy và regression đều đạt chuẩn sau sửa lỗi và không còn lỗi nghiêm trọng mở; tuy nhiên **môi trường Linux sạch chưa thể thực thi trực tiếp** (`LINUX VALIDATION NOT EXECUTED` do máy chủ Windows chưa cài WSL và Docker), **kiểm thử trình đọc màn hình thực tế (NVDA/JAWS)** chưa có công cụ thực thi, và **kho âm thanh thật MTG-Jamendo cùng dữ liệu người nghe thật** vẫn bị chặn/trống (`0` tệp giải mã thật, `0` khảo sát thật).

---

## 2. Scope and Methodology

- **Báo cáo & Tài liệu đã đọc đầy đủ:** `reports/PHASE5_VISUAL_QA_AUDIT.{md,json}`, `reports/PHASE6_LISTENER_TRENDS_AUDIT.{md,json}`, `reports/PHASE7_ADVANCED_MUSIC_INTELLIGENCE_AUDIT.{md,json}`, cùng toàn bộ `8` tài liệu khoa học trong `docs/`.
- **Mã nguồn kiểm toán trực tiếp:** `src/services/advanced_statistics.py`, `src/statistical_analysis/{stats,correlation}.py`, `src/services/music_similarity.py`, `src/services/research_report_generator.py`, `src/listener_analytics/{analytics,privacy,schemas}.py`, `src/visualization/{similarity_charts,listener_charts}.py`, và `pages/{04,05,12,13,14}`.
- **Nguyên tắc kiểm định:** Không dùng chính hàm cần kiểm toán làm hàm tham chiếu; tự cài đặt độc lập quy ước mẫu (`ddof=1`), percentile tuyến tính, skewness $G_1$ / excess kurtosis $G_2$, Kendall $\tau_b$ từ đếm cặp thuận/nghịch, phép chiếu phần dư OLS $I - Z(Z^\top Z)^+ Z^\top$ và bước tiến đơn điệu Benjamini–Hochberg để đối chứng.

---

## 3. Statistical Independent Validation (Workstream A1)

- **Quy ước toán học xác nhận trên nguồn dữ liệu tay `[1, 2, 3, 4, 5]`:**
  - Phương sai & độ lệch chuẩn dùng công thức **mẫu hiệu chỉnh (`ddof=1`)**: `variance = 2.5` (khác phương sai tổng thể `2.0`), `std = sqrt(2.5)`.
  - Tứ phân vị `Q1/Median/Q3` dùng nội suy tuyến tính NumPy (`q25 = 2.0`, `q75 = 4.0`, `iqr = 2.0`).
  - Độ lệch (`skewness`) và độ nhọn (`kurtosis`) dùng công thức **Fisher-Pearson hiệu chỉnh chệch (`bias=False`)** và **Excess Kurtosis** (phân bố chuẩn = `0`); xác minh khớp trên mẫu lệch `[1, 1, 2, 3, 5, 8, 20]` trong sai số `< 1e-7`.
  - Trường hợp biên: `mean == 0` (`[-2, -1, 0, 1, 2]`) trả `cv_pct = NaN` an toàn không chia cho 0; cột toàn `NaN`/`Inf` trả DataFrame rỗng; hằng số trả `std = variance = iqr = 0.0`.

---

## 4. Confidence Interval Validation (Workstream A2)

- Xác minh đồng thời mức **90%**, **95%**, **99%** qua công thức tham số Student-$t$ ($df = n - 1$, $SE = s/\sqrt{n}$) khớp công thức chuẩn SciPy.
- Khi mẫu nhỏ và lệch ($n < 30$ với độ lệch/phi chuẩn), chế độ `auto` chọn **Bootstrap Percentile (1.000 lần lặp)**; chuỗi nhãn phương pháp ghi rõ `Bootstrap Percentile` và **không** giả danh `BCa`.
- Xác nhận tái lập tuyệt đối khi giữ nguyên `random_state`; từ chối an toàn (`valid=False`) khi $n < 2$ hoặc phương sai bằng 0.

---

## 5. Hypothesis Testing Validation (Workstream A3)

Kiểm toán cả `9` phép kiểm định so với tham chiếu độc lập SciPy (`independent_t`, `paired_t`, `one_way_anova`, `welch_anova`, `chi_square`, `mann_whitney_u`, `kruskal_wallis`, `shapiro_wilk`, `levene`):
- **Phát hiện & sửa lỗi `paired_t` (Critical):** Trước khi sửa, `run_hypothesis_test()` gọi `_clean_array(g)` độc lập cho từng mảng trước nhánh `paired_t`; kết quả với `p1 = [10, nan, 30, 42, 53]` và `p2 = [9, 999, nan, 39, 49]`, thay vì chỉ giữ `3` cặp chung hợp lệ (`df = 2`), hàm lại thu gọn thành `4` phần tử lệch chỉ số và tính `t` sai trên cặp giả `(30, 999)` (`df = 3`). Sau sửa lỗi bằng kiểm tra độ dài gốc & lọc chung `np.isfinite(s1) & np.isfinite(s2)`, `df = 2` và thống kê/p-value khớp chính xác `ttest_rel`.
- **Phát hiện & sửa lỗi `independent_t`:** Khi cả hai nhóm đều có phương sai bằng 0 (`[5,5,5]` vs `[5,5,5]`), trước đây `ttest_ind` trả `NaN`; đã bổ sung rào chắn `ValueError` minh bạch.
- **Chi-square & Shapiro–Wilk:** Kiểm định Chi-square cảnh báo khi `>20%` ô có tần suất kỳ vọng `< 5` hoặc có ô `< 1` (`df_sparse` đã kiểm chứng `passed=False`); Shapiro–Wilk chặn mẫu phương sai 0 và giới hạn `3 <= n <= 5000`.

---

## 6. Effect Size Validation (Workstream A4)

- Kiểm chứng **chiều ảnh hưởng** trên `g1 = [10..15] > g2 = [2..7]`: `Cohen's d > 0`, `Rank-Biserial r_rb > 0`, và khi đảo chiều `[g2, g1]` cả hai đổi dấu chính xác (`-val`).
- Kiểm chứng hiệu chỉnh chệch mẫu nhỏ: `|Hedges' g| < |Cohen's d|`.
- Kiểm chứng `η²` (`0 <= η² <= 1`), `Cramér's V = sqrt(chi2 / (N * min(r-1, c-1)))` trên bảng chéo và `Epsilon-squared ε²` trên Kruskal–Wallis.

---

## 7. Correlation and FDR Validation (Workstream A5 & A6)

- Kiểm chứng tương quan dương hoàn hảo (`r = +1.0`), âm hoàn hảo (`r = -1.0`), Kendall $\tau_b$ khớp hàm đếm cặp thuận/nghịch độc lập, loại cột hằng số trước hiệu chỉnh đa kiểm định.
- **Partial Correlation:** Kiểm chứng khớp sai số `< 1e-7` với phép chiếu ma trận phần dư $P = Z_{\text{aug}} Z_{\text{aug}}^+$; bổ sung phát hiện ma trận suy biến khi biến kiểm soát có đa cộng tuyến (`rank_z < ncol`) và trả `partial_r = None` kèm `partial_note` rõ ràng khi thiếu bậc tự do.
- **Benjamini–Hochberg FDR:** Kiểm chứng khớp sai số `< 1e-12` với cài đặt step-up đơn điệu độc lập, nằm hoàn toàn trong `[0, 1]`. Mọi bảng đều kèm cảnh báo tương quan không suy ra nhân quả.

---

## 8. Music Similarity Validation (Workstream B1–B6)

- Đối chứng bằng tay `Euclidean L2`, `Manhattan L1`, `Cosine` và `Pearson` trên fixture vector đơn vị trực giao/đối xứng/trùng/zero-vector: loại chính bản thân truy vấn, vector trùng đứng `#1` với độ tương đồng `1.0`, thứ hạng hòa sắp ổn định theo `track_id`, zero-vector Cosine gán an toàn `0.0` (`0` `NaN`).
- Mahalanobis chặn thành công ma trận hiệp phương sai gần suy biến (`condition number > 1e8`) và kích thước tham chiếu `n <= d + 2`.
- Toàn bộ giao diện & báo cáo siêu dữ liệu giữ nguyên nhãn bắt buộc `METADATA-BASED ANALYSIS — NOT REAL AUDIO ANALYSIS`, không dùng khái niệm acoustic similarity giả và `0` Spotify.

---

## 9. Machine Learning Leakage Audit (Workstream B2–B3)

- Thay đổi giá trị cực trị ở phân tập `test` (`999999.0`) **không** làm dịch chuyển vector `train` sau `prepare_scaled_similarity_pool(..., reference_split="train")`: chứng minh `StandardScaler` / `SimpleImputer` và `PCA` chỉ khớp trên `train`.
- Chú thích rõ trong biểu đồ và tài liệu rằng PCA 2D chỉ là phép chiếu trực quan tuyến tính, không phải đánh giá chất lượng phân loại hay phân cụm.

---

## 10. Listener Analytics Validation (Workstream C1–C4)

- **Phát hiện & sửa lỗ hổng Consent Validation (`schemas.py`):** Trước đây `consent_given.fillna(False).astype(bool)` chuyển nhầm chuỗi `"False"`, `"0"`, `"no"` thành `True` (`valid=True` sai). Sau sửa bằng `_coerce_strict_consent_bool()`, cả 3 chuỗi đều bị từ chối (`valid=False`).
- Giới hạn `average_listening_duration > 1440` bị từ chối, dữ liệu thiếu trường tùy chọn được phép, trùng lặp `(anonymous_listener_id, survey_date)` bị chặn.
- Xác nhận nhóm A–E giữ nguyên trạng thái chặn **`INSUFFICIENT REAL LISTENER DATA`** / **`INSUFFICIENT DATA`** khi `0` bản ghi thật; thêm ghi chú tường minh tại Trang 12 và tài liệu rằng ngưỡng Change Point $|Z| \ge 1.8$ là **ngưỡng heuristic khám phá**, không thay thế kiểm định ý nghĩa thống kê.

---

## 11. Research Report Generator Audit (Workstream D1–D5)

- Thực thi đủ `7` loại báo cáo (`dataset_overview`, `descriptive_stats`, `correlation_analysis`, `hypothesis_testing`, `music_similarity`, `listener_trends`, `comprehensive`) ra `5` định dạng.
- **Phát hiện & sửa lỗi nhất quán đa định dạng:** Trước sửa lỗi, bản xuất **HTML** hoàn toàn bỏ sót bảng số liệu `result_table` và trang PDF cắt cột thứ 7 (`cv_pct`). Sau sửa lỗi, cả `Markdown`, `HTML` (`<table class="ms-table">`), `PDF` (đủ `7/7` cột cho `descriptive_stats`), `CSV` và `JSON` đều đồng bộ `sample_size`, số liệu và nhãn cảnh báo `SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS` / `REAL AUDIO RESEARCH: BLOCKED — AWAITING OFFICIAL DATA ACCESS`.

---

## 12. PDF Visual and Structural QA (Workstream E1–E4)

- Kiểm tra cấu trúc thô của `5` PDF đại diện: header `%PDF-1.4`, kết thúc `%%EOF`, `5` trang hợp lệ, `4` đối tượng `/Font`, nhúng `/Subtype /Image`, và > 240 Flate streams giải nén sạch.
- **Phát hiện & sửa 3 lỗi PDF nghiêm trọng qua kiểm tra hình ảnh Chrome PDFium:**
  1. Tiêu đề trang (`MusicScope AI — TRANG BÌA & MỤC LỤC`, `BẢNG SỐ LIỆU KÈM THEO`, ...) bị mất ngoài khung trang 1–4 do thiếu `transform=ax.transAxes` ở `research_report_generator.py` -> đã sửa và chụp xác minh trên [after_desc_p1.png](file:///C:/Users/Admin/.gemini/antigravity/brain/8ba2abcb-3c62-44d6-8bd1-1f4c2c8d1fe5/scratch/phase8_audit/after_fix/after_desc_p1.png).
  2. Bảng PDF cắt bỏ cột thứ 7 (`cv_pct`) -> nâng lên tối đa `8` cột bằng `DejaVu Sans Mono` căn lề thẳng hàng ([after_desc_p4.png](file:///C:/Users/Admin/.gemini/antigravity/brain/8ba2abcb-3c62-44d6-8bd1-1f4c2c8d1fe5/scratch/phase8_audit/after_fix/after_desc_p4.png)).
  3. Thiếu metadata `/Title`, `/Author`, `/Subject` trong `pdf.infodict()` -> đã bổ sung (`AFTER_FIX_PDF_HAS_TITLE: True`).
- Tiếng Việt có dấu hiển thị chuẩn, không mojibake; trang biểu đồ (`Page 5`) hiển thị sắc nét không tràn khung ([after_desc_p5.png](file:///C:/Users/Admin/.gemini/antigravity/brain/8ba2abcb-3c62-44d6-8bd1-1f4c2c8d1fe5/scratch/phase8_audit/after_fix/after_desc_p5.png)). Lưu ý thẩm mỹ nhỏ còn lại: tên biến dài ở cột đầu bảng monospace như `spectral_centroid_mean` hiển thị gọn `spectral_ce` ở `col_w=11` để vừa khít lề dọc A4 (dữ liệu đầy đủ không rút gọn nằm trọn trong CSV và HTML).

---

## 13. Provenance and Integrity (Workstream F)

Toàn bộ `9` tệp dữ liệu gốc và bằng chứng lịch sử **không thay đổi một byte nào** (đối chiếu SHA-256 trực tiếp):
- Commit gốc MTG-Jamendo giữ nguyên: `cafd8e20c265ed84f1e61f1c875327971f43a62f` (`55.609` tracks, `55.701` license entries, `36.728` eligible licenses, `36.664` intersecting eligible tracks, `349` Pilot candidates: `211/61/77`, archive SHA-256 kỳ vọng `05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a`).
- `data/metadata/metadata_catalog.parquet`: `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de`
- `data/synthetic/synthetic_audio_features.parquet`: `aae1180fb0e6439e39aa710adfcd29a31f792015bd969755001e7f8afbe6ce2e`
- `data/splits/split_audit.json`: `b39a635146dcc88a41471af22a14222581fe531e7c859d099b973d62040403ad`
- `data/manifests/audio_licenses.csv`: `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d`
- `data/manifests/pilot_candidates_proposed.csv`: `6510e528c8bcff4b4c64dac6dfcfcb50af9a56e5a0f5f5a01d26c3580d74de7d`
- `reports/archive_readiness_audit.json`: `2d4d40abba114aa0ccad418921e9688ef9ba046a67e874bdc5c65a95f938b4ed`

---

## 14. Privacy and Security (Workstream G)

- Máy quét `check_no_pii_or_spotify_leak()` phát hiện thành công cả cột cấm, email, SĐT định dạng Việt Nam và cột `spotify_*`.
- Cơ chế xóa theo `anonymous_listener_id` xóa đúng bản ghi mô phỏng trong bộ nhớ không chạm metadata MTG-Jamendo; `0` secrets hay PII trong báo cáo JSON/MD/HTML/CSV/PDF.

---

## 15. Linux Deployment Validation (Workstream H)

- **Trạng thái thực thi:** **`LINUX VALIDATION NOT EXECUTED`**.
- **Nguyên nhân:** Kiểm tra môi trường máy chủ cho thấy Windows Subsystem for Linux (`wsl`) chưa cài đặt và `docker` không tồn tại trên hệ thống (`48.5 GB` trống trên ổ D:); theo quy tắc kiểm toán không tự ý cài đặt hệ điều hành hay công cụ lớn.
- **Kiểm tra tĩnh tương thích đa nền tảng:**
  - `packages.txt` dùng đúng kết thúc dòng `LF` (`libsndfile1`, `ffmpeg`).
  - `requirements.txt` khai báo đủ `17` dòng giới hạn phiên bản tương thích Python Linux `3.11`/`3.12`.
  - Quét toàn bộ `app.py`, `src/`, `dashboard/`, `pages/` cho kết quả **`0` đường dẫn ổ đĩa Windows hardcode (`C:\`/`D:\`)**.

---

## 16. Reproducibility Results (Workstream I)

Kiểm tra chạy lặp 2 lần độc lập trên `5` thí nghiệm với seed/dữ liệu cố định:
1. `Descriptive Statistics (55.609 tracks)`: Trùng khớp tuyệt đối (`max_abs_diff = 0.0`).
2. `Confidence Intervals Bootstrap (seed=42)`: Trùng khớp tuyệt đối (`exact_equal = True`).
3. `Hypothesis Testing (Independent t-test)`: Trùng khớp tuyệt đối (`exact_equal = True`).
4. `Music Similarity Cosine (55.609 tracks)`: Trùng khớp tuyệt đối (`exact_equal = True`).
5. `Research Report Generation (descriptive_stats, seed=42)`: Bảng `table_df` và các mục nội dung 3..12 khớp tuyệt đối; chỉ khác `execution_timestamp_utc` theo thời gian thực giữa hai lần chạy (gây khác biệt byte hợp lệ trên tệp PDF/HTML).

---

## 17. Accessibility Results (Workstream J)

- Kiểm tra DOM & bàn phím bằng Chrome Headless CDP trên `home`, `04`, `13`, `14`:
  - `unlabeledBtns = 0`, `missingAltImgs = 0`, `[role="status"]`/`[role="alert"]` hiện diện (`3–5`/trang), mỗi trang giữ đúng `1` thẻ `<h1>`, phím `Tab` chuyển tiêu điểm tuần tự từ `"Skip to main content"` sang các mục điều hướng thanh bên.
  - Sửa bỏ nhảy cấp tiêu đề `H1 -> H3` ở `app.py` và `H1 -> H4` ở `pages/13_Music_Similarity.py` về chuẩn `H1 -> H2`.
  - **Giới hạn ghi nhận trung thực:** Còn `2` phần tử input nội bộ của widget Streamlit ở `pages/13` không mang `<label for>` trực tiếp, và **chưa kiểm thử bằng trình đọc màn hình thực tế (NVDA/JAWS)** nên không tuyên bố đạt WCAG chỉ từ kiểm tra HTML/CSS.

---

## 18. Regression Testing

- `.\.venv\Scripts\python.exe -m compileall -q app.py src dashboard pages tests` -> Exit `0`.
- `.\.venv\Scripts\python.exe -m pip check` -> `No broken requirements found.` (Exit `0`).
- `.\.venv\Scripts\python.exe -m pytest -vv` (chạy sau sửa lỗi cuối cùng) -> **`103 passed in 68.03s (0:01:08)`**, **`0 failed`**, **`0 skipped`** (bao gồm `96` bài test Phase 1–7 và `7` bài kiểm toán độc lập mới trong `tests/validation/`).

---

## 19. Defects Found

1. **[Critical — Statistical]** `run_hypothesis_test("paired_t")` lọc `NaN`/`Inf` riêng rẽ từng mảng trước khi kiểm tra độ dài bằng nhau, gây lệch chỉ số ghép cặp khi thiếu dữ liệu ở vị trí khác nhau (`df=3` thay vì `df=2`).
2. **[Medium — Statistical]** `run_hypothesis_test("independent_t")` trả về `NaN` khi cả hai nhóm đều có phương sai `0`.
3. **[Medium — Privacy/Consent]** `validate_survey_dataframe()` dùng `.astype(bool)` trên cột `consent_given`, khiến chuỗi `"False"`, `"0"`, `"no"` vượt qua kiểm định như `True`.
4. **[Medium — Cross-Format Report]** Xuất HTML trong `generate_research_report()` bỏ sót bảng `result_table`.
5. **[High — PDF Rendering & Completeness]** `_build_pdf_bytes()` thiếu `transform=ax.transAxes` ở tiêu đề trang (khiến tiêu đề rơi ra ngoài khung ở các trang 1–4), cắt bỏ cột thứ 7 (`cv_pct`) trong bảng PDF, và thiếu `pdf.infodict()` metadata.
6. **[Low — Accessibility & Method Clarity]** `app.py` và `pages/13` bỏ qua cấp tiêu đề `H2`; trang `12` chưa ghi rõ ngay dưới bảng rằng ngưỡng $|Z| \ge 1.8$ là heuristic.

---

## 20. Fixes Applied

- [`src/services/advanced_statistics.py`](../src/services/advanced_statistics.py): Sửa căn chỉnh cặp đồng bộ (`np.isfinite(s1) & np.isfinite(s2)`) và rào chắn sai số bằng 0 cho `paired_t` & `independent_t`; ghi nhận `partial_note` đa cộng tuyến trong Partial Correlation.
- [`src/listener_analytics/schemas.py`](../src/listener_analytics/schemas.py): Bổ sung `_coerce_strict_consent_bool()` từ chối `"False"`, `"0"`, `"no"`, `""`, `NaN`.
- [`src/services/research_report_generator.py`](../src/services/research_report_generator.py): Sửa `transform=ax.transAxes` cho tiêu đề trang PDF, giữ tối đa 8 cột với `DejaVu Sans Mono`, bổ sung `pdf.infodict()`, và nhúng đầy đủ `<table class="ms-table">` vào HTML.
- [`app.py`](../app.py), [`pages/13_Music_Similarity.py`](../pages/13_Music_Similarity.py), [`pages/12_Listener_Trends.py`](../pages/12_Listener_Trends.py), [`docs/LISTENER_TRENDS_METHODOLOGY.md`](../docs/LISTENER_TRENDS_METHODOLOGY.md): Chuẩn hóa bậc `H2` và chú thích tường minh heuristic $|Z| \ge 1.8$.

---

## 21. Remaining Limitations

1. **Audio Pilot thật (`raw_30s_audio-10.tar`):** Vẫn ở trạng thái **`AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS`** (`0/349` tệp giải mã, `models/trained/` trống); mọi kết quả 65 đặc trưng và ML đều trên dữ liệu mô phỏng cô lập.
2. **Dữ liệu người nghe thật:** `0` bản ghi khảo sát, `0` phiên nghe (`INSUFFICIENT REAL LISTENER DATA`).
3. **Linux container:** **`LINUX VALIDATION NOT EXECUTED`** (thiếu WSL/Docker trên máy kiểm toán).
4. **Trình đọc màn hình thực tế & tên cột dài trong PDF:** Chưa có trình đọc NVDA/JAWS thực tế; cột nhãn dài trong bảng PDF 7 cột rút gọn ký tự (`col_w=11`) để bảo toàn lề A4 (bản đầy đủ có trong CSV/HTML).

---

## 22. Modified and Added Files (Phase 8 Audit Scope)

- **Đã thêm (`4` tệp kiểm toán Phase 8):** [`tests/validation/test_statistical_independent_validation.py`](../tests/validation/test_statistical_independent_validation.py), [`tests/validation/test_similarity_and_analytics_validation.py`](../tests/validation/test_similarity_and_analytics_validation.py), [`reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md`](PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.md), [`reports/PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json`](PHASE8_INDEPENDENT_SCIENTIFIC_VALIDATION_AUDIT.json).
- **Đã sửa tối thiểu trong Phase 8 (`7` tệp):** `src/services/advanced_statistics.py`, `src/listener_analytics/schemas.py`, `src/services/research_report_generator.py`, `app.py`, `pages/13_Music_Similarity.py`, `pages/12_Listener_Trends.py`, `docs/LISTENER_TRENDS_METHODOLOGY.md`. *(Các thay đổi khác trong working tree thuộc Phase 5, 6, 7 giữ nguyên không xóa.)*

---

## 23. Git Safety

- Repository root: `D:/CSA/MusicScope AI`; nhánh: `main`; `HEAD`: `c07a1d5fa40ed706fe791125a492735f943be88f`; staged: `0`.
- Không `commit`, không `push`, không `deploy`, không `merge`, không `rebase`, không `reset`, không `clean`, không `stash`, không xóa tệp hay thay đổi bằng chứng Phase 2; `git diff --check` đạt sạch; không còn tiến trình Chrome/Streamlit chạy nền.

---

## 24. Final Classification

- **Phân loại Kiểm toán Phase 8:** **`B — CONDITIONALLY VERIFIED`**
- **Trạng thái Cuối cùng:** **`PHASE8_COMPLETE — AWAITING OWNER REVIEW`**
