"""
theme.py
========
Centralized visual design system for the Thales Smart Factory Analytics app.
Injects a dark "cosmic / industrial-tech" theme: deep space gradient
background, glowing neon accent palette, glassmorphism cards, and
animated grid overlay — built entirely with CSS (no external assets
required, so the app is fully self-contained and portable).
"""

import streamlit as st

PRIMARY = "#3DD9D6"      # cyan-teal glow
SECONDARY = "#8C8FFF"    # violet glow
ACCENT_GOOD = "#00E5A8"  # green-teal (High efficiency)
ACCENT_WARN = "#FFB547"  # amber (Medium efficiency)
ACCENT_BAD = "#FF4D6D"   # red-pink (Low efficiency)
BG_DARK = "#060A18"
BG_PANEL = "rgba(18, 24, 46, 0.65)"


def inject_global_theme() -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

        :root {{
            --primary: {PRIMARY};
            --secondary: {SECONDARY};
            --good: {ACCENT_GOOD};
            --warn: {ACCENT_WARN};
            --bad: {ACCENT_BAD};
        }}

        html, body, [class*="css"] {{
            font-family: 'Space Grotesk', sans-serif;
        }}

        /* ---------- Animated cosmic background ---------- */
        .stApp {{
            background:
                radial-gradient(circle at 15% 20%, rgba(61, 217, 214, 0.12) 0%, transparent 45%),
                radial-gradient(circle at 85% 10%, rgba(140, 143, 255, 0.14) 0%, transparent 50%),
                radial-gradient(circle at 50% 90%, rgba(0, 229, 168, 0.08) 0%, transparent 55%),
                linear-gradient(160deg, #060A18 0%, #0A1228 45%, #0D0F2B 100%);
            background-attachment: fixed;
            position: relative;
            min-height: 100vh !important;
            height: auto !important;
        }}

        .stApp::before {{
            content: "";
            position: fixed;
            inset: 0;
            background-image:
                linear-gradient(rgba(61, 217, 214, 0.035) 1px, transparent 1px),
                linear-gradient(90deg, rgba(61, 217, 214, 0.035) 1px, transparent 1px);
            background-size: 42px 42px;
            pointer-events: none;
            z-index: 0;
            animation: gridDrift 60s linear infinite;
        }}

        @keyframes gridDrift {{
            0% {{ background-position: 0 0; }}
            100% {{ background-position: 42px 42px; }}
        }}

        @keyframes starTwinkle {{
            0%, 100% {{ opacity: 0.25; }}
            50% {{ opacity: 0.9; }}
        }}

        /* ---------- Headings ---------- */
        h1, h2, h3 {{
            font-family: 'Orbitron', sans-serif !important;
            letter-spacing: 0.5px;
        }}

        h1 {{
            background: linear-gradient(90deg, #3DD9D6, #8C8FFF 60%, #00E5A8);
            -webkit-background-clip: text;
            background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 0 30px rgba(61, 217, 214, 0.25);
        }}

        /* ---------- Sidebar ---------- */
        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(8, 12, 30, 0.97) 0%, rgba(13, 16, 40, 0.97) 100%);
            border-right: 1px solid rgba(61, 217, 214, 0.18);
        }}
        section[data-testid="stSidebar"] * {{
            color: #D8E4F0;
        }}

        /* ---------- Glass cards (used for metric containers) ---------- */
        div[data-testid="stMetric"] {{
            background: {BG_PANEL};
            border: 1px solid rgba(61, 217, 214, 0.22);
            border-radius: 14px;
            padding: 16px 18px 12px 18px;
            backdrop-filter: blur(10px);
            box-shadow: 0 4px 24px rgba(0, 0, 0, 0.35), inset 0 0 0 1px rgba(255,255,255,0.02);
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }}
        div[data-testid="stMetric"]:hover {{
            transform: translateY(-3px);
            box-shadow: 0 8px 32px rgba(61, 217, 214, 0.18), 0 0 0 1px rgba(61, 217, 214, 0.25);
        }}
        div[data-testid="stMetricLabel"] {{
            color: #93A4C3 !important;
            font-weight: 500;
            text-transform: uppercase;
            font-size: 0.72rem !important;
            letter-spacing: 0.8px;
        }}
        div[data-testid="stMetricValue"] {{
            color: #EAF2FF !important;
            font-family: 'Orbitron', sans-serif;
        }}

        /* ---------- Tabs ---------- */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 6px;
            background: rgba(13, 16, 40, 0.5);
            padding: 6px;
            border-radius: 12px;
            border: 1px solid rgba(61, 217, 214, 0.12);
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            color: #93A4C3;
            font-weight: 500;
        }}
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(120deg, rgba(61, 217, 214, 0.18), rgba(140, 143, 255, 0.18));
            color: #EAF2FF !important;
            box-shadow: inset 0 0 0 1px rgba(61, 217, 214, 0.35);
        }}

        /* ---------- Dataframes / tables ---------- */
        div[data-testid="stDataFrame"] {{
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(61, 217, 214, 0.15);
        }}

        /* ---------- Buttons ---------- */
        .stButton button, .stDownloadButton button {{
            background: linear-gradient(120deg, rgba(61, 217, 214, 0.18), rgba(140, 143, 255, 0.18));
            color: #EAF2FF;
            border: 1px solid rgba(61, 217, 214, 0.35);
            border-radius: 10px;
            font-weight: 500;
            transition: all 0.2s ease;
        }}
        .stButton button:hover, .stDownloadButton button:hover {{
            border-color: rgba(61, 217, 214, 0.7);
            box-shadow: 0 0 18px rgba(61, 217, 214, 0.25);
            color: #ffffff;
        }}

        /* ---------- Custom hero / section header chip ---------- */
        .chip {{
            display: inline-block;
            padding: 4px 14px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.6px;
            text-transform: uppercase;
            border: 1px solid rgba(61, 217, 214, 0.4);
            background: rgba(61, 217, 214, 0.08);
            color: #3DD9D6;
            margin-bottom: 8px;
        }}

        .section-divider {{
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(61, 217, 214, 0.45), transparent);
            margin: 1.4rem 0 1.6rem 0;
            border: none;
        }}

        .glass-panel {{
            background: {BG_PANEL};
            border: 1px solid rgba(61, 217, 214, 0.18);
            border-radius: 16px;
            padding: 20px 22px;
            backdrop-filter: blur(10px);
            box-shadow: 0 4px 28px rgba(0,0,0,0.35);
        }}

        .status-pill {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 3px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }}
        .status-high {{ background: rgba(0,229,168,0.14); color: #00E5A8; border: 1px solid rgba(0,229,168,0.4); }}
        .status-medium {{ background: rgba(255,181,71,0.14); color: #FFB547; border: 1px solid rgba(255,181,71,0.4); }}
        .status-low {{ background: rgba(255,77,109,0.14); color: #FF4D6D; border: 1px solid rgba(255,77,109,0.4); }}

        /* ---------- Hide default Streamlit chrome for a cleaner app feel ---------- */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}

        /* ---------- Scrollbar ---------- */
        ::-webkit-scrollbar {{ width: 10px; height: 10px; }}
        ::-webkit-scrollbar-track {{ background: transparent; }}
        ::-webkit-scrollbar-thumb {{
            background: rgba(61, 217, 214, 0.35);
            border-radius: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def section_header(chip_text: str, title: str, subtitle: str = "") -> None:
    """Reusable glowing section header used by every dashboard page."""
    st.markdown(f'<span class="chip">{chip_text}</span>', unsafe_allow_html=True)
    st.markdown(f"## {title}")
    if subtitle:
        st.markdown(f"<p style='color:#93A4C3; margin-top:-8px;'>{subtitle}</p>", unsafe_allow_html=True)
    st.markdown('<hr class="section-divider"/>', unsafe_allow_html=True)


def status_pill_html(status: str) -> str:
    cls = {"High": "status-high", "Medium": "status-medium", "Low": "status-low"}.get(status, "status-medium")
    return f'<span class="status-pill {cls}">● {status}</span>'
