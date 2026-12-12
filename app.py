import io
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import streamlit as st
from supabase import create_client
from supabase import Client

st.set_page_config(page_title="Bharat Business Insights", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

# ------------------------------ Theme ------------------------------
st.markdown("""
<style>
:root {
    --navy: #10243a;
    --blue: #245b86;
    --muted: #64748b;
    --line: #e5eaf0;
}

/* Main page */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1500px;
}
h1, h2, h3 { color: #10243a; }
.small-muted { color: #64748b; font-size: .9rem; }

/* KPI cards */
[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #e5eaf0;
    padding: 18px 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(16,36,58,.04);
}
[data-testid="stMetricLabel"] p {
    color: #64748b !important;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    color: #10243a !important;
    font-weight: 700;
}

/* Dark sidebar with readable text */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    background-color: #111827 !important;
    color: #f9fafb !important;
    border-right: 1px solid #263449;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] li,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #f9fafb !important;
}

/* Sidebar navigation */
section[data-testid="stSidebar"] [data-testid="stRadio"] label,
section[data-testid="stSidebar"] [data-testid="stRadio"] label p,
section[data-testid="stSidebar"] [data-testid="stRadio"] label span {
    color: #f9fafb !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    color: #93c5fd !important;
}
section[data-testid="stSidebar"] a {
    color: #93c5fd !important;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton button {
    color: #ffffff !important;
    background-color: #263449 !important;
    border: 1px solid #475569 !important;
    border-radius: 8px;
}
section[data-testid="stSidebar"] .stButton button:hover {
    background-color: #34506f !important;
    border-color: #93c5fd !important;
}

/* Sidebar dividers */
section[data-testid="stSidebar"] hr {
    border-color: #475569 !important;
}

</style>
""", unsafe_allow_html=True)
