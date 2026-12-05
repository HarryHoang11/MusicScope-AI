"""Biểu đồ Plotly cho Phân tích Độ tương đồng Âm nhạc (Dark-Navy Scientific Analytics)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.visualization.plotly_charts import PALETTE, apply_scientific_theme


def top_similar_tracks_bar(results_df: pd.DataFrame, query_id: str, metric: str, origin_label: str) -> go.Figure:
    """Biểu đồ thanh ngang xếp hạng Top-K bản nhạc tương đồng nhất."""
    df_plot = results_df.copy()
    df_plot["Nhãn"] = "#" + df_plot["rank"].astype(str) + " · " + df_plot["track_id"].astype(str)
    fig = px.bar(
        df_plot.sort_values("rank", ascending=False),
        x="similarity_score",
        y="Nhãn",
        orientation="h",
        text_auto=".4f",
        hover_data=["distance", "explanation"],
        color="similarity_score",
        color_continuous_scale="Tealgrn",
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_xaxes(title_text=f"Điểm tương đồng ({metric})")
    fig.update_yaxes(title_text="Thứ hạng & Track ID")
    return apply_scientific_theme(
        fig,
        f"Top {len(df_plot)} Bản nhạc Tương đồng với `{query_id}` ({metric.title()})",
        f"Trạng thái: {origin_label} | Cách đọc: điểm càng cao (và khoảng cách càng thấp) thì profile đặc trưng càng gần",
        height=max(360, 120 + len(df_plot) * 26),
    )


def similarity_matrix_heatmap(heatmap_df: pd.DataFrame, metric: str, origin_label: str) -> go.Figure:
    """Bản đồ nhiệt ma trận tương đồng giữa bản nhạc truy vấn và Top-K kết quả."""
    fig = go.Figure(
        data=go.Heatmap(
            z=heatmap_df.values,
            x=list(heatmap_df.columns),
            y=list(heatmap_df.index),
            zmin=-1.0 if metric in {"cosine", "pearson"} else 0.0,
            zmax=1.0,
            colorscale="YlGnBu" if metric not in {"cosine", "pearson"} else "RdBu_r",
            colorbar=dict(title="Tương đồng"),
        )
    )
    return apply_scientific_theme(
        fig,
        f"Ma trận Tương đồng Cục bộ (Query + Top-{len(heatmap_df)-1} Tracks)",
        f"Trạng thái: {origin_label} | Đường chéo chính bằng 1.0",
        height=480,
    )


def similarity_pca_scatter(pca_df: pd.DataFrame, evr: np.ndarray, origin_label: str) -> go.Figure:
    """Phép chiếu PCA 2D đánh dấu vị trí bản nhạc truy vấn, Top-K hàng xóm và tập nền."""
    fig = px.scatter(
        pca_df,
        x="PC1",
        y="PC2",
        color="Vai trò",
        hover_data=["track_id"],
        color_discrete_map={
            "Bản nhạc Truy vấn (Query)": "#F43F5E",
            "Top Tương đồng": "#22D3EE",
            "Tập tham chiếu khác": "rgba(148, 163, 184, 0.45)",
        },
        opacity=0.88,
    )
    fig.update_xaxes(title_text=f"PC1 ({evr[0] * 100:.1f}% phương sai)")
    fig.update_yaxes(title_text=f"PC2 ({evr[1] * 100:.1f}% phương sai)")
    return apply_scientific_theme(
        fig,
        "Vị trí Bản nhạc Truy vấn & Top Tương đồng trên Không gian PCA 2D",
        f"Trạng thái: {origin_label} | Lưu ý: PCA chiếu tuyến tính 2 chiều để quan sát lân cận",
        height=440,
    )


def similarity_radar_chart(radar_series: list[dict], origin_label: str) -> go.Figure:
    """Biểu đồ Radar (0..1 chuẩn hóa MinMax) so sánh Query và Top 2 lân cận."""
    fig = go.Figure()
    for idx, s in enumerate(radar_series):
        feats = [*s["features"], s["features"][0]]
        vals = [*s["values"], s["values"][0]]
        fig.add_trace(
            go.Scatterpolar(
                r=vals,
                theta=feats,
                fill="toself",
                name=s["label"],
                line=dict(color=PALETTE[idx % len(PALETTE)], width=2.4),
                opacity=0.55 if idx == 0 else 0.40,
            )
        )
    fig.update_layout(
        polar=dict(
            bgcolor="#111827",
            radialaxis=dict(visible=True, range=[0, 1], gridcolor="rgba(148,163,184,0.2)"),
            angularaxis=dict(gridcolor="rgba(148,163,184,0.2)"),
        )
    )
    return apply_scientific_theme(
        fig,
        "So sánh Hồ sơ Đặc trưng Chuẩn hóa (Radar Chart: Query vs Top 2)",
        f"Trạng thái: {origin_label} | Giá trị đã đưa về [0, 1] để so sánh đa chiều",
        height=440,
    )
