"""Tạo và thực thi toàn bộ 5 Jupyter Notebooks khoa học dữ liệu bằng tiếng Việt."""

from __future__ import annotations

import argparse
from pathlib import Path

import nbformat as nbf


ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = ROOT / "notebooks"


def _make_nb(cells: list[tuple[str, str]]) -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3 (.venv)",
        "language": "python",
        "name": "python3",
    }
    nb.metadata["language_info"] = {"name": "python", "version": "3.14"}
    nb_cells = []
    for kind, src in cells:
        if kind == "md":
            nb_cells.append(nbf.v4.new_markdown_cell(src.strip()))
        else:
            nb_cells.append(nbf.v4.new_code_cell(src.strip()))
    nb.cells = nb_cells
    return nb


SETUP_CODE = """
from dataclasses import asdict
import os
import sys
from pathlib import Path

ROOT = Path.cwd()
if ROOT.name == "notebooks":
    ROOT = ROOT.parent
os.chdir(ROOT)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Segoe UI", "Arial", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
sns.set_theme(style="whitegrid", font="DejaVu Sans")

from src.config import inspect_platform_status
from src.i18n.vi import STATUS_TEXT, translate_runtime_status
status = inspect_platform_status()
print("Trạng thái hệ thống:", {
    "siêu_dữ_liệu": status.metadata_available,
    "tổng_bản_nhạc": status.metadata_tracks_count,
    "trạng_thái_audio": translate_runtime_status(status.audio_status),
    "mô_hình_ml": translate_runtime_status(status.ml_experiments_status),
})
"""


