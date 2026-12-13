"""Trình dựng biểu đồ Plotly tương tác theo giao diện Dark-Navy Modern Scientific Analytics tiếng Việt."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

PALETTE = ["#22D3EE", "#8B5CF6", "#14B8A6", "#F59E0B", "#EC4899", "#3B82F6", "#10B981", "#F43F5E"]
DARK_BG = "#0B1120"
CARD_BG = "#111827"
GRID_COLOR = "rgba(148, 163, 184, 0.14)"
TEXT_COLOR = "#E2E8F0"


def apply_scientific_theme(fig: go.Figure, title: str, caption: str = "", height: int = 430) -> go.Figure:
    """Áp dụng chuẩn kiểu chữ, bảng màu tối khoa học Dark-Navy và lưới phụ."""
    full_title = f"{title}<br><sup>{caption}</sup>" if caption else title
    fig.update_layout(
        title=dict(text=full_title, font=dict(size=16, color=TEXT_COLOR)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=CARD_BG,
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=TEXT_COLOR, size=12),
        colorway=PALETTE,
        height=height,
        margin=dict(l=52, r=24, t=78 if caption else 56, b=52),
        legend=dict(bgcolor="rgba(17,24,39,0.7)", bordercolor="rgba(148,163,184,0.2)", borderwidth=1),
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, automargin=True)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, automargin=True)
    return fig


def bar_distribution(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    x_label: str,
    y_label: str,
    caption: str = "",
    horizontal: bool = False,
    color_col: str | None = None,
) -> go.Figure:
    """Tạo biểu đồ cột dọc hoặc ngang với nhãn và chú giải tiếng Việt."""
    if horizontal:
        fig = px.bar(df, x=y_col, y=x_col, orientation="h", color=color_col, text_auto=True)
        fig.update_layout(yaxis=dict(categoryorder="total ascending"))
        fig.update_xaxes(title_text=y_label)
        fig.update_yaxes(title_text=x_label)
    else:
        fig = px.bar(df, x=x_col, y=y_col, color=color_col, text_auto=True)
        fig.update_xaxes(title_text=x_label)
        fig.update_yaxes(title_text=y_label)
    return apply_scientific_theme(fig, title, caption)


def feature_distribution_plot(
    df: pd.DataFrame,
    feature_col: str,
    unit: str,
    kind: str = "histogram",
    group_col: str | None = None,
    caption: str = "",
) -> go.Figure:
    """Tạo biểu đồ tần suất, biểu đồ hộp hoặc Violin cho đặc trưng âm thanh."""
    kind_vi = {"boxplot": "Biểu đồ hộp (Boxplot)", "violin": "Biểu đồ Violin", "histogram": "Biểu đồ tần suất"}.get(kind, kind)
    labels_map = {feature_col: f"{feature_col} ({unit})"}
    if group_col:
        labels_map[group_col] = "Nhóm phân tích"

    if kind == "boxplot":
        fig = px.box(df, y=feature_col, x=group_col, color=group_col, points="outliers", labels=labels_map)
    elif kind == "violin":
        fig = px.violin(df, y=feature_col, x=group_col, color=group_col, box=True, points="outliers", labels=labels_map)
    else:
        fig = px.histogram(df, x=feature_col, color=group_col, marginal="box", nbins=35, opacity=0.82, labels=labels_map)
        fig.update_xaxes(title_text=f"{feature_col} ({unit})")
        fig.update_yaxes(title_text="Số lượng bản nhạc")
        return apply_scientific_theme(fig, f"Phân bố Đặc trưng {feature_col}", caption)

    fig.update_yaxes(title_text=f"{feature_col} ({unit})")
    if group_col:
        fig.update_xaxes(title_text="Nhóm phân tích")
    return apply_scientific_theme(fig, f"{kind_vi} của {feature_col}", caption)


def correlation_heatmap(corr_df: pd.DataFrame, title: str, caption: str = "") -> go.Figure:
    """Tạo bản đồ nhiệt ma trận tương quan tương tác với thang màu phân kỳ."""
    fig = go.Figure(
        data=go.Heatmap(
            z=corr_df.values,
            x=list(corr_df.columns),
            y=list(corr_df.index),
            zmin=-1.0,
            zmax=1.0,
            colorscale="RdBu_r",
            colorbar=dict(title="Hệ số r/ρ"),
        )
    )
    return apply_scientific_theme(fig, title, caption, height=560)


def kmeans_elbow_and_silhouette(sweep_df: pd.DataFrame, caption: str = "") -> go.Figure:
    """Tạo đồ thị hai trục cho Khảo sát Khuỷu tay (Quán tính WCSS) và Chỉ số Silhouette."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=sweep_df["k"],
            y=sweep_df["inertia"],
            mode="lines+markers",
            name="Quán tính cụm (WCSS)",
            line=dict(color=PALETTE[0], width=3),
            yaxis="y1",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sweep_df["k"],
            y=sweep_df["silhouette_score"],
            mode="lines+markers",
            name="Chỉ số Silhouette",
            line=dict(color=PALETTE[1], width=3, dash="dot"),
            yaxis="y2",
        )
    )
    fig.update_layout(
        yaxis=dict(title="Quán tính cụm (WCSS)", side="left"),
        yaxis2=dict(title="Chỉ số Silhouette", overlaying="y", side="right", range=[-0.2, 1.0]),
    )
    fig.update_xaxes(title_text="Số lượng cụm (K)", dtick=1)
    return apply_scientific_theme(fig, "Khảo sát Khuỷu tay (Elbow) & Chỉ số Silhouette K-Means", caption)


