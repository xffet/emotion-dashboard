from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLUMN_LABEL_MAP = {
    "date": "日期",
    "indicator_name": "指标名称",
    "display_value": "当日值",
    "formula": "计算方式",
    "description": "指标说明",
    "sample_count": "样本数",
    "value": "原始值",
}


def format_number(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "-"
    magnitude = abs(float(value))
    if magnitude >= 1:
        return f"{value:.2f}"
    return f"{value:.4f}"


def format_signed_percent(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "-"
    return f"{float(value):+.2%}"


def format_ratio_percent(value: float | int | None) -> str:
    if value is None or pd.isna(value):
        return "-"
    return f"{float(value):.2%}"


def relabel_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {column: COLUMN_LABEL_MAP[column] for column in df.columns if column in COLUMN_LABEL_MAP}
    return df.rename(columns=rename_map)


def build_indicator_heatmap(indicator_history_df: pd.DataFrame) -> go.Figure:
    pivot_df = indicator_history_df.pivot_table(index="indicator_name", columns="date", values="value", aggfunc="mean")
    figure = go.Figure(
        data=go.Heatmap(
            z=pivot_df.values,
            x=pivot_df.columns,
            y=pivot_df.index,
            colorscale="RdYlBu_r",
            hovertemplate="日期=%{x|%Y-%m-%d}<br>指标=%{y}<br>原始值=%{z:.4f}<extra></extra>",
            colorbar=dict(title="原始值"),
        )
    )
    figure.update_layout(title="关键指标历史热力图", height=420, margin=dict(l=30, r=20, t=50, b=20))
    return figure


def build_indicator_line_chart(indicator_history_df: pd.DataFrame, title: str) -> go.Figure:
    figure = go.Figure(
        data=[go.Scatter(
            x=indicator_history_df["date"],
            y=indicator_history_df["value"],
            mode="lines",
            line=dict(color="#475569", width=2),
            hovertemplate="日期=%{x|%Y-%m-%d}<br>原始值=%{y:.4f}<extra></extra>",
            name="原始值",
        )]
    )
    figure.update_layout(title=title, height=320, margin=dict(l=20, r=20, t=50, b=20))
    return figure


def build_histogram(indicator_history_df: pd.DataFrame, title: str) -> go.Figure:
    figure = px.histogram(
        indicator_history_df,
        x="value",
        nbins=24,
        color_discrete_sequence=["#475569"],
        title=title,
    )
    figure.update_layout(height=320, margin=dict(l=20, r=20, t=50, b=20), showlegend=False)
    return figure
