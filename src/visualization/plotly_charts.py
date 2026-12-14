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


def linear_regression_scatter_plot(
    obs_df: pd.DataFrame,
    x_col: str,
    y_col: str,
    slope: float,
    intercept: float,
    equation: str,
    r2: float,
    *,
    x_unit: str = "",
    y_unit: str = "",
    caption: str = "",
    title: str = "Hồi quy Tuyến tính (y = ax + b)",
    predicted_point: tuple[float, float, bool] | None = None,
    lang: str = "vi",
) -> go.Figure:
    """Create Dark-Navy scatter plot + fitted OLS regression line + equation annotation."""
    fig = go.Figure()
    x_title = f"{x_col} ({x_unit})" if x_unit else x_col
    y_title = f"{y_col} ({y_unit})" if y_unit else y_col

    roles = obs_df["split_role"].unique().tolist() if "split_role" in obs_df.columns else ["fit"]
    role_colors = {"fit": PALETTE[0], "train": PALETTE[0], "test": PALETTE[3]}
    role_names = (
        {"fit": "Quan sát (Exploratory)", "train": "Tập Train (Fit)", "test": "Tập Test (Eval)"}
        if lang == "vi"
        else {"fit": "Observations (Exploratory)", "train": "Train Set (Fit)", "test": "Test Set (Eval)"}
    )

    for role in roles:
        sub = obs_df[obs_df["split_role"] == role] if "split_role" in obs_df.columns else obs_df
        custom = np.column_stack(
            [
                sub["y_predicted"].to_numpy(),
                sub["residual"].to_numpy(),
            ]
        )
        hover_tmpl = (
            f"<b>{x_col}:</b> %{{x:.4g}}<br>"
            f"<b>{y_col}:</b> %{{y:.4g}}<br>"
            f"<b>ŷ:</b> %{{customdata[0]:.4g}}<br>"
            f"<b>Residual (eᵢ):</b> %{{customdata[1]:.4g}}<extra></extra>"
        )
        fig.add_trace(
            go.Scatter(
                x=sub["x_value"],
                y=sub["y_actual"],
                mode="markers",
                name=role_names.get(str(role), str(role)),
                marker=dict(
                    size=7,
                    color=role_colors.get(str(role), PALETTE[0]),
                    opacity=0.72,
                    line=dict(color="#0B1120", width=0.6),
                ),
                customdata=custom,
                hovertemplate=hover_tmpl,
            )
        )

    x_min = float(obs_df["x_value"].min())
    x_max = float(obs_df["x_value"].max())
    if predicted_point is not None:
        px_val, py_val, is_extrap = predicted_point
        line_lo = min(x_min, px_val)
        line_hi = max(x_max, px_val)
    else:
        line_lo, line_hi = x_min, x_max

    x_line = np.array([line_lo, line_hi], dtype=np.float64)
    y_line = slope * x_line + intercept
    line_lbl = "Đường hồi quy (y = ax + b)" if lang == "vi" else "Regression Line (y = ax + b)"
    fig.add_trace(
        go.Scatter(
            x=x_line,
            y=y_line,
            mode="lines",
            name=line_lbl,
            line=dict(color=PALETTE[4], width=3),
            hovertemplate=f"{equation}<br>X=%{{x:.4g}} -> ŷ=%{{y:.4g}}<extra></extra>",
        )
    )

    if predicted_point is not None:
        px_val, py_val, is_extrap = predicted_point
        p_lbl = (
            ("Điểm dự đoán (Ngoại suy)" if is_extrap else "Điểm dự đoán (Nội suy)")
            if lang == "vi"
            else ("Predicted (Extrapolated)" if is_extrap else "Predicted (In-Range)")
        )
        fig.add_trace(
            go.Scatter(
                x=[px_val],
                y=[py_val],
                mode="markers",
                name=p_lbl,
                marker=dict(
                    size=13,
                    symbol="diamond",
                    color="#FB7185" if is_extrap else "#10B981",
                    line=dict(color="#F8FAFC", width=1.5),
                ),
                hovertemplate=f"<b>{p_lbl}</b><br>X=%{{x:.4g}}<br>ŷ=%{{y:.4g}}<extra></extra>",
            )
        )

    fig.add_annotation(
        xref="paper",
        yref="paper",
        x=0.02,
        y=0.98,
        xanchor="left",
        yanchor="top",
        text=f"<b>{equation}</b><br>R² = {r2:.4f}",
        showarrow=False,
        align="left",
        bgcolor="rgba(15, 23, 42, 0.88)",
        bordercolor="rgba(34, 211, 238, 0.45)",
        borderwidth=1,
        borderpad=6,
        font=dict(size=12, color="#F8FAFC"),
    )
    fig.update_xaxes(title_text=x_title)
    fig.update_yaxes(title_text=y_title)
    apply_scientific_theme(fig, title, caption, height=470)
    fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5))
    return fig


