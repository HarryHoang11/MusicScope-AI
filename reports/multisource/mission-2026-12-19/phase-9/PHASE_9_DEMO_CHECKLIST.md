# MusicScope AI — Live Presentation Demo Checklist (19 December 2026)

**Presentation Scope:** Internal Academic Research & Engineering POC (`PRESENTATION_READY_WITH_LIMITATIONS`)  
**Workspace:** `D:\CSA\MusicScope AI`  

---

## Pre-Flight Browser Verification Reminder
Because automated Chromium inspection hit an external `429` API quota (`ERR-014`), open the local URL in Chrome/Edge once before stepping onto the podium to confirm CSS rendering, font legibility, and Plotly sizing on your projector display.

---

## Step-by-Step Presentation Walkthrough (10 Mandatory Checkpoints)

1. **Start the Streamlit Application (Isolated `.venv`):**
   ```powershell
   cd "D:\CSA\MusicScope AI"
   .venv\Scripts\streamlit.exe run app.py --server.port 8501
   ```
   - Open `http://localhost:8501` and confirm Home (`Trang chủ Điều hành`) loads cleanly with `0` terminal tracebacks.

2. **Show the Real GTZAN Dataset & Limitations (`01 · Overview`):**
   - Navigate to `01_Overview.py` → `"Trạng thái Tập dữ liệu Nghiên cứu Chính & Dự phòng (Dataset Status & Comparison)"`.
   - Highlight that **GTZAN** (`Backup Priority 2`) has verified local WAV audio (`1,000` raw WAVs; `999` decoded cleanly in adapter scan), while clearly noting:
     - `RESEARCH_ONLY_UNCLEAR_COPYRIGHT` / `INTERNAL_POC_ONLY` (not cleared for public redistribution or commercial deployment).
     - Zero upstream `artist_id` (`artist_disjoint_verified = False`, Sturm 2013 caveat).

3. **Show Canonical Migration & 3-Layer Deduplication Results (`01 · Overview` & `03 · Audio Features`):**
   - Point out the Schema v2 reconciliation caption on `01_Overview` / `03_Audio_Features`:
     - `1,012` macOS AppleDouble/sidecar files ignored prior to enumeration.
     - `1,000` WAVs → **`984` clean unique tracks**, **`13` same-genre exact-SHA duplicates rejected**, **`3` quarantined** (`jazz.00054.wav` corrupt SoundFile decode + conflicting byte-identical pair `metal.00058.wav` & `rock.00016.wav`).
     - Stratified track-level splits after Layer-1 deduplication: **`688` train / `148` validation / `148` test** (`0` cross-split SHA duplicates; `6` cross-split Layer-2 acoustic near-duplicate pairs logged transparently without silent deletion).

4. **Show Real Acoustic Feature Extraction (`03 · Audio Features`):**
   - Point to the `REAL DATA — GTZAN — INTERNAL POC ONLY` banner in `"Trạng thái Trích xuất Đặc trưng Audio Thực tế"`.
   - Highlight **`984/984`** extracted (`0` cache extraction failures), `22,050 Hz`, `65` Librosa descriptors + `(64, 128)` `float16` Log-Mel cache, `decoupled_acoustic_only=True`, and quarantined track log displaying `jazz.00054` / `metal.00058` / `rock.00016`.

5. **Show the Retrained `HybridSoftVoting_257d` Model (`08 · Genre Classification`):**
   - Note that MTG-Jamendo production multi-label training remains cleanly blocked (`st.error`).
   - Scroll to GTZAN Backup Benchmark showing **`HybridSoftVoting_257d`** (`hybrid_257d` = `65` Librosa + `192` Log-Mel stats = `257` dims) selected strictly via Validation Macro-F1 (`0.7772`), outperforming `DummyPriorBaseline_65f` (`+0.6689` Acc), `LogisticRegression_65f` (`+0.0743` Acc), and `LinearSVC_Calibrated_65f` (`+0.0878` Acc).

6. **Show Exact Evaluation Metrics, CIs & Confusion Matrix (`09 · Model Evaluation`):**
   - Confirm top red MTG-Jamendo block banner (`MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN`) stays visible — no fabricated MTG scores!
   - Inspect GTZAN `HybridSoftVoting_257d` held-out Test (`n = 148`, `114` correct / `34` misclassified):
     - **Accuracy:** `0.7703` (95% Bootstrap CI `[0.7027, 0.8378]`)
     - **Balanced Accuracy:** `0.7705`
     - **Macro-F1:** `0.7660` (95% Bootstrap CI `[0.6905, 0.8275]`)
     - **Weighted-F1:** `0.7659`
     - **mAP:** `0.8265`
     - **5-Fold Train+Val CV (`n=836`):** Accuracy `0.7740 ± 0.0444`, Macro-F1 `0.7745 ± 0.0445`
   - Show the `10x10` Confusion Matrix and Per-Class F1 chart (`classical 0.9677`, `jazz 0.9655` vs `rock/disco 0.6154`).

7. **Upload a Valid Audio Sample & Demonstrate Live Inference (`10 · Audio Analyzer`):**
   - Upload a local `.wav` sample (e.g., from `data/backup/gtzan/genres/classical/` or `blues/`).
   - Point out TWO clear panels together:
     1) **MTG-Jamendo Production Gate:** `🚫 MÔ HÌNH PHÂN LOẠI CHƯA KHẢ DỤNG` remains explicit.
     2) **Experimental GTZAN v2 Card (`[EXPERIMENTAL / INTERNAL POC ONLY — NOT FOR PRODUCTION]`):** Shows predicted genre, confidence %, Model SHA-256 (`061eaff4...`), and Top-5 class probability table alongside live Waveform / Mel-Spectrogram / MFCC plots and 65 extracted features.

8. **Show the Synthetic Demonstration Area Separately (`08` / `10` / `12 · Listener Trends`):**
   - Optionally toggle `"Chế độ Xem trước Dữ liệu Tổng hợp"` (`08`) or `"Tạo Tệp WAV Sóng hài Kiểm thử (4 giây)"` (`10`) or `"Bật Chế độ Dữ liệu Mô phỏng Người nghe"` (`12`).
   - Show the prominent red/amber `SYNTHETIC DATA / DỮ LIỆU MÔ PHỎNG` banners guaranteeing synthetic figures (`240` synthetic audio rows, mock listener sessions, 440Hz synthetic chord) are never blended into real evaluation or exported unlabeled.

9. **Explain Honestly Why Other Datasets Remain Unavailable (`01 · Overview` & `11 · Research FAQ`):**
   - **MTG-Jamendo (`55,609` meta):** Official audio TAR download returns HTTP 403/404 (`0` local MP3s; `audio_status=BLOCKED`, `trained_model=False`).
   - **FMA Small (`8,000` meta, `5,188` verified CC):** Metadata audited, `fma_small.zip` audio absent locally (`0` MP3s).
   - **MagnaTagATune (`25,863` meta):** Formal Phase 2A disposition **`HOLD`** (`0` MP3s locally).

10. **Conclude Honestly with Model & Scope Limitations (Never Claim Production-Ready):**
    - State clearly that `HybridSoftVoting_257d` is an **internal single-label 10-genre research POC**, NOT a production or commercial model:
      - Unclear GTZAN copyright prevents commercial release or dataset redistribution.
      - Missing upstream `artist_id` and `6` cross-split Layer-2 acoustic near-duplicates mean real-world accuracy on completely unseen artists is expected to be conservatively below `77.03%`.
      - Only `scikit-learn 1.9.1` is installed locally (`xgboost`, `lightgbm`, `torch` absent).
