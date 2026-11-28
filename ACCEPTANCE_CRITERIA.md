# MusicScope AI — Tiêu chí Nghiệm thu (Acceptance Criteria)

**Mã tài liệu:** MSAI-AC-001  
**Phiên bản:** 2.0 (Phase 1 Baseline — Tiếng Việt)  
**Ngày cập nhật:** 2026-11-28  
**Trạng thái:** `PROPOSED` (Bộ tiêu chí áp dụng cho toàn bộ vòng đời dự án)

---

## 1. Nguyên tắc nghiệm thu chung `[PROPOSED]`

1. Mọi tiêu chí chỉ được đánh dấu `Đạt (PASS)` khi có bằng chứng kiểm chứng trực tiếp (log chạy thực tế, kết quả `pytest`, file manifest, artifact có mã hash).
2. Mọi nhận định phải gắn đúng nhãn trạng thái `VERIFIED`, `PROPOSED` hoặc `NOT VERIFIED`; tuyệt đối không trình bày mục tiêu dự kiến như kết quả đã đo.
3. Thống kê từ trang chủ MTG-Jamendo không thay thế cho kết quả kiểm toán cục bộ sau khi tải dữ liệu.
4. Một kết quả mô hình yếu nhưng trung thực, không leakage và tái lập được vẫn đạt yêu cầu khoa học; ngược lại, điểm số cao nhưng có leakage hoặc thiếu nguồn gốc bị coi là `KHÔNG ĐẠT (FAIL)`.

---

## 2. Tiêu chí nghiệm thu từng Module (11 Modules) `[PROPOSED]`

| Mã | Module | Thư mục | Tiêu chí nghiệm thu cụ thể | Bằng chứng kiểm chứng |
|---|---|---|---|---|
| **MOD-01** | Data ingestion | `src/ingestion/` | Đọc đúng TSV biến thiên cột tag, resolve được symlink/tệp thay thế trên Windows, parse 100% khối `audio_licenses.txt`, kiểm tra SHA-256 tar/track | Unit test parser + `manifests/audio_licenses.csv` & `exclusions.csv` |
| **MOD-02** | Audio processing | `src/audio/` | Giải mã an toàn MP3/WAV/FLAC/OGG về mono `22050 Hz`, trích đoạn 30s trung tâm xác định, bắt lỗi file hỏng/0s/quá dung lượng, xóa sạch bytes upload tạm | Unit test với audio tổng hợp, file rỗng, file lỗi định dạng |
| **MOD-03** | Feature extraction | `src/features/` | Xuất đúng 61 đặc trưng số `librosa_v1_61f` không NaN/Inf trên audio hợp lệ, lưu Nhánh A khớp 1-1 `track_id` với Nhánh B, không có nhãn Spotify | Schema test + assertion không NaN/Inf + kiểm tra `feature_config_id` |
| **MOD-04** | Data validation | `src/validation/` | Kiểm tra duy nhất `track_id`, kiểu dữ liệu, phạm vi giá trị, chặn tuyệt đối `forbidden_model_inputs` và dừng ngay nếu phát hiện trùng `artist_id`/`sha256` xuyên split | `split_audit.json` + bộ test `tests/leakage/` pass 100% |
| **MOD-05** | Exploratory Data Analysis | `src/eda/` | Tính đủ thống kê mô tả, thiếu/ngoại lai, tương quan Pearson & Spearman kèm hiệu chỉnh Benjamini–Hochberg, giữ nguyên bản copy đặc trưng thô | Notebook/script chạy thành công + bảng thống kê `reports/` |
| **MOD-06** | Clustering | `src/clustering/` | Chuẩn hóa `StandardScaler` không dùng nhãn genre lúc fit, khảo sát $K \in [2,10]$, tính Inertia (Elbow), Silhouette, Davies–Bouldin và hồ sơ genre hậu kiểm | Biểu đồ Elbow/Silhouette + bảng thành phần genre từng cụm |
| **MOD-07** | Dimensionality reduction | `src/dimensionality/` | Fit `StandardScaler` + `PCA` chỉ trên `train`/analysis, xuất Scree plot, cumulative variance, 2D projection, loadings và bảng **so sánh trước vs sau PCA** | Báo cáo so sánh metric trước/sau PCA + test chống fit trên `test` |
| **MOD-08** | Classification | `src/modeling/` | Xây từ điển nhãn chỉ trên `train`, multi-hot encoding chuẩn, huấn luyện `DummyPriorBaseline` + ≥2 mô hình (`LogisticRegression`, `RandomForest`, ± `LinearSVC`), chọn ngưỡng chỉ trên `validation` | `models/artifacts/*.joblib` + `experiment.json` |
| **MOD-09** | Model evaluation | `src/evaluation/` | Xuất đủ **Micro F1, Macro F1, Precision, Recall, Hamming Loss, Subset Accuracy** + chỉ số từng nhãn trên `val` và `test` (chỉ chạy `test` 1 lần sau đóng băng) | `reports/metrics/*.json` & `.csv` có provenance & timestamp |
| **MOD-10** | Visualization | `src/visualization/` | Tạo được biểu đồ Plotly/Matplotlib có tiêu đề, nhãn trục, đơn vị, chú giải rõ ràng từ dữ liệu thật (không hardcode số) | Smoke test các hàm dựng biểu đồ không lỗi |
| **MOD-11** | Streamlit interface | `app/` | Khởi chạy sạch từ câu lệnh chuẩn, tải tất cả các trang không lỗi, hiển thị nguồn/giấy phép/giới hạn, hoạt động với audio upload hợp lệ (Phase 3–4) | UI smoke test + kiểm tra hiển thị thông báo bản quyền |

