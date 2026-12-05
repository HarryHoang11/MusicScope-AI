"""Biểu đồ Plotly Dark-Navy tiếng Việt đầy đủ chú thích, đơn vị và nguồn gốc cho trang Listener Trends."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.visualization.plotly_charts import CARD_BG, PALETTE, TEXT_COLOR, apply_scientific_theme


def genre_preference_bar_and_donut(counts_df: pd.DataFrame, status_label: str) -> tuple[go.Figure, go.Figure]:
    """Tạo Bar Chart và Donut Chart sở thích thể loại có nhãn nguồn gốc rõ ràng."""
    bar_fig = px.bar(
        counts_df.sort_values("Số lượt chọn", ascending=True),
        x="Số lượt chọn",
        y="Thể loại",
        orientation="h",
        text_auto=True,
        color="Số lượt chọn",
        color_continuous_scale="Tealgrn",
    )
    bar_fig.update_layout(coloraxis_showscale=False)
    bar_fig.update_xaxes(title_text="Số lượt lựa chọn tự báo cáo (lượt)")
    bar_fig.update_yaxes(title_text="Thể loại âm nhạc")
    apply_scientific_theme(
        bar_fig,
        "Phân bố Sở thích Thể loại Âm nhạc (Bar Chart)",
        f"Nguồn: Khảo sát mô phỏng UI | Trạng thái: {status_label} | Đơn vị: lượt | Cách đọc: thanh dài biểu thị tỷ lệ chọn cao hơn",
    )

    donut_fig = px.pie(
        counts_df,
        names="Thể loại",
        values="Số lượt chọn",
        hole=0.52,
        color_discrete_sequence=PALETTE,
    )
    donut_fig.update_traces(textposition="inside", textinfo="percent+label")
    apply_scientific_theme(
        donut_fig,
        "Tỷ trọng Sở thích Thể loại (Donut Chart)",
        f"Nguồn: Khảo sát mô phỏng UI | Trạng thái: {status_label} | Đơn vị: phần trăm (%) | Cách đọc: diện tích cung phản ánh tỷ trọng lựa chọn",
    )
    return bar_fig, donut_fig


def cohort_stacked_bar_chart(cohort_df: pd.DataFrame, status_label: str) -> go.Figure:
    """Biểu đồ cột xếp chồng (Stacked Bar) so sánh sở thích thể loại theo nhóm tham gia."""
    fig = px.bar(
        cohort_df,
        x="Nhóm tham gia",
        y="Số lượt chọn",
        color="Thể loại",
        barmode="stack",
        text_auto=True,
        color_discrete_sequence=PALETTE,
    )
    fig.update_xaxes(title_text="Nhóm người tham gia khảo sát (ẩn danh)")
    fig.update_yaxes(title_text="Số lượt chọn thể loại (lượt)")
    return apply_scientific_theme(
        fig,
        "So sánh Sở thích Thể loại Theo Nhóm Tham gia (Stacked Bar)",
        f"Nguồn: Khảo sát mô phỏng UI | Trạng thái: {status_label} | Đơn vị: lượt chọn | Cách đọc: chiều cao từng đoạn màu cho biết mức ưu tiên trong mỗi nhóm",
    )


def listening_time_heatmap(heatmap_df: pd.DataFrame, status_label: str) -> go.Figure:
    """Bản đồ nhiệt tần suất nghe nhạc theo Ngày trong tuần x Khung giờ (0-23h)."""
    fig = go.Figure(
        data=go.Heatmap(
            z=heatmap_df.values,
            x=[f"{h:02d}h" for h in heatmap_df.columns],
            y=list(heatmap_df.index),
            colorscale="YlGnBu",
            colorbar=dict(title="Số phiên"),
        )
    )
    fig.update_xaxes(title_text="Khung giờ trong ngày (00h–23h)")
    fig.update_yaxes(title_text="Ngày trong tuần")
    return apply_scientific_theme(
        fig,
        "Bản đồ nhiệt Thời gian Nghe nhạc Theo Giờ & Thứ (Heatmap)",
        f"Nguồn: Nhật ký phiên nghe mô phỏng UI | Trạng thái: {status_label} | Đơn vị: số phiên | Cách đọc: ô màu sáng hơn chỉ mật độ nghe cao hơn",
        height=400,
    )


def weekly_listening_chart(weekly_df: pd.DataFrame, status_label: str) -> go.Figure:
    """Biểu đồ thói quen nghe nhạc theo ngày trong tuần."""
    fig = px.bar(
        weekly_df,
        x="Ngày trong tuần",
        y="Tổng phút nghe",
        text_auto=".0f",
        hover_data=["Số phiên nghe"],
        color="Tổng phút nghe",
        color_continuous_scale="Blues",
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_xaxes(title_text="Ngày trong tuần")
    fig.update_yaxes(title_text="Tổng thời lượng nghe (phút)")
    return apply_scientific_theme(
        fig,
        "Xu hướng Thời lượng Nghe nhạc Theo Tuần",
        f"Nguồn: Phiên nghe mô phỏng UI | Trạng thái: {status_label} | Đơn vị: phút & phiên | Cách đọc: cột cao thể hiện ngày có tổng thời lượng lớn hơn",
    )


def duration_distribution_chart(duration_df: pd.DataFrame, status_label: str) -> go.Figure:
    """Biểu đồ phân bố thời lượng nghe trung bình hàng ngày (phút)."""
    fig = px.histogram(
        duration_df,
        x="Thời lượng nghe (phút/ngày)",
        nbins=20,
        marginal="box",
        color_discrete_sequence=[PALETTE[0]],
    )
    fig.update_xaxes(title_text="Thời lượng nghe tự báo cáo (phút/ngày)")
    fig.update_yaxes(title_text="Số lượng người tham gia")
    return apply_scientific_theme(
        fig,
        "Phân bố Thời lượng Nghe nhạc Hàng ngày",
        f"Nguồn: Khảo sát mô phỏng UI | Trạng thái: {status_label} | Đơn vị: phút/ngày | Cách đọc: cột cao nhất chỉ khoảng thời lượng phổ biến",
    )


def mood_genre_heatmap(mood_genre_df: pd.DataFrame, status_label: str) -> go.Figure:
    """Bản đồ nhiệt đối chiếu Tâm trạng Tự báo cáo x Thể loại (chỉ mô tả đồng xuất hiện)."""
    fig = go.Figure(
        data=go.Heatmap(
            z=mood_genre_df.values,
            x=list(mood_genre_df.columns),
            y=list(mood_genre_df.index),
            text=mood_genre_df.values,
            texttemplate="%{text}",
            colorscale="PuBu",
            colorbar=dict(title="Lượt chọn"),
        )
    )
    fig.update_xaxes(title_text="Thể loại lựa chọn")
    fig.update_yaxes(title_text="Tâm trạng tự báo cáo (chủ quan)")
    return apply_scientific_theme(
        fig,
        "Liên hệ Tự báo cáo giữa Tâm trạng & Thể loại",
        f"Nguồn: Khảo sát mô phỏng UI | Trạng thái: {status_label} | Đơn vị: lượt | Cách đọc: giá trị lớn thể hiện đồng xuất hiện, KHÔNG kết luận nhân quả",
        height=420,
    )


def listener_segmentation_scatter(
    points_df: pd.DataFrame,
    variance_ratio: np.ndarray,
    method_label: str,
    status_label: str,
) -> go.Figure:
    """Biểu đồ phân tán 2D không gian PCA các phân khúc người nghe ẩn danh."""
    fig = px.scatter(
        points_df,
        x="PC1",
        y="PC2",
        color="Nhóm người nghe",
        hover_data=["Thể loại ưa thích", "Tần suất nghe", "Thời lượng TB (phút)", "Độ đa dạng thể loại"],
        color_discrete_sequence=PALETTE,
        opacity=0.88,
    )
    fig.update_xaxes(title_text=f"Thành phần chính PC1 ({variance_ratio[0] * 100:.1f}% phương sai)")
    fig.update_yaxes(title_text=f"Thành phần chính PC2 ({variance_ratio[1] * 100:.1f}% phương sai)")
    return apply_scientific_theme(
        fig,
        f"Phân khúc Người nghe Ẩn danh ({method_label}) trên Không gian PCA 2D",
        f"Nguồn: Hành vi mô phỏng UI (0 PII) | Trạng thái: {status_label} | Đơn vị: tọa độ PC chuẩn hóa | Cách đọc: điểm gần nhau có hành vi tương đồng",
        height=470,
    )


def music_trend_over_time_chart(monthly_df: pd.DataFrame, status_label: str, forecast_status: str) -> go.Figure:
    """Biểu đồ biến động tỷ trọng thể loại theo thời gian kèm trạng thái dự báo minh bạch."""
    fig = px.line(
        monthly_df,
        x="Tháng",
        y="Tỷ trọng (%)",
        color="Thể loại",
        markers=True,
        hover_data=["Số phiên"],
        color_discrete_sequence=PALETTE,
    )
    fig.update_xaxes(title_text="Mốc thời gian (Năm–Tháng)")
    fig.update_yaxes(title_text="Tỷ trọng phiên nghe (%)")
    return apply_scientific_theme(
        fig,
        "Xu hướng Biến động Sở thích Thể loại Theo Thời gian",
        f"Nguồn: Phiên nghe mô phỏng UI | Trạng thái: {status_label} | Dự báo: {forecast_status} | Đơn vị: % theo tháng",
        height=450,
    )
