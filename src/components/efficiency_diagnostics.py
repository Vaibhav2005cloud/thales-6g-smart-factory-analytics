"""
efficiency_diagnostics.py
==========================
Module 4: Efficiency Diagnostics View
    - Efficiency_Status breakdown
    - Machine and mode comparisons
    - Cross-metric diagnostics (correlation matrix)
"""

import streamlit as st
import pandas as pd

from src.utils import data_engine as de
from src.utils import charts
from src.utils.theme import section_header


def render(df: pd.DataFrame) -> None:
    section_header(
        "Module 04",
        "🎯 Efficiency Diagnostics View",
        "Breaking down efficiency status across machines and operation modes, with cross-metric root-cause analysis.",
    )

    if df.empty:
        st.warning("No data matches the current filters. Adjust the sidebar filters to see results.")
        return

    st.markdown("**Efficiency Status by Operation Mode**")
    eff_by_mode = de.efficiency_distribution(df, "Operation_Mode")
    st.plotly_chart(
        charts.grouped_bar(eff_by_mode, "Operation_Mode", "Percentage", "Efficiency_Status",
                            "Efficiency Distribution (%) by Operation Mode",
                            color_map=charts.EFFICIENCY_COLORS, barmode="stack"),
        width="stretch",
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Efficiency Status by Shift**")
        eff_by_shift = de.efficiency_distribution(df, "Shift")
        eff_by_shift["Shift"] = eff_by_shift["Shift"].astype(str)
        st.plotly_chart(
            charts.grouped_bar(eff_by_shift, "Shift", "Percentage", "Efficiency_Status",
                                "Efficiency Distribution (%) by Shift",
                                color_map=charts.EFFICIENCY_COLORS, barmode="stack"),
            width="stretch",
        )
    with col2:
        st.markdown("**Top / Bottom Machines by High-Efficiency Share**")
        eff_by_machine = de.efficiency_distribution(df, "Machine_Label")
        high_share = eff_by_machine[eff_by_machine["Efficiency_Status"] == "High"][
            ["Machine_Label", "Percentage"]
        ].sort_values("Percentage", ascending=False)
        top_n = pd.concat([high_share.head(8), high_share.tail(8)])
        st.plotly_chart(
            charts.horizontal_bar(top_n, "Percentage", "Machine_Label",
                                   "% of Records Classified High Efficiency", color="#00E5A8"),
            width="stretch",
        )

    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    st.markdown("**Cross-Metric Diagnostics — Correlation Matrix**")
    st.caption("Examines relationships like Temperature vs Defect Rate, Vibration vs Error Rate, "
               "and Power Consumption vs Production Speed across all sensor & efficiency metrics.")
    corr = de.correlation_matrix(df)
    st.plotly_chart(charts.heatmap_correlation(corr), width="stretch")

    with st.expander("📋 Raw correlation matrix (table view)"):
        st.dataframe(corr, width="stretch")