---

## 3. Điều kiện kiểm thử bắt buộc (Testing Conditions) `[PROPOSED]`

Trước khi chuyển sang giai đoạn phát hành/báo cáo cuối cùng, bộ `pytest` tại `tests/` phải đáp ứng:
1. **Unit tests (`tests/unit/`):** Bao phủ parser TSV & `audio_licenses.txt`, trích xuất 61 đặc trưng Librosa, multi-hot binarizer, hàm tính 6 nhóm chỉ số đánh giá đa nhãn, xử lý lỗi audio rỗng/hỏng/định dạng lạ.
2. **Integration tests (`tests/integration/`):** Kiểm tra luồng khép kín từ metadata giả lập / Pilot -> Nhánh B -> xử lý audio -> Nhánh A -> `Pipeline` huấn luyện & dự đoán -> tải lại artifact khớp schema.
3. **Leakage tests (`tests/leakage/`):**
   - Khẳng định giao tập `artist_id`, `track_id`, và `audio_checksum_sha256` giữa `train`, `validation`, `test` đều bằng rỗng.
   - Khẳng định `X_features` không chứa bất kỳ cột nào trong `forbidden_model_inputs`.
   - Khẳng định bước chuẩn hóa và PCA trong `Pipeline` chỉ fit trên `train`.
   - Khẳng định việc chọn nhãn và ngưỡng phân loại không truy cập dữ liệu `test`.
4. **Clean-environment check:** Chạy `pytest` trong `.venv` sạch không phụ thuộc biến toàn cục và xác nhận Git staging không chứa file MP3, TAR hay secrets.

---

## 4. Điều kiện hoàn thành từng Phase & Điều kiện hoàn thành dự án

### 4.1 Điều kiện hoàn thành Phase 1 (Hiện tại)
- `[VERIFIED]` Đã kiểm tra thực tế thư mục dự án, Python (`3.14.8`), `pip`, `git`, thư viện, `ffmpeg` (chưa có) và dung lượng ổ đĩa.
- `[VERIFIED]` Đã kiểm tra trực tiếp trang chủ và GitHub `MTG/mtg-jamendo-dataset` (cấu trúc TSV, splits, scripts, `audio_licenses.txt`, điều khoản giấy phép, kênh tải).
- `[PROPOSED]` Đã tạo cấu trúc thư mục 9 nhóm / 11 module, file cấu hình nền tảng và hoàn thiện đồng bộ 5 tài liệu đặc tả (`PROJECT_SPEC.md`, `RESEARCH_PLAN.md`, `DATASET_CARD.md`, `ML_DESIGN.md`, `ACCEPTANCE_CRITERIA.md`) + `docs/ARCHITECTURE.md` + `docs/PHASE2_PLAN.md`.
- `[VERIFIED]` Tuân thủ đầy đủ giới hạn Phase 1: không code ứng dụng hoàn chỉnh, không train model, không bịa số liệu, không tải toàn bộ dataset, không dùng Spotify, không commit/push/deploy.

