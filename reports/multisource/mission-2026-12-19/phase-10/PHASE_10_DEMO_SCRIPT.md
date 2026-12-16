# MusicScope AI — Kịch bản Thuyết trình Trực tiếp trước Hội đồng (19 December 2026)

**Thời lượng gợi ý:** `10–12 phút`  
**Khẩu hiệu minh bạch:** *"Thực nghiệm tái lập, truy vết SHA-256 trọn vẹn, không ngụy tạo dữ liệu hay hiệu năng."*  

---

## Chuẩn bị Trước Khi Lên Bục (1 phút)

```powershell
cd "D:\CSA\MusicScope AI"
.venv\Scripts\streamlit.exe run app.py --server.port 8501
```
Mở sẵn `http://localhost:8501` trên Chrome/Edge (toàn màn hình `F11` hoặc tắt bớt bookmark bar) và chọn sẵn 1 tệp `.wav` mẫu từ `data/backup/gtzan/genres/classical/` (ví dụ `classical.00004.wav`) cho bước Live Demo.

---

## Kịch bản 9 Bước theo Presentation Mode trên Home (`app.py`)

### Bước 1 — Introduction (`Home` `/`)
- **Thao tác:** Chỉ vào Hero Banner (`Trang chủ Điều hành`) và sidebar quản trị nguồn dữ liệu.
- **Lời nói mẫu:** *"MusicScope AI là nền tảng phân tích khoa học âm thanh và học máy có kiểm soát nguồn gốc (cryptographic provenance) và chống rò rỉ dữ liệu, thay vì một dashboard minh họa tĩnh thông thường."*

### Bước 2 — Problem (`Home` → mở nhanh Expander **"🎯 Chế độ Thuyết trình Hội đồng — Luồng Demo 9 Bước"**)
- **Thao tác:** Cho hội đồng thấy 3 rào cản cốt lõi trong nghiên cứu âm nhạc số: thiếu dữ liệu audio thật truy cập hợp pháp, nguy cơ rò rỉ đặc trưng/trùng lặp giữa Train–Test, và cần phân biệt minh bạch giữa dữ liệu thật vs mô phỏng UI.

### Bước 3 — Dataset (`01 · Tổng quan` & `11 · Hỏi đáp Nghiên cứu`)
- **Thao tác:** Mở `01 · Tổng quan`, cuộn tới `"Trạng thái Tập dữ liệu Nghiên cứu Chính & Dự phòng"`.
- **Điểm nhấn bắt buộc:**
  - **MTG-Jamendo:** Có `55,609` siêu dữ liệu đã xác minh (`36,728` giấy phép hợp lệ), nhưng kho `.tar` âm thanh chính thức bị `BLOCKED` (`HTTP 403/404`, `0` MP3 cục bộ) → mô hình đa nhãn production khóa nguyên trạng (`models/trained/` trống).
  - **FMA Small (`8,000` meta, `5,188` verified CC)** & **MagnaTagATune (`25,863` meta, `HOLD`)**: Chưa có MP3 cục bộ.
  - **GTZAN (`Backup Priority 2`):** Nguồn có audio `.wav` thật cục bộ → chọn làm thí điểm **nội bộ (`INTERNAL_POC_ONLY`)**, không thương mại, không phân phối lại.

### Bước 4 — Data Pipeline (`01 · Tổng quan` & `03 · Đặc trưng âm thanh`)
- **Thao tác:** Mở `03 · Đặc trưng âm thanh`, chỉ vào bảng `"Nhật ký Lỗi Trích xuất"` và caption Schema v2.
- **Số liệu chuẩn:**
  - Bỏ qua `1,012` tệp rác macOS `._*`/`.DS_Store`.
  - Kiểm định `1,000` WAV → cách ly `jazz.00054.wav` hỏng giải mã (`FAIL_SOUNDFILE_DECODE`) + `2` tệp xung đột nhãn trùng byte-SHA (`metal.00058` / `rock.00016`) + loại `13` bản trùng cùng nhãn → còn **`984` bản ghi sạch duy nhất**.
  - Trích xuất **`984/984`** thành công vào `cache_v2` tách biệt nhãn/split (`65` Librosa + `(64×128)` `float16` Log-Mel).

