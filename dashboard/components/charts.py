"""
PolicyPulse — Charts Component
Plotly chart factory with consistent dark theme styling.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np


# --- Consistent Theme ---
CHART_TEMPLATE = "plotly_dark"

COLOR_PALETTE = [
    "#3B82F6", "#14B8A6", "#F59E0B", "#6366F1", "#F43F5E",
    "#10B981", "#8B5CF6", "#EC4899", "#06B6D4", "#EAB308",
]

RISK_COLORS = {"Low": "#10B981", "Medium": "#F59E0B", "High": "#F43F5E"}
SENTIMENT_COLORS = {"positive": "#10B981", "neutral": "#94A3B8", "negative": "#F43F5E"}

LAYOUT_DEFAULTS = dict(
    template=CHART_TEMPLATE,
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#94A3B8"),
    margin=dict(l=40, r=40, t=50, b=40),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
    ),
)


def line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    title: str = "",
    y_label: str = "",
) -> go.Figure:
    """Multi-line trend chart."""
    fig = px.line(
        df, x=x, y=y, color=color, title=title,
        color_discrete_sequence=COLOR_PALETTE,
    )
    fig.update_layout(**LAYOUT_DEFAULTS, yaxis_title=y_label)
    fig.update_traces(line=dict(width=2.5))
    return fig


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    title: str = "",
    orientation: str = "v",
    barmode: str = "group",
) -> go.Figure:
    """Grouped/stacked bar chart."""
    fig = px.bar(
        df, x=x, y=y, color=color, title=title,
        barmode=barmode, orientation=orientation,
        color_discrete_sequence=COLOR_PALETTE,
    )
    fig.update_layout(**LAYOUT_DEFAULTS)
    return fig


def heatmap(
    df: pd.DataFrame,
    x: str,
    y: str,
    z: str,
    title: str = "",
    colorscale: str = "Viridis",
) -> go.Figure:
    """2D heatmap."""
    pivot = df.pivot_table(index=y, columns=x, values=z, aggfunc="mean")
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=colorscale,
        colorbar=dict(title=z),
    ))
    fig.update_layout(**LAYOUT_DEFAULTS, title=title)
    return fig


def scatter_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str | None = None,
    size: str | None = None,
    title: str = "",
    trendline: str | None = "ols",
) -> go.Figure:
    """Scatter plot with optional trendline."""
    fig = px.scatter(
        df, x=x, y=y, color=color, size=size, title=title,
        trendline=trendline,
        color_discrete_sequence=COLOR_PALETTE,
    )
    fig.update_layout(**LAYOUT_DEFAULTS)
    return fig


def pie_chart(
    df: pd.DataFrame,
    names: str,
    values: str,
    title: str = "",
    hole: float = 0.45,
) -> go.Figure:
    """Donut chart."""
    fig = px.pie(
        df, names=names, values=values, title=title, hole=hole,
        color_discrete_sequence=COLOR_PALETTE,
    )
    fig.update_layout(**LAYOUT_DEFAULTS)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig


def stacked_area(
    df: pd.DataFrame,
    x: str,
    y_cols: list[str],
    title: str = "",
    labels: dict | None = None,
) -> go.Figure:
    """Stacked area chart for topic/sentiment distribution over time."""
    fig = go.Figure()
    for i, col in enumerate(y_cols):
        fig.add_trace(go.Scatter(
            x=df[x],
            y=df[col],
            name=labels.get(col, col) if labels else col,
            mode="lines",
            stackgroup="one",
            line=dict(width=0.5, color=COLOR_PALETTE[i % len(COLOR_PALETTE)]),
            fillcolor=COLOR_PALETTE[i % len(COLOR_PALETTE)],
        ))
    fig.update_layout(**LAYOUT_DEFAULTS, title=title)
    return fig


def risk_distribution_chart(risk_counts: dict, title: str = "Risk Distribution") -> go.Figure:
    """Horizontal bar chart showing risk category distribution."""
    categories = ["Low", "Medium", "High"]
    values = [risk_counts.get(cat, 0) for cat in categories]
    colors = [RISK_COLORS[cat] for cat in categories]

    fig = go.Figure(go.Bar(
        x=values,
        y=categories,
        orientation="h",
        marker_color=colors,
        text=values,
        textposition="auto",
    ))
    fig.update_layout(**LAYOUT_DEFAULTS, title=title, showlegend=False)
    return fig


def sentiment_gauge(avg_sentiment: float, title: str = "Overall Sentiment") -> go.Figure:
    """Gauge chart for average sentiment score."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=avg_sentiment,
        title=dict(text=title, font=dict(size=16, color="#94A3B8")),
        gauge=dict(
            axis=dict(range=[-1, 1], tickwidth=1, tickcolor="#64748B"),
            bar=dict(color="#6366F1"),
            bgcolor="rgba(0,0,0,0)",
            steps=[
                dict(range=[-1, -0.15], color="rgba(244, 63, 94, 0.3)"),
                dict(range=[-0.15, 0.15], color="rgba(148, 163, 184, 0.2)"),
                dict(range=[0.15, 1], color="rgba(16, 185, 129, 0.3)"),
            ],
        ),
        number=dict(font=dict(color="#E2E8F0")),
    ))
    fig.update_layout(**LAYOUT_DEFAULTS, height=300)
    return fig
