# BÁO CÁO KIỂM TOÁN PHASE 8.3 — DEV CONTAINER, PYTHON COMPATIBILITY & STREAMLIT SECURITY AUDIT

- **Dự án:** MusicScope AI (`D:\CSA\MusicScope AI`)
- **Repository:** `https://github.com/HarryHoang11/MusicScope-AI.git`
- **Nhánh / HEAD cục bộ:** `main` / `c07a1d5fa40ed706fe791125a492735f943be88f`
- **`origin/main` (via `git ls-remote` & object cục bộ):** `8211f8f7f4619f3440f94b7920f3f9f2e16ca90f`
- **Ngày kiểm toán (UTC):** `2026-11-28`
- **Phân loại Kiểm toán:** **`B — CONDITIONALLY VERIFIED`** *(Trung thực: `PYTHON_312_RUNTIME_NOT_EXECUTED` & `LINUX VALIDATION NOT EXECUTED`)*
- **Trạng thái Cuối cùng:** **`PHASE8_3_COMPLETE — AWAITING OWNER REVIEW`**

---

## 1. Executive Summary

Phase 8.3 thực hiện kiểm toán chuyên sâu về cấu hình Dev Container (`8211f8f7:.devcontainer/devcontainer.json`), tính tương thích Python 3.11 so với Python 3.12, tính nhất quán hệ phụ thuộc (`requirements.txt`, `requirements-lock.txt`, `pyproject.toml`, `packages.txt`), an ninh ứng dụng Streamlit, khả năng vận hành Linux và tính toàn vẹn Git/Phase 2.

Kết quả phát hiện **1 lỗ hổng crash truy vấn người dùng thực tế** (`ArrowInvalid Invalid regular expression` trong `filter_metadata_catalog()` khi nhập ký tự `[Demo`), **1 lỗ hổng phòng thủ chiều sâu XSS** tiềm ẩn ở `render_kpi_card()`, **thiếu giới hạn `[server].maxUploadSize = 50` ở tầng Tornado HTTP** trong `.streamlit/config.toml`, và **4 bất cập trong `.devcontainer/devcontainer.json` trên `origin/main` (`8211f8f7`)** (Python 3.11 vs 3.12, vô hiệu hóa `--server.enableCORS false --server.enableXsrfProtection false` toàn cục, dùng `;` che lỗi sau `apt upgrade -y`, và cài thừa `streamlit`).

Các lỗi trong mã nguồn và cấu hình cục bộ đã được vá tối thiểu, bổ sung bộ kiểm thử [`tests/validation/test_platform_security_phase8_3.py`](../tests/validation/test_platform_security_phase8_3.py), và xác minh lại toàn bộ bằng **`117 passed`** (`0 failed`, `0 skipped`). Tệp `.devcontainer/devcontainer.json` **không** được tạo cục bộ để tránh xung đột untracked khi `git merge --ff-only origin/main` sau này; bản vá khuyến nghị được cung cấp sẵn cho chủ dự án ở Mục 2 & Mục 9.

---

## 2. Workstream A — Dev Container Audit (`8211f8f7:.devcontainer/devcontainer.json`)

Do `HAS_LOCAL_DEVCONTAINER = False` trên working tree cục bộ (`HEAD = c07a1d5fa40ed706fe791125a492735f943be88f`), tệp `.devcontainer/devcontainer.json` được đọc nguyên văn 33 dòng từ commit remote `8211f8f7`:

