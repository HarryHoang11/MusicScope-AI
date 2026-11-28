"""Interactive Plotly chart builders styled for Modern Scientific Analytics Dashboard."""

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
    """Apply consistent dark-navy scientific typography, spacing, and subtle gridlines."""
    full_title = f"{title}<br><sup>{caption}</sup>" if caption else title
    fig.update_layout(
        title=dict(text=full_title, font=dict(size=16, color=TEXT_COLOR)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=CARD_BG,
        font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT_COLOR, size=12),
        colorway=PALETTE,
        height=height,
        margin=dict(l=48, r=24, t=72 if caption else 56, b=48),
        legend=dict(bgcolor="rgba(17,24,39,0.7)", bordercolor="rgba(148,163,184,0.2)", borderwidth=1),
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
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
    """Create vertical or horizontal bar chart with consistent scientific styling."""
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
    """Create interactive histogram, boxplot, or violin plot for an audio feature."""
    if kind == "boxplot":
        fig = px.box(df, y=feature_col, x=group_col, color=group_col, points="outliers")
    elif kind == "violin":
        fig = px.violin(df, y=feature_col, x=group_col, color=group_col, box=True, points="outliers")
    else:
        fig = px.histogram(df, x=feature_col, color=group_col, marginal="box", nbins=35, opacity=0.82)
        fig.update_xaxes(title_text=f"{feature_col} ({unit})")
        fig.update_yaxes(title_text="Track Count")
        return apply_scientific_theme(fig, f"Distribution of {feature_col}", caption)

    fig.update_yaxes(title_text=f"{feature_col} ({unit})")
    return apply_scientific_theme(fig, f"{kind.title()} of {feature_col}", caption)


def correlation_heatmap(corr_df: pd.DataFrame, title: str, caption: str = "") -> go.Figure:
    """Create interactive diverging correlation matrix heatmap."""
    fig = go.Figure(
        data=go.Heatmap(
            z=corr_df.values,
            x=list(corr_df.columns),
            y=list(corr_df.index),
            zmin=-1.0,
            zmax=1.0,
            colorscale="RdBu_r",
            colorbar=dict(title="r"),
        )
    )
    return apply_scientific_theme(fig, title, caption, height=560)


def kmeans_elbow_and_silhouette(sweep_df: pd.DataFrame, caption: str = "") -> go.Figure:
    """Create dual-metric Plotly curve for Elbow (Inertia) and Silhouette Score."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=sweep_df["k"],
            y=sweep_df["inertia"],
            mode="lines+markers",
            name="Inertia (WCSS)",
            line=dict(color=PALETTE[0], width=3),
            yaxis="y1",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sweep_df["k"],
            y=sweep_df["silhouette_score"],
            mode="lines+markers",
            name="Silhouette Score",
            line=dict(color=PALETTE[1], width=3, dash="dot"),
            yaxis="y2",
        )
    )
    fig.update_layout(
        yaxis=dict(title="Inertia (WCSS)", side="left"),
        yaxis2=dict(title="Silhouette Score", overlaying="y", side="right", range=[-0.2, 1.0]),
    )
    fig.update_xaxes(title_text="Number of Clusters (K)", dtick=1)
    return apply_scientific_theme(fig, "K-Means Elbow & Silhouette Survey", caption)


def pca_scree_plot(variance_df: pd.DataFrame, caption: str = "") -> go.Figure:
    """Create PCA Scree + Cumulative Explained Variance interactive plot."""
    sub = variance_df.head(20)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=sub["component"],
            y=sub["explained_variance_ratio"] * 100.0,
            name="Individual Variance (%)",
            marker_color=PALETTE[0],
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sub["component"],
            y=sub["cumulative_variance_ratio"] * 100.0,
            mode="lines+markers",
            name="Cumulative Variance (%)",
            line=dict(color=PALETTE[3], width=3),
        )
    )
    fig.add_hline(y=90.0, line_dash="dash", line_color=PALETTE[2], annotation_text="90% Threshold")
    fig.update_xaxes(title_text="Principal Component")
    fig.update_yaxes(title_text="Explained Variance (%)")
    return apply_scientific_theme(fig, "PCA Explained Variance & Cumulative Scree Plot", caption)


def pca_scatter_2d_or_3d(
    coords: np.ndarray,
    color_series: pd.Series,
    hover_df: pd.DataFrame | None = None,
    n_dims: int = 2,
    variance_ratios: np.ndarray | None = None,
    title: str = "PCA Projection",
    caption: str = "",
) -> go.Figure:
    """Create 2D or 3D PCA projection scatter plot."""
    df_plot = pd.DataFrame(
        {
            "PC1": coords[:, 0],
            "PC2": coords[:, 1],
            "Group": color_series.astype(str).values,
        }
    )
    if hover_df is not None:
        for col in hover_df.columns:
            df_plot[col] = hover_df[col].values
    pc1_lbl = f"PC1 ({variance_ratios[0] * 100:.1f}%)" if variance_ratios is not None else "PC1"
    pc2_lbl = f"PC2 ({variance_ratios[1] * 100:.1f}%)" if variance_ratios is not None else "PC2"

    if n_dims == 3 and coords.shape[1] >= 3:
        df_plot["PC3"] = coords[:, 2]
        pc3_lbl = f"PC3 ({variance_ratios[2] * 100:.1f}%)" if variance_ratios is not None else "PC3"
        fig = px.scatter_3d(
            df_plot,
            x="PC1",
            y="PC2",
            z="PC3",
            color="Group",
            labels={"PC1": pc1_lbl, "PC2": pc2_lbl, "PC3": pc3_lbl},
            opacity=0.82,
        )
        return apply_scientific_theme(fig, title, caption, height=540)

    fig = px.scatter(
        df_plot,
        x="PC1",
        y="PC2",
        color="Group",
        labels={"PC1": pc1_lbl, "PC2": pc2_lbl},
        opacity=0.85,
    )
    return apply_scientific_theme(fig, title, caption, height=480)


def audio_signal_plots(y: np.ndarray, sr: int) -> dict[str, go.Figure]:
    """Generate interactive Waveform, Mel Spectrogram, and MFCC Plotly figures."""
    import librosa

    times = np.linspace(0, len(y) / sr, num=len(y))
    step = max(1, len(y) // 4000)
    wf_fig = go.Figure(
        go.Scatter(x=times[::step], y=y[::step], mode="lines", line=dict(color=PALETTE[0], width=1.2), name="Amplitude")
    )
    wf_fig.update_xaxes(title_text="Time (s)")
    wf_fig.update_yaxes(title_text="Normalized Amplitude")
    apply_scientific_theme(wf_fig, "Time-Domain Waveform", f"Sample rate: {sr} Hz | Samples: {len(y):,}", height=320)

    mel = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=512, n_mels=64)
    mel_db = librosa.power_to_db(mel, ref=np.max)
    hop_times = librosa.frames_to_time(np.arange(mel_db.shape[1]), sr=sr, hop_length=512)
    mel_fig = go.Figure(
        go.Heatmap(z=mel_db, x=hop_times, colorscale="Viridis", colorbar=dict(title="dB"))
    )
    mel_fig.update_xaxes(title_text="Time (s)")
    mel_fig.update_yaxes(title_text="Mel Filter Bank Bin")
    apply_scientific_theme(mel_fig, "Log-Mel Spectrogram (64 bands)", "Window: Hann (n_fft=2048, hop=512)", height=360)

    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13, n_fft=2048, hop_length=512)
    mfcc_fig = go.Figure(
        go.Heatmap(z=mfcc, x=hop_times[: mfcc.shape[1]], y=[f"MFCC {i}" for i in range(1, 14)], colorscale="RdBu_r")
    )
    mfcc_fig.update_xaxes(title_text="Time (s)")
    mfcc_fig.update_yaxes(title_text="Cepstral Coefficient")
    apply_scientific_theme(mfcc_fig, "MFCC 1-13 Frame Trajectory", "Librosa cepstral representation", height=360)

    return {"waveform": wf_fig, "mel_spectrogram": mel_fig, "mfcc": mfcc_fig}