def linear_regression_residual_plots(
    obs_df: pd.DataFrame,
    residual_mean: float,
    *,
    y_col: str,
    caption: str = "",
    lang: str = "vi",
) -> tuple[go.Figure, go.Figure]:
    """Create residual scatter plot (vs predicted y_hat) and residual histogram."""
    fig_scat = go.Figure()
    roles = obs_df["split_role"].unique().tolist() if "split_role" in obs_df.columns else ["fit"]
    role_colors = {"fit": PALETTE[2], "train": PALETTE[0], "test": PALETTE[3]}
    role_names = (
        {"fit": "Phần dư (eᵢ = yᵢ - ŷᵢ)", "train": "Phần dư Train", "test": "Phần dư Test"}
        if lang == "vi"
        else {"fit": "Residuals (eᵢ = yᵢ - ŷᵢ)", "train": "Train Residuals", "test": "Test Residuals"}
    )

    for role in roles:
        sub = obs_df[obs_df["split_role"] == role] if "split_role" in obs_df.columns else obs_df
        fig_scat.add_trace(
            go.Scatter(
                x=sub["y_predicted"],
                y=sub["residual"],
                mode="markers",
                name=role_names.get(str(role), str(role)),
                marker=dict(size=6.5, color=role_colors.get(str(role), PALETTE[2]), opacity=0.72),
                hovertemplate="ŷ: %{x:.4g}<br>Residual (eᵢ): %{y:.4g}<extra></extra>",
            )
        )

    fig_scat.add_hline(
        y=0.0,
        line_dash="dash",
        line_color="#F59E0B",
        annotation_text="residual = 0",
        annotation_position="top right",
    )
    fig_scat.add_hline(
        y=residual_mean,
        line_dash="dot",
        line_color="#22D3EE",
    )
    fig_scat.update_xaxes(title_text=(f"Giá trị dự đoán ŷ ({y_col})" if lang == "vi" else f"Fitted Values ŷ ({y_col})"))
    fig_scat.update_yaxes(title_text=("Phần dư (eᵢ = yᵢ - ŷᵢ)" if lang == "vi" else "Residual (eᵢ = yᵢ - ŷᵢ)"))
    apply_scientific_theme(
        fig_scat,
        "Biểu đồ Phần dư Theo Giá trị Dự đoán" if lang == "vi" else "Residuals vs Fitted Values",
        caption,
        height=400,
    )

    fig_hist = px.histogram(
        obs_df,
        x="residual",
        color="split_role" if ("split_role" in obs_df.columns and len(roles) > 1) else None,
        nbins=32,
        opacity=0.8,
        color_discrete_map=role_colors,
        labels={"residual": ("Phần dư (eᵢ)" if lang == "vi" else "Residual (eᵢ)")},
    )
    fig_hist.add_vline(x=0.0, line_dash="dash", line_color="#F59E0B")
    fig_hist.update_xaxes(title_text=("Phần dư (eᵢ = yᵢ - ŷᵢ)" if lang == "vi" else "Residual (eᵢ = yᵢ - ŷᵢ)"))
    fig_hist.update_yaxes(title_text=("Số quan sát" if lang == "vi" else "Count"))
    apply_scientific_theme(
        fig_hist,
        "Phân bố Phần dư (Residual Distribution)" if lang == "vi" else "Residual Distribution",
        caption,
        height=400,
    )
    return fig_scat, fig_hist
