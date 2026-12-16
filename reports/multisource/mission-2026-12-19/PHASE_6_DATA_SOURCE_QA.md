# MusicScope AI — Phase 6 Data Source & UI Banner QA

**Date:** `2026-12-13`  
**Phase Status:** **`VERIFIED`**  

---

## 1. Data-Source Routing Audit (`get_feature_dataset_for_page` & Pages)

| Surface / Loader | Default Behaviour (`use_synthetic_preview=False`) | Explicit Demo Behaviour (`use_synthetic_preview=True`) | Visible Provenance Banner Verified |
|---|---|---|---|
| [`get_feature_dataset_for_page`](file:///d:/CSA/MusicScope%20AI/src/services/analytics_service.py#L132-L140) | Never loads `synthetic_audio_features.parquet`; returns `is_synth=False` (or `None` when MTG features absent) | Returns `240` synthetic tracks + `is_synth=True` + `"SYNTHETIC DATA — FOR UI/TESTING ONLY"` | Verified via `test_default_real_page_loader_never_returns_synthetic_silently` |
| **Pages `03`–`07`** (`Audio_Features`, `Statistical_Analysis`, `Correlation_Analysis`, `KMeans_Clustering`, `PCA_Analysis`) | Refuses silent synthetic fallback; exports tagged non-synthetic only when real | Calls `render_synthetic_warning_banner()` (`⚠️ WARNING`); export tables prefixed `synthetic_*` | Verified banner CSS `.ms-synth-banner` + `STATUS_TEXT["SYNTHETIC_BANNER"]` |
| **Page `08_Genre_Classification.py`** | Separates MTG real gate vs opt-in synthetic preview; renders Backup Datasets (`gtzan`) component separately | Explicitly prints `"DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA"` + `allow_synthetic=True` | Exports tagged `synthetic_classification_comparison` |
| **Page `09_Model_Evaluation.py`** | Enforces MTG-Jamendo production block (`MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN`); backup GTZAN section clearly tagged `INTERNAL POC` | Displays `render_synthetic_warning_banner()` + `SYNTHETIC_ORIGIN` only in preview simulation | Preserves MTG production block |
| **Page `10_Audio_Analyzer.py`** | Analyzes uploaded ephemeral user audio waveform only | Synthetic 440Hz test tone clearly named `SYNTHETIC_440Hz_test_signal.wav` with explicit `SYNTHETIC` banner | Separation maintained (`TÍN HIỆU KIỂM THỬ TỔNG HỢP (SYNTHETIC)`) |
| **Page `11_Research_FAQ.py`** | Explains strict `240`-row synthetic separation & MTG `BLOCKED` provenance | Renders `render_synthetic_warning_banner()` in separation explainer section | Verified in source |
| **Page `12_Listener_Trends.py`** | Default real listener state honest when absent; no silent synthetic injection | Explicit toggle `"Bật Chế độ Dữ liệu Mô phỏng Người nghe (SYNTHETIC DATA — FOR UI TESTING ONLY)"` + `role="alert"` banner | `SYNTHETIC_LISTENER_ORIGIN` displayed |
| **Page `13_Music_Similarity.py`** | Real MTG metadata numeric features (`metadata_real`) | Opt-in `synthetic_audio` renders `render_synthetic_warning_banner()` + `STATUS_TEXT["SYNTHETIC_ORIGIN"]` | Clear radio selector & origin label |
| **Page `14_Research_Reports.py`** | `synthetic_audio_features_parquet: "NOT_USED"`, `"METADATA-BASED ANALYSIS"` | Appends `"SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS"` + SHA-256 of synthetic parquet | Verified in `research_report_generator.py` |