### Bước 5 — Model (`08 · Phân loại thể loại nhạc`)
- **Thao tác:** Chỉ vào banner chặn MTG ở trên (chứng minh không giả lập), rồi cuộn xuống mục GTZAN thực nghiệm (`REAL DATA — GTZAN — INTERNAL_POC_ONLY`).
- **Điểm nhấn:** Chọn **`HybridSoftVoting_257d`** (`65` Librosa + `192` tóm tắt Log-Mel) hoàn toàn theo **Validation Macro-F1 (`0.7772`)** (tập test `n=148` giữ kín tới bước đánh giá cuối), vượt `DummyPriorBaseline_65f` (`+0.6689` Acc) và `LogisticRegression_65f` (`+0.0743` Acc).

### Bước 6 — Evaluation (`09 · Đánh giá mô hình`)
- **Thao tác:** Chỉ vào 5 KPI 4 chữ số thập phân, khung `Bootstrap 95% CI`, bảng `Per-Class` và `Ma trận Nhầm lẫn 10×10`.
- **Số liệu chuẩn:**
  - **Test (`n=148`):** Accuracy **`0.7703`** (`114/148` đúng, CI `[0.7027, 0.8378]`), Balanced Accuracy **`0.7705`**, Macro-F1 **`0.7660`** (CI `[0.6905, 0.8275]`), Weighted-F1 **`0.7659`**, mAP **`0.8265`**.
  - **5-Fold Train+Val CV (`n=836`, không rò rỉ test):** Accuracy **`0.7740 ± 0.0444`**, Macro-F1 **`0.7745 ± 0.0445`**.
  - Thể loại dễ phân biệt nhất: `classical` (`F1=0.9677`), `jazz` (`F1=0.9655`); dễ nhầm lẫn: `rock`/`disco` (`F1=0.6154`).

### Bước 7 — Live Demo (`10 · Phân tích tệp âm thanh`)
- **Thao tác:** Tải lên tệp `.wav` vừa chọn (`classical.00004.wav`).
- **Điểm nhấn:** Hệ thống vừa giữ nguyên cảnh báo `MÔ HÌNH PHÂN LOẠI CHƯA KHẢ DỤNG` cho MTG-Jamendo production, vừa chạy suy luận tức thời bằng **`HybridSoftVoting_257d` (`[EXPERIMENTAL / INTERNAL POC ONLY]`)**, hiển thị xác suất Top-5, dạng sóng, phổ Log-Mel, MFCC và 65 đặc trưng âm học. *(Tùy chọn mở thêm Trang `12 · Listener Trends` hoặc công tắc tổng hợp để chứng minh badge cảnh báo `SYNTHETIC DATA` tách biệt hoàn toàn.)*

### Bước 8 — Limitations (Nêu thẳng thắn & Chủ động)
1. **Pháp lý:** GTZAN thuộc `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` → giới hạn chặt trong **`INTERNAL_POC_ONLY`**, không đưa vào `models/trained/` hay phân phối thương mại.
2. **Thiếu `artist_id`:** `artist_disjoint_verified = False` (caveat Sturm 2013); vẫn tồn tại `6` cặp cận trùng âm học Layer-2 nằm khác split được công bố minh bạch trong `split_manifest.json`.
3. **Đa nguồn & Production:** MTG-Jamendo (`BLOCKED`), FMA (`0` audio), MagnaTagATune (`HOLD`) chưa có tệp âm thanh cục bộ nên mô hình đa nhãn production chưa huấn luyện.

### Bước 9 — Future Work
- Tích hợp nguồn audio có giấy phép tái phân phối minh bạch kèm `artist_id` (ví dụ khi hoàn tất tải kiểm định FMA hợp lệ theo bản quyền từng track CC).
- Áp dụng Group Split tuyệt đối theo nghệ sĩ kết hợp cụm cận trùng âm học Layer-2 và bổ sung kiểm thử suy luận trên tệp âm thanh đa nguồn ngoài GTZAN.