def build_notebooks() -> list[Path]:
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    # Notebook 01: Khám phá Siêu dữ liệu thật
    nb1 = _make_nb([
        ("md", "# 01 · Khám phá Tập dữ liệu & Siêu dữ liệu MTG-Jamendo (DỮ LIỆU THẬT ĐÃ XÁC MINH)\n\n"
               "- **Nguồn dữ liệu chính thức:** MTG-Jamendo (`raw_30s_cleantags_50artists.tsv`, commit `cafd8e20c2`)\n"
               "- **Trạng thái:** Siêu dữ liệu `ĐÃ XÁC MINH` | Audio Pilot `ĐANG BỊ CHẶN` (Tuyệt đối không dùng dữ liệu Spotify)\n"
               "- **Mục tiêu:** Kiểm toán số lượng bản nhạc, nghệ sĩ, điều kiện giấy phép Creative Commons, tính tách biệt `split-0` và danh sách 349 ứng viên Pilot (bucket 10)."),
        ("code", SETUP_CODE),
        ("code", "from src.preprocessing.dataset_builder import load_metadata_catalog\n"
                 "from src.services.analytics_service import get_license_summary_dict, get_split_audit_dict\n\n"
                 "catalog_df = load_metadata_catalog()\n"
                 "license_counts = get_license_summary_dict()\n"
                 "split_audit = get_split_audit_dict()\n\n"
                 "print(f'Tổng bản nhạc đã xác minh:        {len(catalog_df):,}')\n"
                 "print(f'Số nghệ sĩ duy nhất:              {catalog_df[\"artist_id\"].nunique():,}')\n"
                 "print(f'Bản nhạc hợp lệ (Non-ND):         {(catalog_df[\"eligibility_decision\"] == \"ELIGIBLE\").sum():,}')\n"
                 "print(f'Ứng viên Pilot (bucket 10):       {catalog_df[\"is_pilot_candidate\"].sum():,}')\n"
                 "print(f'Số tệp audio giải mã cục bộ:      {catalog_df[\"audio_available_locally\"].sum():,}')"),
        ("code", "# Khảo sát Top 15 nhãn thể loại và phân bố giấy phép Creative Commons\n"
                 "genres = catalog_df['genre_tags'].loc[catalog_df['genre_tags'] != ''].str.split('|').explode()\n"
                 "top15_genres = genres.value_counts().head(15)\n"
                 "display(top15_genres.to_frame('Số lượng bản nhạc'))\n"
                 "display(pd.Series(license_counts, name='Số bản ghi giấy phép').to_frame())"),
        ("code", "fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))\n"
                 "top15_genres.sort_values().plot(kind='barh', ax=axes[0], color='#0EA5E9')\n"
                 "axes[0].set_title('Top 15 Nhãn Thể loại Nhạc (MTG-Jamendo, Đã xác minh)')\n"
                 "axes[0].set_xlabel('Số lượng bản nhạc')\n\n"
                 "pilot_splits = catalog_df.loc[catalog_df['is_pilot_candidate'], 'split'].value_counts()\n"
                 "pilot_splits.plot(kind='bar', ax=axes[1], color=['#6366F1', '#14B8A6', '#F59E0B'])\n"
                 "axes[1].set_title('Phân hoạch Tập Ứng viên Pilot split-0 (n=349, Audio=0)')\n"
                 "axes[1].set_ylabel('Số ứng viên bản nhạc')\n"
                 "plt.tight_layout()\n"
                 "plt.show()"),
        ("md", "## Kết luận Chính\n\n"
               "1. Siêu dữ liệu MTG-Jamendo (`55.609` bản nhạc, `3.565` nghệ sĩ) đã được kiểm toán và lưu trữ chuẩn xác.\n"
               "2. Quy trình lọc bỏ giấy phép Không Phái Sinh (`ND`) giữ lại `36.664` bản nhạc khớp catalog hợp lệ.\n"
               "3. Các thực nghiệm tín hiệu âm thanh vẫn đang **BỊ CHẶN** cho tới khi `data/interim/raw_30s_audio-10.tar` vượt qua kiểm tra mã băm SHA-256."),
    ])

    # Notebook 02: Đặc trưng âm thanh
    nb2 = _make_nb([
        ("md", "# 02 · Danh mục 65 Đặc trưng Âm thanh & Kiểm thử Đường ống Xử lý Tín hiệu (DSP)\n\n"
               "> **CẢNH BÁO — `DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN`:** "
               "Khi `status.audio_status != 'VERIFIED'`, mọi biểu đồ phân bố nhiều bản nhạc dưới đây chạy trên tập tổng hợp kiểm thử, **KHÔNG PHẢI** âm thanh MTG-Jamendo thật."),
        ("code", SETUP_CODE + "\n"
                 "from src.feature_extraction.extractor import FEATURE_NAMES, get_feature_catalog_df, extract_features_from_waveform\n"
                 "from src.i18n.vi import format_feature_catalog_vi\n"
                 "from src.preprocessing.dataset_builder import load_or_create_synthetic_demo\n\n"
                 "is_synth = status.audio_status != 'VERIFIED'\n"
                 "banner = STATUS_TEXT['SYNTHETIC_ORIGIN'] if is_synth else 'DỮ LIỆU PILOT MTG-JAMENDO ĐÃ XÁC MINH'\n"
                 "print('NGUỒN DỮ LIỆU:', banner)\n"
                 "df_feat = load_or_create_synthetic_demo() if is_synth else pd.read_parquet('data/processed/music_features.parquet')\n"
                 "print('Kích thước bảng đặc trưng:', df_feat.shape)"),
        ("code", "# Tra cứu danh mục 65 đặc trưng Librosa đã Việt hóa tầng hiển thị\n"
                 "catalog = get_feature_catalog_df()\n"
                 "catalog_vi = format_feature_catalog_vi(catalog)\n"
                 "print('Tổng số đặc trưng độc lập:', len(catalog))\n"
                 "display(catalog.groupby('group')['name'].count().to_frame('Số đặc trưng'))\n"
                 "display(catalog_vi.head(15))"),
        ("code", "# Kiểm thử trích xuất tín hiệu DSP thực tế trên sóng hài tạm thời 4 giây\n"
                 "sr = 22050\n"
                 "t = np.linspace(0, 4.0, sr * 4, endpoint=False)\n"
                 "y_demo = (0.45 * np.sin(2 * np.pi * 220 * t) + 0.25 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)\n"
                 "feats_demo = extract_features_from_waveform(y_demo, sr=sr)\n"
                 "print('Số khóa đặc trưng trích xuất:', len(feats_demo), '| Trọng tâm phổ (Hz):', round(feats_demo['spectral_centroid_mean'], 2))"),
        ("code", "# Vẽ phân bố kiểm thử kèm nhãn cảnh báo nguồn dữ liệu\n"
                 "fig, axes = plt.subplots(1, 2, figsize=(12, 4))\n"
                 "sns.histplot(data=df_feat, x='tempo_bpm', hue='split', kde=True, ax=axes[0])\n"
                 "axes[0].set_title(f'Phân bố Nhịp độ Tempo [{banner}]', fontsize=10)\n"
                 "axes[0].set_xlabel('Nhịp độ (BPM)')\n"
                 "axes[0].set_ylabel('Số lượng bản nhạc')\n"
                 "sns.boxplot(data=df_feat, x='split', y='spectral_centroid_mean', ax=axes[1])\n"
                 "axes[1].set_title(f'Trọng tâm Phổ theo Tập chia [{banner}]', fontsize=10)\n"
                 "axes[1].set_xlabel('Tập chia')\n"
                 "axes[1].set_ylabel('Trọng tâm phổ (Hz)')\n"
                 "plt.tight_layout()\n"
                 "plt.show()"),
    ])

    # Notebook 03: Phân tích Thống kê & Tương quan
    nb3 = _make_nb([
        ("md", "# 03 · Phân tích Thống kê Mô tả, Kiểm định Giả thuyết & Tương quan BH-FDR\n\n"
               "> **CẢNH BÁO — `DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN`:** "
               "Khi chưa có audio Pilot thật, các kết quả bên dưới nhằm xác minh tính đúng đắn của thuật toán thống kê. Lưu ý: Tương quan KHÔNG đồng nghĩa quan hệ nhân quả."),
        ("code", SETUP_CODE + "\n"
                 "from src.feature_extraction.extractor import FEATURE_NAMES\n"
                 "from src.i18n.vi import rename_columns_for_display\n"
                 "from src.preprocessing.dataset_builder import load_or_create_synthetic_demo\n"
                 "from src.statistical_analysis.stats import compute_descriptive_statistics, run_normality_checks, compare_groups_nonparametric\n"
                 "from src.statistical_analysis.correlation import compute_correlation_matrices, compute_pairwise_correlations_fdr\n\n"
                 "is_synth = status.audio_status != 'VERIFIED'\n"
                 "banner = STATUS_TEXT['SYNTHETIC_ORIGIN'] if is_synth else 'DỮ LIỆU PILOT MTG-JAMENDO ĐÃ XÁC MINH'\n"
                 "print('NGUỒN DỮ LIỆU:', banner)\n"
                 "df_feat = load_or_create_synthetic_demo() if is_synth else pd.read_parquet('data/processed/music_features.parquet')"),
        ("code", "core_cols = ['tempo_bpm', 'onset_strength_mean', 'rms_mean', 'zcr_mean', 'spectral_centroid_mean', 'spectral_bandwidth_mean', 'spectral_rolloff_mean', 'spectral_contrast_mean', 'mfcc_01_mean', 'chroma_01_mean']\n"
                 "desc_df = compute_descriptive_statistics(df_feat, core_cols)\n"
                 "norm_df = run_normality_checks(df_feat, core_cols)\n"
                 "kw_res = compare_groups_nonparametric(df_feat, 'spectral_centroid_mean', 'split')\n"
                 "display(rename_columns_for_display(desc_df[['feature', 'mean', 'median', 'iqr', 'skewness', 'outlier_pct_iqr']]))\n"
                 "print('Kiểm định Kruskal–Wallis theo split: H =', round(kw_res['h_statistic'], 4), '| p =', round(kw_res['p_value'], 4))"),
        ("code", "mats = compute_correlation_matrices(df_feat, core_cols)\n"
                 "fdr_df = compute_pairwise_correlations_fdr(df_feat, core_cols, method='spearman')\n"
                 "display(rename_columns_for_display(fdr_df.head(10)[['feature_a', 'feature_b', 'correlation', 'ci_95_low', 'ci_95_high', 'adjusted_p_value_fdr_bh', 'significant_fdr_bh']]))\n\n"
                 "fig, ax = plt.subplots(figsize=(8, 6))\n"
                 "sns.heatmap(mats['spearman'], cmap='RdBu_r', vmin=-1, vmax=1, ax=ax)\n"
                 "ax.set_title(f'Ma trận Tương quan Spearman [{banner}]', fontsize=10)\n"
                 "plt.tight_layout()\n"
                 "plt.show()"),
    ])

    # Notebook 04: Phân cụm K-Means & PCA
    nb4 = _make_nb([
        ("md", "# 04 · Phân cụm Không giám sát K-Means & Giảm chiều PCA Chống Rò rỉ\n\n"
               "> **CẢNH BÁO — `DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN`:** "
               "Audio MTG-Jamendo thật đang BỊ CHẶN. Các cột nhãn (`genre_tags`) và `split` bị tách bỏ nghiêm ngặt trước khi phân cụm và PCA."),
        ("code", SETUP_CODE + "\n"
                 "from src.feature_extraction.extractor import FEATURE_NAMES\n"
                 "from src.i18n.vi import rename_columns_for_display\n"
                 "from src.preprocessing.dataset_builder import load_or_create_synthetic_demo\n"
                 "from src.clustering.kmeans_pipeline import run_kmeans_k_sweep, fit_kmeans_clustering, analyze_posthoc_genre_composition\n"
                 "from src.dimensionality_reduction.pca_pipeline import fit_pca_analysis, compare_kmeans_before_after_pca\n\n"
                 "is_synth = status.audio_status != 'VERIFIED'\n"
                 "banner = STATUS_TEXT['SYNTHETIC_ORIGIN'] if is_synth else 'DỮ LIỆU PILOT MTG-JAMENDO ĐÃ XÁC MINH'\n"
                 "print('NGUỒN DỮ LIỆU:', banner)\n"
                 "df_feat = load_or_create_synthetic_demo() if is_synth else pd.read_parquet('data/processed/music_features.parquet')"),
        ("code", "train_df = df_feat[df_feat['split'] == 'train'].copy()\n"
                 "eval_df = df_feat[df_feat['split'] != 'train'].copy()\n"
                 "feat_cols = [c for c in FEATURE_NAMES if not c.endswith('_std')]\n\n"
                 "sweep_df, _ = run_kmeans_k_sweep(train_df[feat_cols], k_values=[2, 3, 4, 5, 6])\n"
                 "display(sweep_df)\n"
                 "km_res = fit_kmeans_clustering(train_df[feat_cols], n_clusters=4)\n"
                 "print('K=4 Silhouette:', round(km_res['silhouette_score'], 4), '| Davies–Bouldin:', round(km_res['davies_bouldin_index'], 4))\n"
                 "display(analyze_posthoc_genre_composition(km_res['labels'], train_df['genre_tags'], top_n_genres=6))"),
        ("code", "pca_res = fit_pca_analysis(train_df[feat_cols], n_components=None, X_eval_df=eval_df[feat_cols])\n"
                 "print('Ngưỡng số thành phần PCA (Khớp trên train):', pca_res['variance_thresholds'])\n"
                 "bench = compare_kmeans_before_after_pca(train_df[feat_cols], n_clusters=4, pca_variance=0.90)\n"
                 "display(rename_columns_for_display(pd.DataFrame([bench])))\n\n"
                 "fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))\n"
                 "axes[0].plot(sweep_df['k'], sweep_df['silhouette_score'], marker='o', color='#22D3EE')\n"
                 "axes[0].set_title(f'Khảo sát Silhouette K-Means [{banner}]', fontsize=10)\n"
                 "axes[0].set_xlabel('Số cụm K')\n"
                 "axes[0].set_ylabel('Chỉ số Silhouette')\n"
                 "axes[1].scatter(pca_res['Z_train'][:, 0], pca_res['Z_train'][:, 1], c=km_res['labels'], cmap='viridis', alpha=0.8)\n"
                 "axes[1].set_title(f'Chiếu Cụm trên PCA 2D [{banner}]', fontsize=10)\n"
                 "axes[1].set_xlabel('Thành phần chính PC1')\n"
                 "axes[1].set_ylabel('Thành phần chính PC2')\n"
                 "plt.tight_layout()\n"
                 "plt.show()"),
    ])

    # Notebook 05: Phân loại Đa nhãn
    nb5 = _make_nb([
        ("md", "# 05 · Phân loại Đa nhãn Thể loại Nhạc (Tập chia Không Trùng Nghệ sĩ & Kiểm chứng Rào chắn)\n\n"
               "> **CẢNH BÁO — `DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN`:** "
               "Quá trình huấn luyện trên audio MTG-Jamendo thật hiện đang **BỊ CHẶN**. Notebook này chứng minh cơ chế bảo vệ chặn huấn luyện giả mạo và kiểm thử bộ OVR trên fixture tổng hợp mà không lưu mô hình."),
        ("code", SETUP_CODE + "\n"
                 "from src.feature_extraction.extractor import FEATURE_NAMES\n"
                 "from src.i18n.vi import rename_columns_for_display\n"
                 "from src.preprocessing.dataset_builder import load_or_create_synthetic_demo\n"
                 "from src.classification.multilabel import train_and_evaluate_multilabel_suite, save_verified_model_bundle\n\n"
                 "df_synth = load_or_create_synthetic_demo()\n"
                 "# Xác minh cổng bảo vệ từ chối huấn luyện thật khi audio chưa được xác minh\n"
                 "df_real_mock = df_synth.copy()\n"
                 "df_real_mock['is_synthetic'] = False\n"
                 "try:\n"
                 "    train_and_evaluate_multilabel_suite(df_real_mock, list(FEATURE_NAMES), allow_synthetic=False)\n"
                 "except RuntimeError as exc:\n"
                 "    print('ĐÃ XÁC MINH CỔNG CHẶN:', exc)"),
        ("code", "# Chạy bộ so sánh đa nhãn OVR ở chế độ kiểm thử tổng hợp tường minh\n"
                 "suite = train_and_evaluate_multilabel_suite(\n"
                 "    df_synth,\n"
                 "    feature_cols=list(FEATURE_NAMES),\n"
                 "    top_k_labels=6,\n"
                 "    min_train_support=5,\n"
                 "    allow_synthetic=True,\n"
                 ")\n"
                 "print('Nguồn dữ liệu:', translate_runtime_status(suite['data_origin']))\n"
                 "print('Số mẫu từng tập chia:', suite['partition_counts'])\n"
                 "display(rename_columns_for_display(suite['comparison_df']))"),
        ("code", "# Xem báo cáo từng nhãn cho LogisticRegression_OVR và xác minh từ chối lưu mô hình tổng hợp\n"
                 "lr_eval = suite['models']['LogisticRegression_OVR']['test_eval']\n"
                 "display(rename_columns_for_display(lr_eval['per_label_df']))\n"
                 "try:\n"
                 "    save_verified_model_bundle(suite, Path('models/trained/should_never_exist.joblib'))\n"
                 "except RuntimeError as exc:\n"
                 "    print('ĐÃ XÁC MINH CHẶN LƯU MÔ HÌNH:', exc)"),
    ])

    targets = [
        ("01_dataset_exploration.ipynb", nb1),
        ("02_audio_feature_analysis.ipynb", nb2),
        ("03_statistical_analysis.ipynb", nb3),
        ("04_clustering_and_pca.ipynb", nb4),
        ("05_genre_classification.ipynb", nb5),
    ]
    for name, nb in targets:
        out_path = NOTEBOOKS_DIR / name
        with out_path.open("w", encoding="utf-8") as handle:
            nbf.write(nb, handle)
        written.append(out_path)
    return written


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="Thực thi toàn bộ notebook sau khi tạo")
    args = parser.parse_args()
    paths = build_notebooks()
    print("Đã tạo notebook:", [str(p.relative_to(ROOT)) for p in paths])
    if args.execute:
        from nbconvert.preprocessors import ExecutePreprocessor

        ep = ExecutePreprocessor(timeout=180, kernel_name="python3")
        for p in paths:
            with p.open("r", encoding="utf-8") as f:
                nb = nbf.read(f, as_version=4)
            ep.preprocess(nb, {"metadata": {"path": str(NOTEBOOKS_DIR)}})
            with p.open("w", encoding="utf-8") as f:
                nbf.write(nb, f)
            print("Đã chạy thành công:", p.name)
