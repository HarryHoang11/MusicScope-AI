# GITHUB & STREAMLIT CLOUD DEPLOYMENT MANIFEST — MUSICSCOPE AI

- **Repository:** `HarryHoang11/MusicScope-AI` (`D:\CSA\MusicScope AI`)
- **Branch:** `phase-8-accuracy-reliability`
- **Base Commit (`origin/phase-8-accuracy-reliability`):** `4e1c66786204f49f27eef896fbd51d893068af9c`
- **Local History `HEAD`:** `431b67963add25d0026d11a22feddbe39b4563a5` (`3` commits ahead, `0` blobs >= `25 MiB`, `0` `data/backup/` entries)

---

## 1. Phân loại Toàn bộ 66 Tệp Thay đổi Ban đầu & Tài sản Cục bộ (9 Nhóm)

| # | Phân loại (Category) | Tệp cụ thể | Quyết định phát hành |
|---|---|---|---|
| **1** | **Runtime source** *(19 tệp: 18 M, 1 ??)* | `app.py`, `dashboard/components/{backup_datasets.py,sidebar.py}`, `pages/{02,04,05,06,07,08,09,10,11}_*.py`, `src/classification/gtzan_v2_trainer.py`, `src/config.py`, `src/data/{fma_migration.py,unified_canonical.py}`, `src/services/{analytics_service.py,backup_dataset_service.py}`, `src/validation/phase13_scientific_audit.py` | **STAGE & COMMIT** |
| **2** | **Tests** *(7 tệp: 4 M, 3 ??)* | `tests/integration/{test_phase7_integration.py,test_phase9_acceptance.py}`, `tests/unit/{test_cloud_hardening_phase_b_e.py,test_notebooks.py,test_phase12_migration_and_unified.py,test_phase13_scientific_audit.py,test_synthetic_separation_phase6.py}` | **STAGE & COMMIT** |
| **3** | **Configuration** *(4 tệp: 3 M, 1 ??)* | `.github/workflows/accuracy-regression.yml`, `.gitattributes`, `pyproject.toml`, `requirements.txt` | **STAGE & COMMIT** |
| **4** | **Required deployment metadata** *(3 JSON ??)* | `data/processed/unified/dataset_manifest.json` (`1,333 B`), `migration_quality_report.json` (`5,401 B`), `migration_reconciliation.json` (`9,022 B`) *(UI Page 01/02 & `test_phase12` đọc trực tiếp)* | **STAGE & COMMIT** (`15,756 B`) |
| **5** | **Documentation & Audit Reports** *(25 tệp: 3 M, 22 ??)* | `README.md`, `reports/multisource/mission-2026-12-19/{MISSION_ERROR_REGISTER.md,MISSION_PROGRESS_LOG.md}`, `reports/deployment/*.md` (`5`), `reports/github-recovery/*.md` (`2`), `reports/multisource/mission-2026-12-19/phase-12/*.md` (`7`), `phase-13/*.md` (`8`) | **STAGE & COMMIT** |
| **6** | **Research artifacts** *(2 parquet ??, giữ cục bộ)* | `data/processed/unified/canonical_dataset_v2.parquet` (`2.443 MiB`), `data/processed/unified/unified_split_assignments.parquet` (`0.640 MiB`) *(UI không đọc; `test_phase13` đã tự `pytest.skip` khi vắng)* | **EXCLUDE FROM STAGE** *(giữ nguyên trên ổ `D:`)* |
| **7** | **Local-only assets** *(Được bảo vệ & `.gitignore`)* | `models/experiments/gtzan_v2/` (`35.122 MiB`, gồm `model_bundle.joblib` `35.029 MiB` — `INTERNAL_POC_ONLY`), `dist/MusicScope_AI_Complete.zip` (`1.431 MiB`), `D:\CSA\backups\*`, `refs/backup/pre-repair-9a4d015`, `.venv/`, secondary worktrees | **NEVER COMMIT / PRESERVE** |
| **8** | **Generated artifacts** *(6 M timestamp-only)* | `outputs/exports/{ephemeral_audio_features,synthetic_classification_comparison,synthetic_correlations_fdr,synthetic_descriptive_stats,synthetic_kmeans_assignments,synthetic_per_label_evaluation}_provenance.json` | **RESTORED TO `HEAD`** *(diff chỉ đổi `created_at_utc`)* |
| **9** | **Sensitive or restricted data** *(Tuyệt đối cấm)* | `data/backup/` (`4,111.760 MiB`), `data/raw/` (`76.823 MiB`), `data/interim/`, `data/manifests/{audio_licenses,exclusions,pilot_actual,pilot_candidates_proposed,pilot_missing}.csv` (`22.09 MiB`), `.streamlit/secrets.toml` *(không tồn tại)* | **NEVER COMMIT / NEVER PUSH** |

---

## 2. Danh sách Chính xác `58` Tệp Sẽ Được Stage Cho Commit Phát hành

