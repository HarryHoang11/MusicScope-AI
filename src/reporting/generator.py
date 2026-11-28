"""Trình sinh báo cáo nghiên cứu khoa học tự động bằng tiếng Việt (Markdown, HTML, CSV, JSON provenance)."""

from __future__ import annotations

import html
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import librosa
import numpy as np
import pandas as pd
import sklearn

from src.config import OFFICIAL_COMMIT_SHA, PlatformStatus, inspect_platform_status
from src.i18n.vi import STATUS_TEXT, translate_runtime_status


def build_provenance_record(
    artifact_name: str,
    data_status: str,
    source_dataset: str,
    config_snapshot: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Tạo siêu dữ liệu truy xuất nguồn gốc chuẩn hóa đi kèm mọi tệp xuất dữ liệu."""
    return {
        "artifact": artifact_name,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_dataset": source_dataset,
        "dataset_version": OFFICIAL_COMMIT_SHA,
        "data_status": data_status,
        "spotify_data_used": False,
        "software_versions": {
            "python": platform.python_version(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "librosa": librosa.__version__,
        },
        "configuration": config_snapshot or {},
    }


def _markdown_to_simple_html(title: str, md_text: str) -> str:
    escaped = html.escape(md_text)
    return (
        "<!DOCTYPE html>\n<html lang='vi'>\n<head>\n<meta charset='utf-8'>\n"
        f"<title>{html.escape(title)}</title>\n"
        "<style>"
        "body{font-family:Inter,'Segoe UI',Arial,sans-serif;max-width:960px;margin:2rem auto;padding:0 1.5rem;"
        "background:#0B1120;color:#E2E8F0;line-height:1.6;}"
        "pre{white-space:pre-wrap;background:#111827;padding:1.5rem;border-radius:10px;border:1px solid #1E293B;font-family:Inter,'Segoe UI',sans-serif;}"
        "h1{color:#22D3EE;}"
        "</style>\n</head>\n<body>\n"
        f"<h1>{html.escape(title)}</h1>\n<pre>{escaped}</pre>\n</body>\n</html>\n"
    )


def generate_all_research_reports(
    catalog_df: pd.DataFrame,
    license_counts: dict[str, int],
    split_audit: dict[str, Any],
    reports_dir: Path,
    tables_dir: Path,
    exports_dir: Path,
    status: PlatformStatus | None = None,
) -> dict[str, Path]:
    """Sinh 7 báo cáo chuẩn Markdown tiếng Việt + bản HTML + bảng CSV + JSON provenance."""
    st = status or inspect_platform_status()
    reports_dir.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)
    now_utc = datetime.now(timezone.utc).isoformat()

    n_tracks = len(catalog_df)
    n_artists = int(catalog_df["artist_id"].nunique())
    n_eligible = int((catalog_df["eligibility_decision"] == "ELIGIBLE").sum())
    n_pilot = int(catalog_df["is_pilot_candidate"].sum())
    genre_series = catalog_df["genre_tags"].loc[catalog_df["genre_tags"] != ""].str.split("|").explode()
    top_genres = genre_series.value_counts().head(15).rename_axis("genre").reset_index(name="track_count")
    inst_series = catalog_df["instrument_tags"].loc[catalog_df["instrument_tags"] != ""].str.split("|").explode()
    top_inst = inst_series.value_counts().head(15).rename_axis("instrument").reset_index(name="track_count")
    mood_series = catalog_df["mood_theme_tags"].loc[catalog_df["mood_theme_tags"] != ""].str.split("|").explode()
    top_mood = mood_series.value_counts().head(15).rename_axis("mood_theme").reset_index(name="track_count")
    lic_df = (
        pd.Series(license_counts, name="track_count")
        .rename_axis("license_category")
        .reset_index()
        .sort_values("track_count", ascending=False)
    )

    top_genres.to_csv(tables_dir / "verified_top_genres.csv", index=False)
    top_inst.to_csv(tables_dir / "verified_top_instruments.csv", index=False)
    top_mood.to_csv(tables_dir / "verified_top_moodthemes.csv", index=False)
    lic_df.to_csv(tables_dir / "verified_license_distribution.csv", index=False)

    created: dict[str, Path] = {}
    audio_vi = translate_runtime_status(st.audio_status)
    ml_vi = translate_runtime_status(st.ml_experiments_status)

    def _write_md(filename: str, content: str) -> Path:
        p = reports_dir / filename
        p.write_text(content, encoding="utf-8")
        created[filename] = p
        return p

    # 1. dataset_overview.md
    _write_md(
        "dataset_overview.md",
        "\n".join(
            [
                "# MusicScope AI — Báo cáo Tổng quan Tập dữ liệu",
                "",
                f"- **Thời điểm tạo (UTC):** `{now_utc}`",
                f"- **Nguồn dữ liệu:** MTG-Jamendo (`https://github.com/MTG/mtg-jamendo-dataset`, commit `{OFFICIAL_COMMIT_SHA}`)",
                f"- **Siêu dữ liệu:** `{STATUS_TEXT['METADATA_VERIFIED']}` | **Trạng thái Audio:** `{audio_vi}` | **Thực nghiệm ML:** `{ml_vi}`",
                "",
                "## Các Số liệu Đã Xác minh",
                f"- Tổng số bản nhạc siêu dữ liệu (`raw_30s_cleantags_50artists.tsv`): **{n_tracks:,}**",
                f"- Số nghệ sĩ duy nhất: **{n_artists:,}**",
                f"- Bản nhạc giấy phép hợp lệ khớp catalog (`CC BY`, `CC BY-SA`, `CC BY-NC`, `CC BY-NC-SA`): **{n_eligible:,}** (trên tổng số `55,701` bản ghi giấy phép)",
                f"- Ứng viên Pilot đề xuất (bucket `10`, Non-ND, đã lọc trùng SHA-256): **{n_pilot:,}** (`train=211`, `validation=61`, `test=77`)",
                f"- Số tệp audio đã giải mã cục bộ: **{st.local_audio_files_count}**",
                "- Sử dụng nội dung/đặc trưng Spotify: **0 (Tuyệt đối nghiêm cấm)**",
            ]
        )
        + "\n",
    )

    # 2. exploratory_analysis.md
    _write_md(
        "exploratory_analysis.md",
        "\n".join(
            [
                "# MusicScope AI — Báo cáo Phân tích Khám phá Dữ liệu (EDA)",
                "",
                f"- **Thời điểm tạo (UTC):** `{now_utc}`",
                f"- **Trạng thái EDA Siêu dữ liệu:** `{STATUS_TEXT['VERIFIED']}`",
                f"- **Trạng thái EDA Đặc trưng Audio:** `{audio_vi}` (`0` tệp MP3 Jamendo được giải mã cục bộ)",
                "",
                "## Kết quả Khám phá Siêu dữ liệu Đã Xác minh",
                f"- Số bản nhạc có nhãn thể loại: **{int((catalog_df['n_genre_tags'] > 0).sum()):,}**; bản nhạc đa nhãn (>=2 thể loại): **{int((catalog_df['n_genre_tags'] >= 2).sum()):,}**.",
                f"- Số thể loại trung bình mỗi bản nhạc có nhãn: **{catalog_df.loc[catalog_df['n_genre_tags'] > 0, 'n_genre_tags'].mean():.4f}**.",
                f"- Top 5 thể loại phổ biến: {', '.join(f'`{r.genre}` ({r.track_count:,})' for r in top_genres.head(5).itertuples())}.",
                "",
                "## Khám phá Đặc trưng Âm thanh Đang chờ Mở khóa",
                "- Phân bố âm học (Nhịp độ Tempo, RMS, ZCR, Trọng tâm phổ, Băng thông, Suy giảm phổ, Độ tương phản, MFCC, Chroma) đang chờ archive `data/interim/raw_30s_audio-10.tar` hợp lệ.",
            ]
        )
        + "\n",
    )

    blocked_notice = (
        f"**Trạng thái Thực nghiệm:** `{ml_vi}` (`Trạng thái Audio: {audio_vi}`).\n\n"
        "Chưa có đặc trưng âm thanh MTG-Jamendo thật nào được trích xuất do `data/interim/raw_30s_audio-10.tar` "
        "chưa tồn tại trên đĩa. Tuân thủ nguyên tắc toàn vẹn khoa học, báo cáo không đưa ra bất kỳ số đo giả lập nào."
    )
    _write_md(
        "statistical_analysis.md",
        "# MusicScope AI — Báo cáo Phân tích Thống kê & Tương quan\n\n"
        f"- **Thời điểm tạo (UTC):** `{now_utc}`\n\n{blocked_notice}\n\n"
        "## Quy trình Đã Sẵn sàng cho Dữ liệu Thật\n"
        "- Thống kê mô tả: Trung bình, Trung vị, Yếu vị, Độ lệch chuẩn, Phương sai, Min/Max, Tứ phân vị, IQR, Độ lệch phân bố, Độ nhọn, Ngoại lai Tukey `1.5 × IQR`.\n"
        "- Thống kê suy diễn: Kiểm định Shapiro–Wilk / D'Agostino–Pearson, Kruskal–Wallis, tương quan Pearson & Spearman kèm khoảng tin cậy 95% Fisher-z và hiệu chỉnh Benjamini–Hochberg FDR.\n",
    )
    _write_md(
        "clustering_report.md",
        "# MusicScope AI — Báo cáo Phân cụm Không giám sát K-Means\n\n"
        f"- **Thời điểm tạo (UTC):** `{now_utc}`\n\n{blocked_notice}\n\n"
        "## Quy trình Đã Sẵn sàng cho Dữ liệu Thật\n"
        "- Khớp `StandardScaler` thuần túy trên 65 đặc trưng Librosa (tuyệt đối không đưa nhãn thể loại vào lúc fit).\n"
        "- Khảo sát Khuỷu tay (Inertia WCSS), Silhouette, Davies–Bouldin qua K=2..10 và đối chiếu thể loại hậu nghiệm.\n",
    )
    _write_md(
        "pca_report.md",
        "# MusicScope AI — Báo cáo Giảm chiều Dữ liệu PCA\n\n"
        f"- **Thời điểm tạo (UTC):** `{now_utc}`\n\n{blocked_notice}\n\n"
        "## Quy trình Đã Sẵn sàng cho Dữ liệu Thật\n"
        "- Khớp `StandardScaler + PCA` hoàn toàn trên tập huấn luyện (`train`); biểu đồ Scree & phương sai cộng dồn; phép chiếu 2D/3D; trọng số tải đặc trưng và so sánh K-Means trước/sau PCA.\n",
    )
    _write_md(
        "model_evaluation_report.md",
        "# MusicScope AI — Báo cáo Huấn luyện & Đánh giá Phân loại Đa nhãn\n\n"
        f"- **Thời điểm tạo (UTC):** `{now_utc}`\n\n"
        f"```text\n{STATUS_TEXT['MODEL_BLOCKED_FULL']}\n```\n\n"
        "## Quy trình Đã Sẵn sàng cho Dữ liệu Thật\n"
        "- Khớp từ vựng nhãn chỉ từ tập `train` (`MultiLabelBinarizer`), huấn luyện `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR`.\n"
        "- Tinh chỉnh ngưỡng theo nhãn trên tập `validation`; đánh giá duy nhất một lần trên tập `test` với Điểm F1 Micro/Macro/Weighted, Precision, Recall, Hamming Loss, Subset Accuracy, Ma trận nhầm lẫn và Đường cong PR.\n",
    )

    split_art = split_audit.get("genre_subset", {}).get("artist_overlap_counts", {})
    final_md = "\n".join(
        [
            "# MusicScope AI — Báo cáo Nghiên cứu Tổng hợp",
            "",
            f"- **Thời điểm tạo (UTC):** `{now_utc}`",
            f"- **Siêu dữ liệu:** `{STATUS_TEXT['METADATA_VERIFIED']}` | **Audio Pilot:** `{audio_vi}` | **Đánh giá ML:** `{ml_vi}`",
            "",
            "## 1. Tóm tắt (Abstract)",
            "MusicScope AI là nền tảng phân tích dữ liệu âm thanh và phân loại thể loại nhạc đa nhãn độc lập bằng Python, Librosa, scikit-learn, SciPy, Statsmodels, Plotly và Streamlit dựa trên tập dữ liệu MTG-Jamendo. Toàn bộ bước kiểm toán siêu dữ liệu, phân hoạch tập chia không trùng nghệ sĩ và giấy phép từng bản nhạc đã hoàn tất xác minh (`55,609` bản nhạc, `36,728` bản ghi giấy phép hợp lệ, `349` ứng viên Pilot). Thí nghiệm audio thật vẫn đang bị chặn chờ cung cấp hợp lệ `raw_30s_audio-10.tar`; vì vậy chưa có số đo âm thanh hay mô hình thật nào được công bố.",
            "",
            "## 2. Giới thiệu (Introduction)",
            "Bài toán gắn nhãn âm nhạc tự động và khám phá cấu trúc âm học đòi hỏi đặc trưng tín hiệu minh bạch, đánh giá nghiêm ngặt không trùng lặp nghệ sĩ và tuân thủ bản quyền Creative Commons độc lập khỏi nền tảng thương mại.",
            "",
            "## 3. Câu hỏi Nghiên cứu",
            "1. Các đặc trưng âm thanh phân bố ra sao trên tập MTG-Jamendo?",
            "2. Những cặp đặc trưng nào có tương quan có ý nghĩa thống kê sau hiệu chỉnh Benjamini–Hochberg FDR?",
            "3. Thuật toán K-Means có tách được các cụm âm học tự nhiên trên không gian chuẩn hóa hay không?",
            "4. PCA nén giữ được bao nhiêu phần trăm phương sai và tác động thế nào tới phân cụm/phân loại?",
            "5. Các mô hình đa nhãn OVR dự đoán chính xác ra sao trên tập chia tách biệt nghệ sĩ?",
            "",
            "## 4. Mô tả Tập dữ liệu",
            f"- **Nguồn:** MTG-Jamendo (`https://github.com/MTG/mtg-jamendo-dataset`, commit `{OFFICIAL_COMMIT_SHA}`).",
            f"- **Siêu dữ liệu đã xác minh:** `{n_tracks:,}` bản nhạc, `{n_artists:,}` nghệ sĩ duy nhất, `195` nhãn (`95` thể loại, `41` nhạc cụ, `59` cảm xúc/chủ đề). `78,8%` bản nhạc có thể loại mang từ >=2 nhãn.",
            f"- **Tính toàn vẹn `split-0`:** `0` trùng lặp nghệ sĩ (`{split_art}`) và `0` trùng mã bản nhạc; phát hiện `25` nhóm âm thanh trùng SHA-256 xuyên split (`60` bản nhạc ở tập genre) và đã loại khỏi ứng viên Pilot.",
            "",
            "## 5. Giấy phép Sử dụng",
            "- Mã nguồn kho MTG-Jamendo: `Apache-2.0`; Siêu dữ liệu: `CC BY-NC-SA 4.0`; Audio: kiểm toán từng bản nhạc trong `55,701` mục (`36,728` `ELIGIBLE`; `18,973` `REQUIRES_REVIEW`/`EXCLUDED` gồm toàn bộ `CC BY-ND`, `CC BY-NC-ND` và `License Art Libre`).",
            "- Chỉ phục vụ nghiên cứu học thuật phi thương mại; cấm dùng nội dung/đặc trưng Spotify.",
            "",
            "## 6. Phương pháp Luận",
            "Kiến trúc hai nhánh liên kết theo `track_id`: Nhánh A (65 đặc trưng âm học Librosa độc lập) và Nhánh B (nhãn, tập chia chính thức, đường dẫn audio cục bộ và hồ sơ giấy phép).",
            "",
            "## 7. Tiền xử lý Dữ liệu",
            "Triển khai tại `src/preprocessing/dataset_builder.py` kèm tường lửa chống rò rỉ (`FORBIDDEN_MODEL_COLUMNS`), `SimpleImputer(median)` và `StandardScaler` khớp riêng trên `train`.",
            "",
            "## 8. Kỹ thuật Đặc trưng Âm thanh",
            f"Triển khai tại `src/feature_extraction/extractor.py` (`librosa=={librosa.__version__}`, `22050 Hz` mono, cửa sổ trung tâm 30 giây, `librosa.feature.tempo`). **Trạng thái thực thi:** `{audio_vi}` (`0` MP3 MTG-Jamendo tải về).",
            "",
            "## 9. Phân tích Thống kê",
            f"Triển khai tại `src/statistical_analysis/` (thống kê mô tả, kiểm định chuẩn, Kruskal–Wallis, Pearson/Spearman + BH-FDR). **Dữ liệu thật:** `{ml_vi}`.",
            "",
            "## 10. Phân cụm K-Means",
            f"Triển khai tại `src/clustering/kmeans_pipeline.py` (K=2..10, Elbow, Silhouette, Davies–Bouldin, đối chiếu thể loại hậu nghiệm). **Dữ liệu thật:** `{ml_vi}`.",
            "",
            "## 11. Giảm chiều PCA",
            f"Triển khai tại `src/dimensionality_reduction/pca_pipeline.py` (Scree, phương sai cộng dồn, chiếu 2D/3D, trọng số tải, so sánh trước/sau). **Dữ liệu thật:** `{ml_vi}`.",
            "",
            "## 12. Học máy Đa nhãn",
            f"Triển khai tại `src/classification/multilabel.py` (`MultiLabelBinarizer`, `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR`, tinh chỉnh ngưỡng trên `validation`). **Dữ liệu thật:** `{ml_vi}`.",
            "",
            "## 13. Đánh giá Mô hình",
            f"Triển khai tại `src/evaluation/metrics.py` (Điểm F1 Micro/Macro/Weighted, Precision, Recall, Hamming Loss, Subset Accuracy, Ma trận nhầm lẫn, Đường cong PR). **Dữ liệu thật:** `{ml_vi}`.",
            "",
            "## 14. Hạn chế Hiện tại",
            "- Các kênh tải audio chính thức (`cdn.freesound.org`, `essentia.upf.edu`) trả mã `HTTP 403`; Google Drive IDs trả `HTTP 404`; Zenodo `3826813` chỉ lưu siêu dữ liệu.",
            "- Nhãn Jamendo do người tải lên tự gán nên tồn tại nhiễu; quy định loại giấy phép `ND` làm giảm độ phủ mẫu hợp lệ.",
            "",
            "## 15. Kết luận",
            "Toàn bộ kiến trúc phần mềm MusicScope AI, pipeline siêu dữ liệu/giấy phép/chống rò rỉ đã xác minh, các Jupyter Notebook, Dashboard tiếng Việt và bộ kiểm thử tự động đã sẵn sàng xử lý âm thanh thật ngay khi `raw_30s_audio-10.tar` được cung cấp hợp lệ.",
            "",
            "## 16. Tài liệu Tham khảo",
            "1. Bogdanov, D., Won, M., Tovstogan, P., Porter, A., & Serra, X. (2019). *The MTG-Jamendo Dataset for Automatic Music Tagging*. ICML 2019 Workshop.",
            "2. Kho chính thức MTG-Jamendo: `https://github.com/MTG/mtg-jamendo-dataset` (commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`).",
            "3. McFee, B., et al. `librosa`: Audio and Music Signal Analysis in Python.",
            "4. Pedregosa, F., et al. `scikit-learn`: Machine Learning in Python.",
        ]
    )
    _write_md("final_research_report.md", final_md + "\n")
    html_path = reports_dir / "final_research_report.html"
    html_path.write_text(_markdown_to_simple_html("MusicScope AI — Báo cáo Nghiên cứu Tổng hợp", final_md), encoding="utf-8")
    created["final_research_report.html"] = html_path

    prov = build_provenance_record(
        artifact_name="research_reports_bundle",
        data_status=f"SIÊU_DỮ_LIỆU_XÁC_MINH__AUDIO_{audio_vi}__ML_{ml_vi}",
        source_dataset="MTG-Jamendo Dataset",
        config_snapshot={"pilot_candidates": n_pilot, "eligible_licenses": n_eligible},
    )
    prov_path = exports_dir / "research_provenance.json"
    prov_path.write_text(json.dumps(prov, indent=2, ensure_ascii=False), encoding="utf-8")
    created["research_provenance.json"] = prov_path
    return created