1. **[HIGH — Python Version Mismatch]:** Dòng 4 khai báo `"image": "mcr.microsoft.com/devcontainers/python:1-3.11-bookworm"` (Python 3.11), không đồng nhất với khuyến nghị **Python 3.12** trong [`README.md`](../README.md#L100) và `docs/DEVELOPER_GUIDE.md` cho Streamlit Community Cloud (`pyproject.toml` hỗ trợ `>=3.11,<3.15`).
2. **[HIGH — Insecure Streamlit Runtime Flags]:** Dòng 22 chạy `"streamlit run app.py --server.enableCORS false --server.enableXsrfProtection false"`. Việc tắt đồng thời cả CORS lẫn **XSRF Protection** vô hiệu hóa cơ chế chống CSRF mặc định cho các tác vụ thay đổi trạng thái (tải tệp âm thanh ở Trang 10, nhập/xóa bản ghi khảo sát ẩn danh tạm thời ở Trang 12). Không được mang các cờ này sang triển khai công khai/Cloud.
3. **[MEDIUM — Shell Error Masking & Reproducibility]:** Dòng 20 dùng `updateContentCommand` nối lệnh bằng dấu `;` thay vì `&&` (`sudo apt update && sudo apt upgrade -y && ...; pip3 install ...; echo '✅ ...'`), khiến nếu bước cài `apt`/`pip3` lỗi thì container vẫn báo thành công; đồng thời chạy `sudo apt upgrade -y` làm chậm và giảm tính tái lập, cài thừa `pip3 install --user streamlit` ngoài `requirements.txt`, và thiếu `--no-cache-dir`.
4. **[An toàn Git]:** Không tạo `.devcontainer/devcontainer.json` trong local working tree trước khi hợp nhất `origin/main`, nhằm tránh lỗi xung đột ghi đè tệp untracked khi `git merge --ff-only origin/main`.

### Bản vá Khuyến nghị cho `.devcontainer/devcontainer.json` (Áp dụng sau khi Fast-Forward `origin/main`)

```json
{
  "name": "MusicScope AI (Python 3.12)",
  "image": "mcr.microsoft.com/devcontainers/python:1-3.12-bookworm",
  "customizations": {
    "codespaces": {
      "openFiles": ["README.md", "app.py"]
    },
    "vscode": {
      "settings": {},
      "extensions": ["ms-python.python", "ms-python.vscode-pylance"]
    }
  },
  "postCreateCommand": "sudo apt-get update && sudo xargs apt-get install -y --no-install-recommends < packages.txt && pip3 install --user --no-cache-dir -r requirements.txt && echo '✅ Dev Container setup completed'",
  "postAttachCommand": {
    "server": "streamlit run app.py --server.port 8501"
  },
  "portsAttributes": {
    "8501": {
      "label": "Application",
      "onAutoForward": "openPreview"
    }
  },
  "forwardPorts": [8501]
}
```

---

## 3. Workstream B — Python 3.11 vs Python 3.12 & Host 3.14.8 Compatibility

- **Runtime thực tế trên máy chủ Windows:** Chỉ có `Python 3.14.8` (`py -0p` -> `-V:3.14[-64]`). Không có Python 3.12 hoặc Docker/WSL trên máy kiểm toán -> Trạng thái bắt buộc: **`PYTHON_312_RUNTIME_NOT_EXECUTED`**.
- **Kết quả kiểm toán tĩnh toàn bộ AST (`app.py`, `src/`, `dashboard/`, `pages/`, `scripts/`, `tests/`):**
  - `requires-python = ">=3.11,<3.15"` trong [`pyproject.toml`](../pyproject.toml#L10) bao phủ hoàn toàn cả Python 3.11 và 3.12.
  - **`0`** module bị xóa ở Python 3.12 (`distutils`, `imp`, `asynchat`, `asyncore`, `smtpd`).
  - **`0`** module audio/stdlib bị deprecated ở 3.12 và gỡ ở 3.13 (`aifc`, `audioop`, `sndhdr`, `sunau`, `cgi`, `imghdr`, `crypt`, v.v.) — toàn bộ giải mã audio dùng `soundfile` + `librosa`.
  - **`0`** bí danh `unittest` cũ bị xóa ở 3.12 (`assertEquals`, `assertRaisesRegexp`, v.v.).
  - **`0`** cú pháp chỉ có từ Python 3.12 trở lên (như PEP 695 `TypeAlias`/`type_params`), nên mã nguồn tương thích cú pháp cho cả 3.11 và 3.12.
  - **`0`** lệnh `open()` dạng văn bản thiếu `encoding="utf-8"`.
  - Xử lý chuỗi thời gian chuẩn UTC dùng `datetime.now(timezone.utc)` (tương thích 3.11/3.12/3.14).
  - Kiểm tra kiểu cột Pandas tại [`src/listener_analytics/privacy.py`](../src/listener_analytics/privacy.py#L71) hỗ trợ cả Pandas 2.x (`object`, `"string"`) lẫn Pandas 3.x (`"str"`).

---

## 4. Workstream C — Dependency & Package Consistency Audit

- **[`requirements.txt`](../requirements.txt) (`17` dòng / `15` thư viện runtime):** Trùng khớp **100%** với mảng `dependencies` trong [`pyproject.toml`](../pyproject.toml#L11-L27). Toàn bộ `14` gói ngoài stdlib import bằng AST trong runtime cộng thêm `pyarrow` cho Parquet đều đã khai báo đầy đủ.
- **Thư viện chỉ dùng cho kiểm thử (`tests/`):** `pytest` và `nbformat` được khai báo tách bạch tại `[project.optional-dependencies].dev` trong `pyproject.toml`, không làm phình môi trường Cloud runtime.
- **[`requirements-lock.txt`](../requirements-lock.txt) (`104` gói):** Trùng khớp `1:1` (`0` sai khác) với `pip freeze` trong `.venv` cục bộ. Lưu ý kiểm toán: tệp lock chứa ràng buộc đặc thù Windows + Python 3.14 (`colorama==0.4.6`, `wrapt==2.6.0.dev1`, `streamlit==1.67.0`, `pandas==3.1.1`, `numpy==2.5.5`), do đó chỉ dùng để tái lập `.venv` Windows và **không** dùng thay `requirements.txt` trên Linux Python 3.11/3.12.
- **[`packages.txt`](../packages.txt):** Chứa chính xác `libsndfile1` và `ffmpeg` với chuẩn xuống dòng Unix `LF` (`b'libsndfile1\nffmpeg\n'`, `0` ký tự `\r`).
- **`pip check`:** `No broken requirements found.` (`EXIT=0`).

---

## 5. Workstream D — Streamlit Deployment Security Audit

1. **Tải tệp âm thanh (`pages/10_Audio_Analyzer.py` & `src/services/analytics_service.py`):**
   - Kiểm soát phần mở rộng chỉ cho `{".wav", ".mp3", ".flac", ".ogg"}`, từ chối tệp `0` byte và `> 50 MB` (`MAX_UPLOAD_BYTES = 52_428_800`).
   - Lưu tạm bằng `tempfile.NamedTemporaryFile(suffix=ext, delete=False)` (không nối `filename` vào đường dẫn nên miễn nhiễm Path Traversal như `../../evil.exe`), dọn dẹp chắc chắn trong khối `finally`.
2. **Bảo vệ HTML / XSS:**
   - `pages/11_Research_FAQ.py` thoát HTML bằng `html.escape()` cho tiêu đề, URL (`quote=True`) và thẻ giai đoạn.
   - `src/services/research_report_generator.py` thoát tiêu đề/nội dung với `html.escape()`, còn `DataFrame.to_html(index=False, border=0, classes="ms-table")` mặc định bật `escape=True` (đã kiểm chứng thực tế `<script>` / `<img onerror>` bị mã hóa thành `&lt;...&gt;`).
   - **Đã vá ([`dashboard/components/metrics.py`](../dashboard/components/metrics.py)):** Bổ sung `html.escape()` cho `label`, `value`, `subtitle` trước khi truyền vào `unsafe_allow_html=True` của `render_kpi_card()`.
3. **Bảo vệ đầu vào tìm kiếm ([`src/services/analytics_service.py`](../src/services/analytics_service.py#L113-L121)):**
   - **Tái hiện lỗi thực tế trước khi vá:** Nhập `[Demo` vào ô tìm kiếm của Trang 02 gây lỗi `ArrowInvalid: Invalid regular expression: missing ]: [demo` do `.str.contains(q, na=False)` mặc định bật `regex=True`.
   - **Đã vá:** Chuyển sang `regex=False, na=False` ở cả 3 cột `artist_id`, `artist_name`, `track_title`.
4. **Cấu hình HTTP Streamlit ([`.streamlit/config.toml`](../.streamlit/config.toml)):**
   - **Đã vá:** Thêm mục `[server]` với `enableXsrfProtection = true` và `maxUploadSize = 50` để tầng Tornado từ chối sớm tệp vượt `50 MB` khớp hoàn toàn với lớp dịch vụ Python (thay vì mặc định `200 MB`).
5. **Secrets & Privacy:** Quét toàn bộ workspace cho kết quả `SECRET_SCAN_HITS: []` (`0` khóa API, `0` `.env`, `0` `secrets.toml`, `0` PII, `0` Spotify).

---

## 6. Workstream E & F — Linux Readiness, Fixes & Regression Verification

- **Tính sẵn sàng Linux:** `0` lệnh/thư viện độc quyền Windows trong runtime, `0` đường dẫn ổ đĩa Windows hardcode, `packages.txt` chuẩn `LF`, nhưng **WSL và Docker không cài trên máy kiểm toán** nên giữ nguyên kết luận **`LINUX VALIDATION NOT EXECUTED`**.
- **Tệp sửa đổi tối thiểu trong Phase 8.3 (`3` tệp) + `1` tệp test mới:**
  1. [`src/services/analytics_service.py`](../src/services/analytics_service.py#L116-L118): thêm `regex=False` cho truy vấn tìm kiếm `artist_query`.
  2. [`dashboard/components/metrics.py`](../dashboard/components/metrics.py#L1-L21): thêm `html.escape()` trong `render_kpi_card()`.
  3. [`.streamlit/config.toml`](../.streamlit/config.toml#L15-L17): bổ sung `[server]` (`enableXsrfProtection = true`, `maxUploadSize = 50`).
  4. [`tests/validation/test_platform_security_phase8_3.py`](../tests/validation/test_platform_security_phase8_3.py): thêm `5` bài kiểm thử bảo mật & tương thích.
- **Kết quả chạy kiểm định sau lần sửa cuối:**
  - `.\.venv\Scripts\python.exe -m compileall -q app.py src dashboard pages tests`: Exit `0`.
  - `.\.venv\Scripts\python.exe -m pip check`: `No broken requirements found.` (Exit `0`).
  - `.\.venv\Scripts\python.exe -m pytest -vv`: **`117 passed in 64.50s (0:01:04)`**, **`0 failed`**, **`0 skipped`**.

---

## 7. Phase 2 SHA-256 Invariance & Git Safety Verification

- **`9/9` tệp bằng chứng Phase 2 trùng khớp 100% SHA-256** (giữ nguyên toàn vẹn tuyệt đối):
  - `reports/PHASE2_FINAL_REPORT.md`: `8a4b0c77cacfb55901a161810b91a2649c9e62d7d0db01538f239ab6d4963149`
  - `reports/PHASE2_1_FINAL_REPORT.md`: `107f9675714e91f5a64d57e18c5e8fb591d150ce6818646b9f612241fe0d7594`
  - `reports/PHASE2_2_FINAL_REPORT.md`: `db0a229d71ba2dedba5dd6ff5f28c55308d8e04894115ab365131d2aa42aaada`
  - `data/manifests/audio_licenses.csv`: `72b1780332f6e8f88f3a372837ed7177f79e4a1ef7025a254eb67cb84d27422d`
  - `data/manifests/pilot_candidates_proposed.csv`: `6510e528c8bcff4b4c64dac6dfcfcb50af9a56e5a0f5f5a01d26c3580d74de7d`
  - `data/splits/split_audit.json`: `b39a635146dcc88a41471af22a14222581fe531e7c859d099b973d62040403ad`
  - `data/metadata/metadata_catalog.parquet`: `20ddef1affe91bbf5b2e90f6f6bdce151dc7446c1a12e558a51c2435f55838de`
  - `data/synthetic/synthetic_audio_features.parquet`: `aae1180fb0e6439e39aa710adfcd29a31f792015bd969755001e7f8afbe6ce2e`
  - `reports/archive_readiness_audit.json`: `2d4d40abba114aa0ccad418921e9688ef9ba046a67e874bdc5c65a95f938b4ed`
- **An toàn Git:** Không `add`, không `commit`, không `push`, không `deploy`, không `fetch`/`pull`/`merge`/`rebase`/`reset`; `STAGED_COUNT = 0`; `git diff --check` Exit `0`.

---

## 8. Final Classification & Owner Actions

- **Phân loại Kiểm toán Phase 8.3:** **`B — CONDITIONALLY VERIFIED`**
- **Trạng thái Cuối cùng:** **`PHASE8_3_COMPLETE — AWAITING OWNER REVIEW`**
- **Lý do chưa xếp mức `A — VERIFIED`:** Do máy chủ kiểm toán hiện chỉ có Windows Python `3.14.8` (thiếu Python `3.12` và WSL/Docker), chưa thực thi trực tiếp runtime Python `3.12` / Linux container (`PYTHON_312_RUNTIME_NOT_EXECUTED` & `LINUX VALIDATION NOT EXECUTED`), đồng thời kho âm thanh thật MTG-Jamendo vẫn ở trạng thái `BLOCKED`.
- **Hành động Dành cho Chủ Dự án:**
  1. Quyết định phương án hợp nhất `local main` với `origin/main` (`8211f8f7`) theo báo cáo Phase 8.2.
  2. Sau khi `.devcontainer/devcontainer.json` được đồng bộ về working tree, áp dụng cấu hình Python 3.12 + bảo mật tại Mục 2 (xóa `--server.enableXsrfProtection false`, thay `updateContentCommand` bằng `postCreateCommand` dùng `&&` và `--no-cache-dir`).
  3. Chạy thử thực tế trong container `python:3.12-bookworm` hoặc triển khai Streamlit Community Cloud với tùy chọn **Python 3.12** nếu muốn xác thực nâng hạng mức `A`.