def pca_scree_plot(variance_df: pd.DataFrame, caption: str = "") -> go.Figure:
    """Tạo biểu đồ Scree phương sai riêng lẻ và cộng dồn của PCA."""
    sub = variance_df.head(20)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=sub["component"],
            y=sub["explained_variance_ratio"] * 100.0,
            name="Phương sai riêng (%)",
            marker_color=PALETTE[0],
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sub["component"],
            y=sub["cumulative_variance_ratio"] * 100.0,
            mode="lines+markers",
            name="Phương sai cộng dồn (%)",
            line=dict(color=PALETTE[3], width=3),
        )
    )
    fig.add_hline(y=90.0, line_dash="dash", line_color=PALETTE[2], annotation_text="Ngưỡng 90%")
    fig.update_xaxes(title_text="Thành phần chính (PC)")
    fig.update_yaxes(title_text="Tỷ lệ phương sai giải thích (%)")
    return apply_scientific_theme(fig, "Biểu đồ Scree Phương sai Giải thích & Cộng dồn PCA", caption)


def pca_scatter_2d_or_3d(
    coords: np.ndarray,
    color_series: pd.Series,
    hover_df: pd.DataFrame | None = None,
    n_dims: int = 2,
    variance_ratios: np.ndarray | None = None,
    title: str = "Phép chiếu PCA",
    caption: str = "",
) -> go.Figure:
    """Tạo biểu đồ phân tán PCA 2D hoặc 3D."""
    df_plot = pd.DataFrame(
        {
            "PC1": coords[:, 0],
            "PC2": coords[:, 1],
            "Nhóm": color_series.astype(str).values,
        }
    )
    if hover_df is not None:
        for col in hover_df.columns:
            df_plot[col] = hover_df[col].values
    pc1_lbl = f"Thành phần PC1 ({variance_ratios[0] * 100:.1f}%)" if variance_ratios is not None else "PC1"
    pc2_lbl = f"Thành phần PC2 ({variance_ratios[1] * 100:.1f}%)" if variance_ratios is not None else "PC2"

    if n_dims == 3 and coords.shape[1] >= 3:
        df_plot["PC3"] = coords[:, 2]
        pc3_lbl = f"Thành phần PC3 ({variance_ratios[2] * 100:.1f}%)" if variance_ratios is not None else "PC3"
        fig = px.scatter_3d(
            df_plot,
            x="PC1",
            y="PC2",
            z="PC3",
            color="Nhóm",
            labels={"PC1": pc1_lbl, "PC2": pc2_lbl, "PC3": pc3_lbl, "Nhóm": "Nhóm"},
            opacity=0.82,
        )
        return apply_scientific_theme(fig, title, caption, height=540)

    fig = px.scatter(
        df_plot,
        x="PC1",
        y="PC2",
        color="Nhóm",
        labels={"PC1": pc1_lbl, "PC2": pc2_lbl, "Nhóm": "Nhóm"},
        opacity=0.85,
    )
    return apply_scientific_theme(fig, title, caption, height=480)


