"""
machine_health.py
==================
Module 2: Machine Health Dashboard
    - Machine-wise sensor trends
    - Health scorecards
"""

import streamlit as st
import pandas as pd

from src.utils import data_engine as de
from src.utils import charts
from src.utils.theme import section_header, status_pill_html


def render(df: pd.DataFrame) -> None:
    section_header(
        "Module 02",
        "⚙️ Machine Health Dashboard",
        "Per-machine sensor stability, composite health scoring, and threshold breach detection.",
    )

    if df.empty:
        st.warning("No data matches the current filters. Adjust the sidebar filters to see results.")
        return

    scorecards = de.machine_scorecards(df)

    st.markdown("**Machine Health Scorecards** (sorted by health index, highest first)")
    st.dataframe(
        scorecards,
        width="stretch",
        height=320,
        column_config={
            "Avg_Health_Index": st.column_config.ProgressColumn(
                "Health Index", min_value=0, max_value=100, format="%.1f"
            ),
        },
    )

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            charts.horizontal_bar(
                scorecards.head(15), "Avg_Health_Index", "Machine_Label",
                "Top 15 Machines — Health Index", color="#00E5A8",
            ),
            width="stretch",
        )
    with col2:
        worst = scorecards.tail(15).sort_values("Avg_Health_Index")
        st.plotly_chart(
            charts.horizontal_bar(
                worst, "Avg_Health_Index", "Machine_Label",
                "Bottom 15 Machines — Health Index", color="#FF4D6D",
            ),
            width="stretch",
        )

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    st.markdown("**Sensor Stability by Operation Mode**")
    t1, t2, t3 = st.tabs(["🌡️ Temperature", "📳 Vibration", "⚡ Power Consumption"])
    with t1:
        st.plotly_chart(
            charts.box_by_category(df, "Operation_Mode", "Temperature_C",
                                    "Temperature (°C) Distribution by Mode", charts.MODE_COLORS),
            width="stretch",
        )
    with t2:
        st.plotly_chart(
            charts.box_by_category(df, "Operation_Mode", "Vibration_Hz",
                                    "Vibration (Hz) Distribution by Mode", charts.MODE_COLORS),
            width="stretch",
        )
    with t3:
        st.plotly_chart(
            charts.box_by_category(df, "Operation_Mode", "Power_Consumption_kW",
                                    "Power Consumption (kW) Distribution by Mode", charts.MODE_COLORS),
            width="stretch",
        )

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    st.markdown("**⚠️ Machines Operating Near Threshold Limits**")
    flags = de.near_threshold_flags(df)
    if flags.empty:
        st.success("No machines are currently breaching warning thresholds. ✅")
    else:
        top_flags = flags.groupby("Machine_Label")["Breach_Count"].sum().reset_index().sort_values(
            "Breach_Count", ascending=False
        ).head(10)
        st.plotly_chart(
            charts.horizontal_bar(top_flags, "Breach_Count", "Machine_Label",
                                   "Top 10 Machines by Threshold Breach Count", color="#FFB547"),
            width="stretch",
        )
        with st.expander("View detailed breach log by metric"):
            st.dataframe(flags, width="stretch", height=260)
