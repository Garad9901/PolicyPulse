"""
PolicyPulse — Streamlit Dashboard
Main entry point with premium dark theme, page config, and navigation.
"""

import streamlit as st
from pathlib import Path

# --- Page Config ---
st.set_page_config(
    page_title="PolicyPulse — MGNREGA Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": (
            "# PolicyPulse\n"
            "AI-Driven Analytics for India's Rural Employment Guarantee Transition.\n\n"
            "Built with Streamlit, Plotly, LightGBM, and NLP."
        ),
    },
)

# --- Load Custom CSS ---
css_path = Path(__file__).parent / "assets" / "style.css"
if css_path.exists():
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# --- Google Fonts ---
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<style>
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
</style>
""", unsafe_allow_html=True)

# --- Landing Page ---
st.markdown("""
<div style="text-align: center; padding: 2rem 0 1rem 0;">
    <h1 style="
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00D2FF 0%, #3A7BD5 50%, #6C63FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    ">📊 PolicyPulse</h1>
    <p style="
        font-size: 1.15rem;
        color: #94A3B8;
        max-width: 700px;
        margin: 0 auto;
        line-height: 1.6;
    ">AI-Driven Analytics for India's Rural Employment Guarantee Transition<br>
    <span style="font-size: 0.95rem; color: #64748B;">MGNREGA (2014–2025) → VB-G RAM G (2025–)</span></p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# --- Quick Navigation ---
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">📈</div>
        <div class="nav-title">Overview</div>
        <div class="nav-desc">Key metrics & India map</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Go to Overview", key="nav_overview", use_container_width=True):
        st.switch_page("pages/1_Overview.py")

with col2:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">📊</div>
        <div class="nav-title">Historical</div>
        <div class="nav-desc">Decade of MGNREGA data</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Go to Historical", key="nav_hist", use_container_width=True):
        st.switch_page("pages/2_Historical.py")

with col3:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">⚠️</div>
        <div class="nav-title">Transition Risk</div>
        <div class="nav-desc">VB-G RAM G migration</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Go to Transition", key="nav_trans", use_container_width=True):
        st.switch_page("pages/3_Transition.py")

with col4:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">💬</div>
        <div class="nav-title">Sentiment</div>
        <div class="nav-desc">NLP topic & sentiment</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Go to Sentiment", key="nav_sent", use_container_width=True):
        st.switch_page("pages/4_Sentiment.py")

with col5:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-icon">📋</div>
        <div class="nav-title">Policy Brief</div>
        <div class="nav-desc">Summary for policymakers</div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Go to Policy Brief", key="nav_brief", use_container_width=True):
        st.switch_page("pages/5_Policy_Brief.py")

st.markdown("---")

# --- Data Status ---
st.markdown("### 📁 Data Pipeline Status")

import pandas as pd

data_dir = Path(__file__).parent.parent / "data" / "processed"
datasets = {
    "Panel Dataset": "panel_dataset.csv",
    "Budget Allocations": "budget_data_clean.csv",
    "Transition Status": "transition_status.csv",
    "Risk Predictions": "risk_predictions.csv",
    "News Corpus": "news_corpus_clean.csv",
    "Feature Importance": "feature_importance.csv",
}

status_cols = st.columns(3)
for i, (name, filename) in enumerate(datasets.items()):
    path = data_dir / filename
    with status_cols[i % 3]:
        if path.exists():
            df = pd.read_csv(path)
            st.success(f"**{name}** — {len(df):,} rows ✅")
        else:
            st.warning(f"**{name}** — Not found ⚠️")

st.markdown("""
<div style="margin-top: 2rem; padding: 1rem; background: rgba(99, 102, 241, 0.1); border-radius: 12px; border-left: 4px solid #6366F1;">
    <p style="margin: 0; color: #94A3B8;">
        <strong style="color: #E2E8F0;">💡 First time?</strong> Run <code>make etl && make train</code> to generate data and train the risk model.
    </p>
</div>
""", unsafe_allow_html=True)
