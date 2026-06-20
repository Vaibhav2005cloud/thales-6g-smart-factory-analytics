"""
app.py
======
Main entrypoint for the Thales Group Manufacturing Process Health and
Operational Efficiency Analysis platform — a 6G-Enabled Smart Factory
diagnostic intelligence dashboard.

Run with:
    streamlit run app.py

Architecture:
    app.py                      -> orchestrates page routing & global layout
    src/utils/data_engine.py    -> "backend": loading, cleaning, KPI logic
    src/utils/theme.py          -> design system / CSS injection
    src/utils/charts.py         -> reusable themed Plotly chart builders
    src/components/sidebar.py   -> shared filter sidebar
    src/components/*.py         -> one file per dashboard module ("frontend" pages)
"""

import streamlit as st

from src.utils import data_engine as de
from src.utils.theme import inject_global_theme
from src.components.sidebar import render_sidebar
from src.components import (
    factory_overview,
    machine_health,
    production_quality,
    efficiency_diagnostics,
)

# ----------------------------------------------------------------------------
# Page configuration — must be the first Streamlit call
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Thales 6G Smart Factory Analytics",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_theme()

# ----------------------------------------------------------------------------
# Everything below is wrapped in a broad try/except so that ANY failure
# (missing file, bad import, bad data) surfaces as a visible error message
# in the browser instead of silently rendering a blank page.
# ----------------------------------------------------------------------------
try:
    # --- Data load (cached) ---
    master_df = de.get_master_dataframe()

    if master_df is None or master_df.empty:
        st.error(
            "⚠️ The dataset loaded but contains 0 rows after cleaning. "
            "Check that `data/Thales_Group_Manufacturing.csv` has valid data."
        )
        st.stop()

    # --- Hero header ---
    st.markdown(
        """
        <div style="padding: 6px 0 2px 0;">
            <span class="chip">🛰️ Unified Mentor × Thales Group</span>
            <h1 style="font-size:2.3rem; margin:6px 0 4px 0;">
                Manufacturing Process Health &amp; Operational Efficiency
            </h1>
            <p style="color:#93A4C3; font-size:1rem; max-width:780px;">
                A diagnostic intelligence layer for 6G-enabled smart factories — unifying machine health,
                production diagnostics, and quality analytics into one real-time command center.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- Sidebar filters ---
    filters = render_sidebar(master_df)
    filtered_df = de.apply_filters(master_df, filters)

    # --- Navigation tabs (the four required dashboard modules) ---
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "🏭  Factory Health Overview",
            "⚙️  Machine Health Dashboard",
            "📦  Production & Quality Panel",
            "🎯  Efficiency Diagnostics",
        ]
    )

    with tab1:
        factory_overview.render(filtered_df)

    with tab2:
        machine_health.render(filtered_df)

    with tab3:
        production_quality.render(filtered_df)

    with tab4:
        efficiency_diagnostics.render(filtered_df)

    # --- Footer ---
    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)
    st.caption(
        "Thales Group 6G Smart Factory Analytics · Diagnostic Intelligence Layer · "
        "Built with Streamlit + Plotly · Data refresh-ready for predictive maintenance integration."
    )

except FileNotFoundError:
    st.error(
        "⚠️ **Dataset not found.**\n\n"
        "Expected file at: `data/Thales_Group_Manufacturing.csv`\n\n"
        "Make sure you ran `streamlit run app.py` from inside the "
        "`thales_smart_factory_analytics` folder, and that the `data` folder "
        "sits directly next to `app.py`."
    )
except Exception as e:
    st.error("⚠️ **The app hit an unexpected error while rendering.**")
    st.exception(e)