def audio_signal_plots(y: np.ndarray, sr: int) -> dict[str, go.Figure]:
    """Tạo các biểu đồ Dạng sóng, Phổ Log-Mel và MFCC bằng tiếng Việt."""
    import librosa

    times = np.linspace(0, len(y) / sr, num=len(y))
    step = max(1, len(y) // 4000)
    wf_fig = go.Figure(
        go.Scatter(x=times[::step], y=y[::step], mode="lines", line=dict(color=PALETTE[0], width=1.2), name="Biên độ")
    )
    wf_fig.update_xaxes(title_text="Thời gian (giây)")
    wf_fig.update_yaxes(title_text="Biên độ chuẩn hóa")
    apply_scientific_theme(wf_fig, "Dạng sóng Miền thời gian", f"Tần số lấy mẫu: {sr:,} Hz | Số mẫu: {len(y):,}", height=320)

    mel = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=512, n_mels=64)
    mel_db = librosa.power_to_db(mel, ref=np.max)
    hop_times = librosa.frames_to_time(np.arange(mel_db.shape[1]), sr=sr, hop_length=512)
    mel_fig = go.Figure(
        go.Heatmap(z=mel_db, x=hop_times, colorscale="Viridis", colorbar=dict(title="Mức (dB)"))
    )
    mel_fig.update_xaxes(title_text="Thời gian (giây)")
    mel_fig.update_yaxes(title_text="Dải lọc Mel")
    apply_scientific_theme(mel_fig, "Phổ Log-Mel (64 dải tần)", "Cửa sổ Hann (n_fft=2048, bước nhảy=512)", height=360)

    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, n_fft=2048, hop_length=512)
    mfcc_fig = go.Figure(
        go.Heatmap(z=mfcc, x=hop_times[: mfcc.shape[1]], y=[f"MFCC {i}" for i in range(1, 14)], colorscale="RdBu_r", colorbar=dict(title="Hệ số"))
    )
    mfcc_fig.update_xaxes(title_text="Thời gian (giây)")
    mfcc_fig.update_yaxes(title_text="Hệ số Cepstral")
    apply_scientific_theme(mfcc_fig, "Diễn biến Khung MFCC 1–13", "Biểu diễn Cepstral bằng Librosa", height=360)

    return {"waveform": wf_fig, "mel_spectrogram": mel_fig, "mfcc": mfcc_fig}


def research_pipeline_diagram(stages: tuple | list) -> go.Figure:
    """Vẽ sơ đồ quy trình nghiên cứu 10 giai đoạn với trạng thái hoàn thành / đang bị chặn rõ ràng."""
    color_map = {"done": "#14B8A6", "partial": "#F59E0B", "blocked": "#FB7185"}
    group_labels = {
        "done": "SUCCESS · Đã hoàn thành / Đã xác minh",
        "partial": "WARNING · Một phần (Siêu dữ liệu / Minh họa)",
        "blocked": "BLOCKED · Chưa thực hiện trên Audio thật",
    }
    short_names = {
        1: "✓ 1. Metadata<br>MTG-Jamendo",
        2: "✓ 2. Data<br>Validation",
        3: "✓ 3. License<br>Filtering",
        4: "✓ 4. Data<br>Cleaning",
        5: "✕ 5. Audio<br>Extraction",
        6: "◐ 6. Statistical<br>Analysis",
        7: "◐ 7. Visual<br>Analytics",
        8: "✕ 8. Clustering /<br>Classification",
        9: "✕ 9. Model<br>Evaluation",
        10: "◐ 10. Research<br>Conclusions",
    }

    coords: list[tuple[float, float]] = []
    for idx in range(len(stages)):
        if idx < 5:
            coords.append((float(idx + 1), 2.15))
        else:
            coords.append((float(idx - 4), 0.75))

    fig = go.Figure()

    # Đường nối liên tiếp giữa 10 bước quy trình
    for idx in range(len(coords) - 1):
        x0, y0 = coords[idx]
        x1, y1 = coords[idx + 1]
        is_row_jump = idx == 4
        fig.add_trace(
            go.Scatter(
                x=[x0, x1] if not is_row_jump else [x0, x0, x1, x1],
                y=[y0, y1] if not is_row_jump else [y0, 1.45, 1.45, y1],
                mode="lines",
                line=dict(color="rgba(148, 163, 184, 0.45)", width=2, dash="dot" if is_row_jump else "solid"),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    for status_key in ("done", "partial", "blocked"):
        indices = [i for i, stg in enumerate(stages) if stg.status_code == status_key]
        if not indices:
            continue
        fig.add_trace(
            go.Scatter(
                x=[coords[i][0] for i in indices],
                y=[coords[i][1] for i in indices],
                mode="markers+text",
                name=group_labels[status_key],
                text=[short_names.get(stages[i].step_no, stages[i].name) for i in indices],
                textposition="bottom center",
                textfont=dict(size=11, color=TEXT_COLOR),
                marker=dict(
                    size=26,
                    color=color_map[status_key],
                    line=dict(color="#0B1120", width=2),
                    symbol="circle",
                ),
                customdata=[[stages[i].name, stages[i].status_label_vi, stages[i].summary] for i in indices],
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Trạng thái: <b>%{customdata[1]}</b><br>"
                    "%{customdata[2]}<extra></extra>"
                ),
            )
        )

    fig.update_xaxes(visible=False, range=[0.45, 5.55])
    fig.update_yaxes(visible=False, range=[0.1, 2.7])
    apply_scientific_theme(
        fig,
        "Sơ đồ Quy trình Nghiên cứu 10 Giai đoạn — MusicScope AI",
        "Đánh dấu rạch ròi bước đã hoàn thành (xác minh siêu dữ liệu) và bước chưa thể thực hiện do thiếu audio MTG-Jamendo thật",
        height=410,
    )
    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=-0.12, xanchor="center", x=0.5),
        margin=dict(l=20, r=20, t=72, b=64),
    )
    return fig
