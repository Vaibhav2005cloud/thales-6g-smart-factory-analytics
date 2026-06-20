import streamlit as st
from src.utils.theme import inject_global_theme

st.set_page_config(page_title="Test", layout="wide")
inject_global_theme()

st.title("Test App")
st.write("If you see this, the theme is working!")
st.metric("Test Metric", 123)
