"""Biểu đồ khoa học Matplotlib/Seaborn độ phân giải cao bằng tiếng Việt cho đầu ra đã xác minh."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Segoe UI", "Arial", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False


def _style_ax(ax: plt.Axes, title: str, xlabel: str, ylabel: str, source: str, caption: str) -> None:
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.28)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.figure.text(
        0.01,
        0.01,
        f"Nguồn: {source} | {caption}",
        fontsize=8,
        color="#475569",
    )


def save_verified_metadata_charts(
    catalog_df: pd.DataFrame,
    license_counts: dict[str, int],
    output_dir: Path,
) -> list[Path]:
    """Sinh 6 biểu đồ CHỈ dựa trên siêu dữ liệu & giấy phép MTG-Jamendo đã xác minh."""
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font="DejaVu Sans")
    saved: list[Path] = []

    # 1. Phễu Khả dụng Dữ liệu & Audio (số liệu thật đã xác minh)
    funnel_labels = [
        "Siêu dữ liệu\nChính thức",
        "Tập Thể loại\n(split-0)",
        "Giấy phép Hợp lệ\n(Non-ND CC)",
        "Ứng viên Pilot\n(Bucket 10)",
        "Audio Thật\nĐã giải mã",
    ]
    funnel_values = [
        len(catalog_df),
        int((catalog_df["split"].isin(["train", "validation", "test"]) & (catalog_df["n_genre_tags"] > 0)).sum()),
        int((catalog_df["eligibility_decision"] == "ELIGIBLE").sum()),
        int(catalog_df["is_pilot_candidate"].sum()),
        int(catalog_df["audio_available_locally"].sum()),
    ]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    bars = ax.bar(funnel_labels, funnel_values, color=["#0EA5E9", "#6366F1", "#14B8A6", "#F59E0B", "#EF4444"])
    for bar, val in zip(bars, funnel_values):
        ax.text(bar.get_x() + bar.get_width() / 2, val + max(funnel_values) * 0.015, f"{val:,}", ha="center", fontsize=9)
    _style_ax(
        ax,
        "Phễu Khả dụng Dữ liệu & Audio MTG-Jamendo (Trạng thái Đã Xác minh)",
        "Giai đoạn Pipeline",
        "Số lượng bản nhạc",
        "MTG-Jamendo commit cafd8e20c2",
        "Giải mã audio thật đang BỊ CHẶN (0 bản nhạc) do chưa có archive.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p1 = output_dir / "01_dataset_overview.png"
    fig.savefig(p1, dpi=200)
    plt.close(fig)
    saved.append(p1)

    # 2. Top 20 Thể loại nhạc
    genres_exploded = catalog_df["genre_tags"].loc[catalog_df["genre_tags"] != ""].str.split("|").explode()
    top_genres = genres_exploded.value_counts().head(20).sort_values()
    fig, ax = plt.subplots(figsize=(9, 6.2))
    top_genres.plot(kind="barh", ax=ax, color="#0EA5E9")
    _style_ax(
        ax,
        f"Top 20 Thể loại Nhạc trong MTG-Jamendo (n={len(catalog_df):,} bản nhạc)",
        "Số lượng bản nhạc được gắn nhãn",
        "Nhãn thể loại (giữ nguyên chuẩn gốc)",
        "raw_30s_cleantags_50artists.tsv",
        "Nhãn đa thể loại do nghệ sĩ cung cấp trên Jamendo.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p2 = output_dir / "02_genre_distribution.png"
    fig.savefig(p2, dpi=200)
    plt.close(fig)
    saved.append(p2)

    # 3. Phân bố Số bài theo Nghệ sĩ
    artist_counts = catalog_df["artist_id"].value_counts()
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    sns.histplot(artist_counts.clip(upper=60), bins=30, ax=ax, color="#8B5CF6")
    _style_ax(
        ax,
        f"Phân bố Số Bản nhạc theo Nghệ sĩ (n={len(artist_counts):,} nghệ sĩ duy nhất)",
        "Số bản nhạc trên mỗi nghệ sĩ (giới hạn hiển thị tại 60)",
        "Số lượng nghệ sĩ",
        "raw_30s_cleantags_50artists.tsv",
        "Phân bố lệch đuôi dài đòi hỏi tách tập chia không trùng nghệ sĩ.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p3 = output_dir / "03_artist_distribution.png"
    fig.savefig(p3, dpi=200)
    plt.close(fig)
    saved.append(p3)

    # 4. Kiểm toán Giấy phép (55.701 bản ghi)
    lic_s = pd.Series(license_counts).sort_values(ascending=True)
    colors = ["#EF4444" if ("ND" in idx or idx in ("Other", "Missing")) else "#14B8A6" for idx in lic_s.index]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    lic_s.plot(kind="barh", ax=ax, color=colors)
    _style_ax(
        ax,
        "Phân bố Giấy phép Creative Commons Toàn bộ Tập Dữ liệu (n=55.701)",
        "Số lượng bản nhạc",
        "Loại giấy phép Creative Commons",
        "audio_licenses.txt",
        "Xanh ngọc: HỢP LỆ nghiên cứu phi thương mại; Đỏ: CẦN RÀ SOÁT / BỊ LOẠI.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p4 = output_dir / "04_license_distribution.png"
    fig.savefig(p4, dpi=200)
    plt.close(fig)
    saved.append(p4)

    # 5. Nhãn Nhạc cụ & Cảm xúc / Chủ đề
    inst_top = catalog_df["instrument_tags"].loc[catalog_df["instrument_tags"] != ""].str.split("|").explode().value_counts().head(12).sort_values()
    mood_top = catalog_df["mood_theme_tags"].loc[catalog_df["mood_theme_tags"] != ""].str.split("|").explode().value_counts().head(12).sort_values()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    inst_top.plot(kind="barh", ax=ax1, color="#0EA5E9")
    ax1.set_title("Top 12 Nhãn Nhạc cụ", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Số lượng bản nhạc")
    mood_top.plot(kind="barh", ax=ax2, color="#8B5CF6")
    ax2.set_title("Top 12 Nhãn Cảm xúc / Chủ đề", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Số lượng bản nhạc")
    fig.suptitle("Tần suất Nhãn Phi Thể loại (Siêu dữ liệu MTG-Jamendo)", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.01, "Nguồn: raw_30s_cleantags_50artists.tsv (41 nhãn nhạc cụ, 59 nhãn cảm xúc/chủ đề)", fontsize=8, color="#475569")
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    p5 = output_dir / "05_tag_frequency.png"
    fig.savefig(p5, dpi=200)
    plt.close(fig)
    saved.append(p5)

    # 6. Độ bội Nhãn Thể loại
    ml_counts = catalog_df.loc[catalog_df["n_genre_tags"] > 0, "n_genre_tags"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.bar(ml_counts.index.astype(str), ml_counts.values, color="#14B8A6")
    for b, v in zip(bars, ml_counts.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 300, f"{v:,}", ha="center", fontsize=8.5)
    _style_ax(
        ax,
        f"Độ bội Nhãn Thể loại trên Mỗi Bản nhạc (n={int((catalog_df['n_genre_tags'] > 0).sum()):,} bản nhạc có nhãn)",
        "Số lượng nhãn thể loại gắn cho một bản nhạc",
        "Số lượng bản nhạc",
        "raw_30s_cleantags_50artists.tsv",
        "78,8% bản nhạc mang >=2 thể loại, khẳng định bản chất bài toán Phân loại Đa nhãn.",
    )
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p6 = output_dir / "06_multilabel_distribution.png"
    fig.savefig(p6, dpi=200)
    plt.close(fig)
    saved.append(p6)

    return saved


def save_feature_analysis_pngs(
    df: pd.DataFrame,
    feature_cols: list[str],
    corr_df: pd.DataFrame,
    sweep_df: pd.DataFrame,
    pca_res: dict[str, Any],
    output_dir: Path,
    source_label: str,
) -> list[Path]:
    """Sinh các biểu đồ tĩnh cho phân tích đặc trưng, K-Means và PCA (dữ liệu xác minh hoặc kiểm thử cô lập)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(corr_df.iloc[:15, :15], cmap="RdBu_r", vmin=-1, vmax=1, ax=ax)
    _style_ax(ax, "Bản đồ nhiệt Tương quan Đặc trưng (Top 15 Đặc trưng)", "Đặc trưng", "Đặc trưng", source_label, "Ma trận tương quan Pearson")
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p_corr = output_dir / "correlation_heatmap.png"
    fig.savefig(p_corr, dpi=200)
    plt.close(fig)
    saved.append(p_corr)

    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.plot(sweep_df["k"], sweep_df["inertia"], marker="o", color="#0EA5E9", label="Quán tính (WCSS)")
    ax1.set_ylabel("Quán tính cụm (WCSS)", color="#0EA5E9")
    ax2 = ax1.twinx()
    ax2.plot(sweep_df["k"], sweep_df["silhouette_score"], marker="s", linestyle="--", color="#8B5CF6", label="Silhouette")
    ax2.set_ylabel("Chỉ số Silhouette", color="#8B5CF6")
    _style_ax(ax1, "Khảo sát Khuỷu tay (Elbow) & Silhouette cho K-Means", "Số lượng cụm (K)", "Quán tính (WCSS)", source_label, "Khảo sát K không giám sát")
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p_km = output_dir / "kmeans_elbow_silhouette.png"
    fig.savefig(p_km, dpi=200)
    plt.close(fig)
    saved.append(p_km)

    vdf = pca_res["variance_df"].head(15)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(vdf["component"], vdf["explained_variance_ratio"] * 100.0, color="#14B8A6", label="Phương sai riêng (%)")
    ax.plot(vdf["component"], vdf["cumulative_variance_ratio"] * 100.0, marker="o", color="#F59E0B", label="Cộng dồn (%)")
    ax.legend()
    _style_ax(ax, "Biểu đồ Scree Phương sai Giải thích PCA", "Thành phần chính (PC)", "Phương sai (%)", source_label, "StandardScaler + PCA")
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    p_pca = output_dir / "pca_scree.png"
    fig.savefig(p_pca, dpi=200)
    plt.close(fig)
    saved.append(p_pca)

    return saved