### 4.2 Điều kiện hoàn thành dự án cuối cùng (v1 Release Definition) `[PROPOSED]`
Dự án **MusicScope AI** chỉ được công nhận hoàn thành khi đồng thời thỏa mãn:
1. Toàn bộ 11 module hoạt động ổn định, không có code trùng lặp hoặc dữ liệu giả.
2. Đã thực hiện đầy đủ trên tập dữ liệu MTG-Jamendo hợp lệ đã kiểm toán bản quyền từng track (Pilot và/hoặc Development set).
3. Báo cáo đầy đủ EDA, tương quan, K-Means (Elbow + Silhouette + phân tích thành phần thể loại hậu kiểm), PCA (kèm so sánh trước/sau giảm chiều), và so sánh ít nhất Baseline + 2 mô hình phân loại đa nhãn với đủ 6 nhóm thước đo.
4. Tất cả `tests/unit`, `tests/integration`, `tests/leakage` đều `PASS` trong môi trường `.venv` sạch.
5. Ứng dụng Streamlit chạy mượt mà, hiển thị đầy đủ thông báo giấy phép MTG-Jamendo và giới hạn nghiên cứu, cho phép tải audio hợp lệ lên để phân tích.

---

## 5. Các điều kiện CẤM chuyển Phase (Phase-Gate Blockers) `[PROPOSED]`

**Dự án KHÔNG ĐƯỢC PHÉP chuyển sang phase tiếp theo (hoặc phát hành) nếu xảy ra bất kỳ điều kiện nào sau đây:**

### 5.1 Điều kiện chặn chuyển từ Phase 1 -> Phase 2
1. Năm tài liệu đặc tả còn mâu thuẫn về cấu trúc Nhánh A/Nhánh B, danh sách metric hoặc quy tắc chống leakage.
2. Chưa ghi nhận các phát hiện kiểm toán thực tế (ví dụ: xung đột `python` Windows Store alias, thiếu `ffmpeg`, lỗi `HTTP 403` từ `cdn.freesound.org` / `zenodo.org`) kèm phương án xử lý ở Phase 2.
3. Chủ dự án chưa xác nhận phạm vi tập Pilot (300–500 tracks), kênh tải hợp lệ được chọn (`gdown` qua GIDs chính thức / tải thủ công trình duyệt) và chính sách với track mang giấy phép `ND` nếu có.

### 5.2 Điều kiện chặn chuyển từ Phase 2 -> Phase 3
1. **Lỗi Artist-Disjoint Split:** Phát hiện bất kỳ `artist_id`, `track_id` hoặc `audio_checksum_sha256` nào xuất hiện đồng thời ở >1 tập trong `split-0` -> **PHẢI DỪNG NGAY VÀ BÁO CÁO**.
2. **Thiếu hoặc mơ hồ giấy phép audio:** Tồn tại bất kỳ track nào trong tập Pilot/Dev không có bản ghi hợp lệ trong `manifests/audio_licenses.csv` hoặc có giấy phép cấm mục đích xử lý dự kiến.
3. **Không thể giải mã audio hoặc không khớp SHA-256:** Tệp MP3 tải về không khớp `sha256_tracks.txt` hoặc không đọc được trên môi trường Windows mục tiêu.
4. **Dữ liệu Spotify xâm nhập:** Phát hiện bất kỳ cột, nhãn hay tệp tham chiếu nào xuất phát từ Spotify.

### 5.3 Điều kiện chặn chuyển từ Phase 3 -> Phase 4 / Release
1. **Phát hiện Data Leakage:** Fit `StandardScaler`, `SimpleImputer`, `PCA`, ngưỡng phân loại hoặc chọn từ điển nhãn trên `validation`/`test`; hoặc đưa ID/đường dẫn/nhãn vào `X_features`.
2. **Thiếu thước đo hoặc bịa số liệu:** Thiếu bất kỳ chỉ số nào trong 6 nhóm metric đa nhãn, thiếu so sánh trước/sau PCA, thiếu kiểm chứng K-Means không dùng nhãn khi fit, hoặc số liệu không có `experiment.json` truy vết.
3. **Vi phạm bảo mật & bản quyền đóng gói:** Đưa audio MP3 thô Jamendo vào Git/deployment artifact, lưu file upload của người dùng trái phép, hoặc ứng dụng tuyên bố dự đoán thể loại là "chân lý tuyệt đối".
4. **Test suite thất bại:** Có bất kỳ test unit, integration hoặc leakage nào ở trạng thái `FAIL` hoặc bị bỏ qua (`skipped`) không lý do.
