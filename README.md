# MusicScope AI — Phase 1: Project Foundation & Research

**Trạng thái hiện tại:** Hoàn tất tài liệu & kiến trúc nền tảng Phase 1 (`2026-11-28`). Chưa tải dữ liệu về máy, chưa trích xuất đặc trưng, chưa huấn luyện mô hình.

## Tài liệu chính (Root)
1. [PROJECT_SPEC.md](file:///d:/CSA/MusicScope%20AI/PROJECT_SPEC.md) — Mục tiêu, phạm vi, yêu cầu chức năng/phi chức năng, kiến trúc, môi trường đã kiểm tra.
2. [RESEARCH_PLAN.md](file:///d:/CSA/MusicScope%20AI/RESEARCH_PLAN.md) — Câu hỏi nghiên cứu, giả thuyết, phương pháp, quy trình thực nghiệm và đánh giá.
3. [DATASET_CARD.md](file:///d:/CSA/MusicScope%20AI/DATASET_CARD.md) — Hồ sơ MTG-Jamendo đã kiểm chứng từ nguồn chính thức, giấy phép, hai nhánh dữ liệu và điểm chưa xác minh.
4. [ML_DESIGN.md](file:///d:/CSA/MusicScope%20AI/ML_DESIGN.md) — Feature engineering (61 đặc trưng Librosa), K-Means, PCA (kèm so sánh trước/sau), Multi-label Classification và chống Data Leakage.
5. [ACCEPTANCE_CRITERIA.md](file:///d:/CSA/MusicScope%20AI/ACCEPTANCE_CRITERIA.md) — Tiêu chí nghiệm thu 11 module, điều kiện kiểm thử và điều kiện chặn chuyển phase.

## Tài liệu kỹ thuật bổ sung (`docs/`) & Cấu hình (`configs/`)
- [docs/ARCHITECTURE.md](file:///d:/CSA/MusicScope%20AI/docs/ARCHITECTURE.md) — Sơ đồ cấu trúc thư mục chuẩn và ranh giới 11 module.
- [docs/PHASE2_PLAN.md](file:///d:/CSA/MusicScope%20AI/docs/PHASE2_PLAN.md) — Kế hoạch chi tiết thu thập, kiểm toán giấy phép, kiểm tra split và Pilot 300–500 tracks.
- [configs/project_config.yaml](file:///d:/CSA/MusicScope%20AI/configs/project_config.yaml) — Cấu hình nền tảng đề xuất cho Phase 2–3.
- [pyproject.toml](file:///d:/CSA/MusicScope%20AI/pyproject.toml) — Khai báo dependency và cấu hình `pytest`.
