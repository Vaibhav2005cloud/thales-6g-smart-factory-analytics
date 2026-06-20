"""
factory_overview.py
====================
Module 1: Factory Health Overview
    - Overall efficiency distribution
    - Average sensor metrics
"""

import streamlit as st
import pandas as pd

from src.utils import data_engine as de
from src.utils import charts
from src.utils.theme import section_header


def render(df: pd.DataFrame) -> None:
    section_header(
        "Module 01",
        "🏭 Factory Health Overview",
        "Real-time snapshot of overall manufacturing efficiency and sensor health across the smart factory.",
    )

    if df.empty:
        st.warning("No data matches the current filters. Adjust the sidebar filters to see results.")
        return

    kpis = de.factory_overview_kpis(df)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Avg Health Index", f"{kpis['avg_health_index']:.1f}")
    c2.metric("Avg Production Speed", f"{kpis['avg_production_speed']:.0f} u/hr")
    c3.metric("Avg Defect Rate", f"{kpis['avg_defect_rate']:.2f}%")
    c4.metric("Avg Error Rate", f"{kpis['avg_error_rate']:.2f}%")
    c5.metric("Avg Network Latency", f"{kpis['avg_latency']:.1f} ms")

    st.write("")
    left, right = st.columns([1, 1.4])

    with left:
        st.plotly_chart(charts.gauge_health(kpis["avg_health_index"]), width="stretch")
        st.plotly_chart(charts.donut_efficiency(df), width="stretch")

    with right:
        st.markdown("**Hourly Production Speed Trend**")
        ts = de.time_series_resample(df, "Production_Speed_units_per_hr", freq="h")
        st.plotly_chart(
            charts.line_trend(ts, "DateTime", "Production_Speed_units_per_hr",
                               "", color="#3DD9D6"),
            width="stretch",
        )
        st.markdown("**Hourly Defect Rate Trend**")
        ts2 = de.time_series_resample(df, "Quality_Control_Defect_Rate_%", freq="h")
        st.plotly_chart(
            charts.line_trend(ts2, "DateTime", "Quality_Control_Defect_Rate_%",
                               "", color="#FF4D6D"),
            width="stretch",
        )

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    st.markdown("**Average Sensor Metrics — Snapshot**")
    sensor_cols = ["Temperature_C", "Vibration_Hz", "Power_Consumption_kW",
                   "Network_Latency_ms", "Packet_Loss_%", "Predictive_Maintenance_Score"]
    avg_row = df[sensor_cols].mean().round(2)
    cols = st.columns(len(sensor_cols))
    labels = ["Temp (°C)", "Vibration (Hz)", "Power (kW)", "Latency (ms)", "Packet Loss (%)", "Maint. Score"]
    for c, label, val in zip(cols, labels, avg_row.values):
        c.metric(label, val)