1. **Runtime Source (`19`):**
   - `app.py`
   - `dashboard/components/backup_datasets.py`
   - `dashboard/components/sidebar.py`
   - `pages/02_Dataset_Explorer.py`
   - `pages/04_Statistical_Analysis.py`
   - `pages/05_Correlation_Analysis.py`
   - `pages/06_KMeans_Clustering.py`
   - `pages/07_PCA_Analysis.py`
   - `pages/08_Genre_Classification.py`
   - `pages/09_Model_Evaluation.py`
   - `pages/10_Audio_Analyzer.py`
   - `pages/11_Research_FAQ.py`
   - `src/classification/gtzan_v2_trainer.py`
   - `src/config.py`
   - `src/data/fma_migration.py`
   - `src/data/unified_canonical.py`
   - `src/services/analytics_service.py`
   - `src/services/backup_dataset_service.py`
   - `src/validation/phase13_scientific_audit.py`
2. **Configuration (`4`):**
   - `.gitattributes`
   - `.github/workflows/accuracy-regression.yml`
   - `pyproject.toml`
   - `requirements.txt`
3. **Tests (`7`):**
   - `tests/integration/test_phase7_integration.py`
   - `tests/integration/test_phase9_acceptance.py`
   - `tests/unit/test_cloud_hardening_phase_b_e.py`
   - `tests/unit/test_notebooks.py`
   - `tests/unit/test_phase12_migration_and_unified.py`
   - `tests/unit/test_phase13_scientific_audit.py`
   - `tests/unit/test_synthetic_separation_phase6.py`
4. **Required Deployment Metadata (`3`):**
   - `data/processed/unified/dataset_manifest.json`
   - `data/processed/unified/migration_quality_report.json`
   - `data/processed/unified/migration_reconciliation.json`
5. **Documentation & Reports (`25`):**
   - `README.md`
   - `reports/deployment/CLOUD_COMPATIBILITY_REPORT.md`
   - `reports/deployment/GITHUB_DEPLOYMENT_MANIFEST.md`
   - `reports/deployment/OVERNIGHT_EXECUTION_REPORT.md`
   - `reports/deployment/STREAMLIT_CLOUD_DEPLOYMENT_AUDIT.md`
   - `reports/deployment/STREAMLIT_CLOUD_DEPLOYMENT_PLAN.md`
   - `reports/github-recovery/GITHUB_HISTORY_REPAIR_REPORT.md`
   - `reports/github-recovery/PHASE_H_POST_REPAIR_REPORT.md`
   - `reports/multisource/mission-2026-12-19/MISSION_ERROR_REGISTER.md`
   - `reports/multisource/mission-2026-12-19/MISSION_PROGRESS_LOG.md`
   - `reports/multisource/mission-2026-12-19/phase-12/PHASE_12_AUDIO_INTEGRATION_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-12/PHASE_12_DATA_QUALITY_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-12/PHASE_12_FINAL_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-12/PHASE_12_FMA_MIGRATION_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-12/PHASE_12_GITHUB_STORAGE_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-12/PHASE_12_MODEL_EXPANSION_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-12/PHASE_12_TEST_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_AUDIO_ACQUISITION_PLAN.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_DUPLICATE_AUDIT.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_FINAL_REPORT.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_FMA_FEATURE_AUDIT.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_LICENSE_PROVENANCE_AUDIT.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_MODEL_READINESS.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_SPLIT_INTEGRITY.md`
   - `reports/multisource/mission-2026-12-19/phase-13/PHASE_13_UNIFIED_DATA_AUDIT.md`

---

## 3. Tài sản Sẵn có trên `HEAD` (`431b679`) Đảm bảo Runtime & Quy mô Cloud

- **Nhóm runtime cốt lõi (`Group A`):** `app.py`, `pages/`, `dashboard/`, `src/`, `configs/`, `docs/`, `.streamlit/`, `.devcontainer/`, `data/metadata/metadata_catalog.parquet` (`2.728 MiB`), `data/synthetic/synthetic_audio_features.parquet` (`0.176 MiB`), `outputs/tables/verified_license_distribution.csv`, `reports/archive_readiness_audit.json`, `data/manifests/*.json`, `data/processed/migration/*/migration_manifest.json`, `data/processed/splits/gtzan_v2/`.
- **Giới hạn kích thước GitHub:** `0` tệp trong commit mới vượt `1 MiB`; tệp lớn nhất trong lịch sử nhánh `HEAD` là `precomputed_features.parquet` (`20.703 MiB`, đã tracked từ trước, nhỏ hơn ngưỡng cảnh báo `50 MiB` và chặn `100 MiB`); tổng dung lượng checkout đầy đủ trên Cloud không quá `~64 MiB` (trước khi loại trừ hai parquet `unified/` là `66.813 MiB`, không có hai parquet này là **`~63.73 MiB`**).
