"""
PolicyPulse — Page 2: Historical Impact Analytics
Trends, state comparisons, efficiency heatmap, rainfall correlation.
"""

import streamlit as st
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from dashboard.components.sidebar import render_sidebar
from dashboard.components.charts import line_chart, bar_chart, heatmap, scatter_chart
from dashboard.components.metrics_cards import render_metric_row
from backend.database import get_panel_data

st.set_page_config(page_title="PolicyPulse — Historical", page_icon="📊", layout="wide")

css_path = Path(__file__).parent.parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{open(css_path).read()}</style>", unsafe_allow_html=True)

panel = get_panel_data()
filters = render_sidebar(panel)

st.markdown("""
<h1 style="font-size: 2rem; font-weight: 800; color: #F1F5F9;">
    📊 Historical Impact Analytics
</h1>
<p style="color: #94A3B8;">Layer 1 — A decade of MGNREGA performance data (2014–2025)</p>
""", unsafe_allow_html=True)

if panel.empty:
    st.warning("⚠️ No data loaded. Run `make etl` to generate data.")
    st.stop()

# Apply filters
df = panel.copy()
if filters["states"]:
    df = df[df["state_code"].isin(filters["states"])]
if filters["districts"]:
    df = df[df["district_name"].isin(filters["districts"])]
year_start, year_end = filters["year_range"]
df = df[(df["fiscal_year"] >= year_start) & (df["fiscal_year"] <= year_end)]

st.markdown("---")

# --- National Trends ---
st.markdown("### 📈 Employment Trends Over Time")

national = df.groupby("fiscal_year").agg({
    "persondays_generated": "sum",
    "total_wages_paid": "sum",
    "total_works_completed": "sum",
    "fund_utilization_pct": "mean",
    "women_persondays_pct": "mean",
    "households_provided_work": "sum",
}).reset_index()

metric_choice = st.selectbox(
    "Select Metric",
    ["persondays_generated", "total_wages_paid", "total_works_completed",
     "fund_utilization_pct", "women_persondays_pct"],
    format_func=lambda x: x.replace("_", " ").title(),
    key="hist_metric",
)

# National trend line
fig_trend = line_chart(
    national, x="fiscal_year", y=metric_choice,
    title=f"National Trend: {metric_choice.replace('_', ' ').title()}",
    y_label=metric_choice.replace("_", " ").title(),
)
st.plotly_chart(fig_trend, use_container_width=True)

# State comparison
st.markdown("### 🏛️ State-Level Comparison")

state_data = df.groupby(["state_code", "state_name"]).agg({
    metric_choice: "sum" if "pct" not in metric_choice else "mean",
}).reset_index().sort_values(metric_choice, ascending=False).head(20)

fig_states = bar_chart(
    state_data, x="state_name", y=metric_choice,
    title=f"Top 20 States — {metric_choice.replace('_', ' ').title()}",
)
fig_states.update_xaxes(tickangle=45)
st.plotly_chart(fig_states, use_container_width=True)

st.markdown("---")

# --- Efficiency Analysis ---
st.markdown("### 🏗️ Efficiency: Assets per Crore Spent")

if "assets_per_crore" in df.columns:
    efficiency = df.groupby(["state_code", "state_name"]).agg({
        "assets_per_crore": "mean",
        "fund_utilization_pct": "mean",
    }).reset_index().sort_values("assets_per_crore", ascending=False)

    fig_eff = bar_chart(
        efficiency.head(20), x="state_name", y="assets_per_crore",
        title="Average Assets per Crore Spent (Top 20 States)",
    )
    fig_eff.update_xaxes(tickangle=45)
    st.plotly_chart(fig_eff, use_container_width=True)

st.markdown("---")

# --- Participation Trends ---
st.markdown("### 👥 Participation: Women, SC, ST Shares")

participation = df.groupby("fiscal_year").agg({
    "women_persondays_pct": "mean",
    "sc_persondays_pct": "mean",
    "st_persondays_pct": "mean",
}).reset_index()

participation_long = participation.melt(
    id_vars="fiscal_year",
    value_vars=["women_persondays_pct", "sc_persondays_pct", "st_persondays_pct"],
    var_name="category",
    value_name="percentage",
)
participation_long["category"] = participation_long["category"].map({
    "women_persondays_pct": "Women",
    "sc_persondays_pct": "SC",
    "st_persondays_pct": "ST",
})

fig_part = line_chart(
    participation_long, x="fiscal_year", y="percentage", color="category",
    title="Participation Shares Over Time (%)",
    y_label="Share (%)",
)
st.plotly_chart(fig_part, use_container_width=True)

st.markdown("---")

# --- Rainfall Correlation ---
st.markdown("### 🌧️ Rainfall–Employment Correlation")
st.markdown("""
<div class="info-card">
    <h4>⚠️ Causation Caveat</h4>
    <p>This section shows <strong>associative</strong> relationships between rainfall and employment 
    demand. Correlation does not establish causation. Finding that demand rises in drought years 
    does not prove MGNREGA <em>causes</em> drought relief.</p>
</div>
""", unsafe_allow_html=True)

if "departure_pct" in df.columns:
    rain_data = df.dropna(subset=["departure_pct", "persondays_generated"])

    fig_rain = scatter_chart(
        rain_data.sample(min(2000, len(rain_data)), random_state=42),
        x="departure_pct", y="persondays_generated",
        color="drought_category" if "drought_category" in rain_data.columns else None,
        title="Rainfall Departure (%) vs Employment Demand",
        trendline="ols",
    )
    st.plotly_chart(fig_rain, use_container_width=True)

    # Drought category comparison
    if "drought_category" in df.columns:
        drought_comparison = df.groupby("drought_category").agg({
            "persondays_generated": ["mean", "count"],
        }).reset_index()
        drought_comparison.columns = ["category", "avg_persondays", "n_observations"]

        fig_drought = bar_chart(
            drought_comparison, x="category", y="avg_persondays",
            title="Average Employment Demand by Drought Category",
        )
        st.plotly_chart(fig_drought, use_container_width=True)
