"""
charts.py
=========
Reusable Plotly chart builders, all pre-styled to match the dark cosmic
theme (transparent backgrounds, neon palette, consistent fonts) so every
page in the app looks visually consistent.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

PLOT_FONT = dict(family="Space Grotesk, sans-serif", color="#D8E4F0", size=13)
PAPER_BG = "rgba(0,0,0,0)"
PLOT_BG = "rgba(0,0,0,0)"
GRID_COLOR = "rgba(255,255,255,0.06)"

EFFICIENCY_COLORS = {"High": "#00E5A8", "Medium": "#FFB547", "Low": "#FF4D6D"}
MODE_COLORS = {"Active": "#3DD9D6", "Idle": "#8C8FFF", "Maintenance": "#FF8A5B"}
SEQUENTIAL_SCALE = ["#0D1B3D", "#143A5C", "#1C6B7A", "#2BAFA8", "#3DD9D6", "#9FF7E5"]


def _base_layout(fig: go.Figure, height: int = 380, title: str = "") -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(family="Orbitron, sans-serif", size=15, color="#EAF2FF")) if title else None,
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        font=PLOT_FONT,
        height=height,
        margin=dict(l=10, r=10, t=50 if title else 20, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#D8E4F0")),
        hoverlabel=dict(bgcolor="#12182E", font_color="#EAF2FF", bordercolor="#3DD9D6"),
    )
    fig.update_xaxes(showgrid=True, gridcolor=GRID_COLOR, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor=GRID_COLOR, zeroline=False)
    return fig


def donut_efficiency(df: pd.DataFrame, title: str = "Efficiency Status Distribution") -> go.Figure:
    counts = df["Efficiency_Status"].value_counts().reindex(["High", "Medium", "Low"]).fillna(0)
    fig = go.Figure(
        go.Pie(
            labels=counts.index,
            values=counts.values,
            hole=0.62,
            marker=dict(colors=[EFFICIENCY_COLORS.get(k, "#888") for k in counts.index],
                        line=dict(color="#060A18", width=2)),
            textinfo="label+percent",
            textfont=dict(color="#EAF2FF", size=13),
        )
    )
    fig.add_annotation(text="EFFICIENCY", showarrow=False, font=dict(size=13, color="#93A4C3"), y=0.5)
    return _base_layout(fig, height=340, title=title)


def line_trend(ts: pd.DataFrame, x: str, y: str, title: str, color: str = "#3DD9D6") -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            x=ts[x], y=ts[y], mode="lines",
            line=dict(color=color, width=2.4),
            fill="tozeroy", fillcolor=color.replace(")", ", 0.08)").replace("rgb", "rgba") if "rgb" in color else None,
        )
    )
    fig.update_traces(line_shape="spline")
    return _base_layout(fig, title=title)


def grouped_bar(df: pd.DataFrame, x: str, y: str, color: str, title: str,
                 color_map: dict = None, barmode: str = "group") -> go.Figure:
    fig = px.bar(df, x=x, y=y, color=color, barmode=barmode,
                 color_discrete_map=color_map or {})
    fig.update_traces(marker_line_width=0)
    return _base_layout(fig, title=title)


def scatter_correlation(df: pd.DataFrame, x: str, y: str, color: str, title: str) -> go.Figure:
    fig = px.scatter(
        df.sample(min(4000, len(df)), random_state=42), x=x, y=y, color=color,
        color_discrete_map=EFFICIENCY_COLORS if color == "Efficiency_Status" else None,
        opacity=0.55,
    )
    fig.update_traces(marker=dict(size=6, line=dict(width=0)))
    return _base_layout(fig, title=title)


def heatmap_correlation(corr: pd.DataFrame, title: str = "Cross-Metric Correlation Matrix") -> go.Figure:
    fig = go.Figure(
        go.Heatmap(
            z=corr.values, x=corr.columns, y=corr.index,
            colorscale=SEQUENTIAL_SCALE, zmin=-1, zmax=1,
            text=corr.values.round(2), texttemplate="%{text}",
            textfont=dict(size=10, color="#EAF2FF"),
            colorbar=dict(thickness=14, outlinewidth=0),
        )
    )
    fig.update_xaxes(tickangle=45)
    return _base_layout(fig, height=480, title=title)


def horizontal_bar(df: pd.DataFrame, x: str, y: str, title: str, color: str = "#3DD9D6") -> go.Figure:
    fig = px.bar(df, x=x, y=y, orientation="h", color_discrete_sequence=[color])
    fig.update_traces(marker_line_width=0)
    fig.update_yaxes(autorange="reversed")
    return _base_layout(fig, title=title)


def gauge_health(value: float, title: str = "Avg Machine Health Index") -> go.Figure:
    color = "#00E5A8" if value >= 65 else ("#FFB547" if value >= 40 else "#FF4D6D")
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number=dict(suffix=" / 100", font=dict(color="#EAF2FF", family="Orbitron")),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor="#93A4C3"),
            bar=dict(color=color, thickness=0.3),
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            steps=[
                {"range": [0, 40], "color": "rgba(255,77,109,0.15)"},
                {"range": [40, 65], "color": "rgba(255,181,71,0.15)"},
                {"range": [65, 100], "color": "rgba(0,229,168,0.15)"},
            ],
        ),
    ))
    return _base_layout(fig, height=260, title=title)


def box_by_category(df: pd.DataFrame, x: str, y: str, title: str, color_map: dict = None) -> go.Figure:
    fig = px.box(df, x=x, y=y, color=x, color_discrete_map=color_map or {})
    fig.update_layout(showlegend=False)
    return _base_layout(fig, title=title)
