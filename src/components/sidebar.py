"""
sidebar.py
==========
Renders the global sidebar: branding, navigation hint, and the shared
filter controls (machine selector, operation mode filter, date range)
that every dashboard page consumes via FilterState.
"""

import streamlit as st
import pandas as pd

from src.utils.data_engine import FilterState


def render_sidebar(df: pd.DataFrame) -> FilterState:
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align:center; padding: 6px 0 18px 0;">
                <div style="font-family:'Orbitron',sans-serif; font-size:1.05rem; font-weight:700;
                            background:linear-gradient(90deg,#3DD9D6,#8C8FFF);
                            -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;">
                    THALES&nbsp;6G&nbsp;FACTORY
                </div>
                <div style="font-size:0.72rem; color:#93A4C3; letter-spacing:1px; margin-top:2px;">
                    DIAGNOSTIC INTELLIGENCE LAYER
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<hr class="section-divider" style="margin-top:0;"/>', unsafe_allow_html=True)

        st.markdown("**Machine Selector**")
        machine_options = sorted(df["Machine_Label"].unique())
        machines = st.multiselect(
            "Filter by machine", options=machine_options, default=[],
            placeholder="All machines", label_visibility="collapsed",
        )

        st.markdown("**Operation Mode**")
        mode_options = sorted(df["Operation_Mode"].unique())
        modes = st.multiselect(
            "Filter by mode", options=mode_options, default=[],
            placeholder="All modes", label_visibility="collapsed",
        )

        st.markdown("**Date Range**")
        min_date, max_date = df["DateOnly"].min(), df["DateOnly"].max()
        date_range = st.date_input(
            "Select date range", value=(min_date, max_date),
            min_value=min_date, max_value=max_date,
            label_visibility="collapsed",
        )
        if isinstance(date_range, (list, tuple)) and len(date_range) != 2:
            date_range = (min_date, max_date)

        st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
        st.caption(f"📊 {len(df):,} total sensor records")
        st.caption(f"🏭 {df['Machine_ID'].nunique()} machines tracked")
        st.caption("🛰️ 6G-enabled IIoT telemetry")

    return FilterState(
        machines=machines or None,
        modes=modes or None,
        date_range=tuple(date_range) if isinstance(date_range, (list, tuple)) else None,
    )
