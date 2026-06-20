"""
production_quality.py
======================
Module 3: Production & Quality Panel
    - Production speed vs defect rate
    - Error frequency visualizations
"""

import streamlit as st
import pandas as pd

from src.utils import data_engine as de
from src.utils import charts
from src.utils.theme import section_header


def render(df: pd.DataFrame) -> None:
    section_header(
        "Module 03",
        "📦 Production & Quality Panel",
        "Diagnosing production throughput, quality bottlenecks, and operational error patterns.",
    )

    if df.empty:
        st.warning("No data matches the current filters. Adjust the sidebar filters to see results.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg Production Speed", f"{df['Production_Speed_units_per_hr'].mean():.0f} u/hr")
    c2.metric("Avg Defect Rate", f"{df['Quality_Control_Defect_Rate_%'].mean():.2f}%")
    c3.metric("Avg Error Rate", f"{df['Error_Rate_%'].mean():.2f}%")
    c4.metric("Avg Defect Density", f"{df['Defect_Density_Score'].mean():.2f}")

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            charts.scatter_correlation(
                df, "Production_Speed_units_per_hr", "Quality_Control_Defect_Rate_%",
                "Efficiency_Status", "Production Speed vs Defect Rate",
            ),
            width="stretch",
        )
    with col2:
        st.plotly_chart(
            charts.scatter_correlation(
                df, "Vibration_Hz", "Error_Rate_%",
                "Efficiency_Status", "Vibration vs Error Rate",
            ),
            width="stretch",
        )

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    st.markdown("**Error Frequency by Machine & Operation Mode**")
    mode_view = st.radio("Group error rate by:", ["Machine", "Operation Mode", "Shift"], horizontal=True)
    group_col = {"Machine": "Machine_Label", "Operation Mode": "Operation_Mode", "Shift": "Shift"}[mode_view]

    err_agg = df.groupby(group_col)["Error_Rate_%"].mean().reset_index().sort_values("Error_Rate_%", ascending=False)
    if group_col == "Machine_Label":
        err_agg = err_agg.head(20)
    color_map = charts.MODE_COLORS if group_col == "Operation_Mode" else None
    st.plotly_chart(
        charts.grouped_bar(err_agg, group_col, "Error_Rate_%", group_col,
                            f"Average Error Rate by {mode_view}", color_map=color_map),
        width="stretch",
    )

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    st.markdown("**Underperforming Machines (lowest avg production speed)**")
    underperf = df.groupby("Machine_Label")["Production_Speed_units_per_hr"].mean().reset_index().sort_values(
        "Production_Speed_units_per_hr"
    ).head(10)
    st.plotly_chart(
        charts.horizontal_bar(underperf, "Production_Speed_units_per_hr", "Machine_Label",
                               "Bottom 10 Machines — Avg Production Speed", color="#FF8A5B"),
        width="stretch",
    )
