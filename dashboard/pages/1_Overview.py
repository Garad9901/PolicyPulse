"""
PolicyPulse — Page 1: Overview
Hero section, key metrics, India map, MGNREGA vs VB-G RAM G comparison.
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from dashboard.components.metrics_cards import render_metric_row, render_comparison_card
from dashboard.components.charts import bar_chart, pie_chart
from dashboard.components.map_view import india_choropleth
from dashboard.components.sidebar import render_sidebar
from backend.database import get_panel_data, get_budget_data, get_transition_data

st.set_page_config(page_title="PolicyPulse — Overview", page_icon="📈", layout="wide")

# Load CSS
css_path = Path(__file__).parent.parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{open(css_path).read()}</style>", unsafe_allow_html=True)

# Load data
panel = get_panel_data()
budget = get_budget_data()
transition = get_transition_data()

# Sidebar
filters = render_sidebar(panel)

# --- Header ---
st.markdown("""
<h1 style="font-size: 2rem; font-weight: 800; color: #F1F5F9;">
    📈 National Overview
</h1>
<p style="color: #94A3B8; font-size: 1rem; margin-top: -0.5rem;">
    A decade of India's largest rural employment programme and its 2026 transition
</p>
""", unsafe_allow_html=True)

st.markdown("---")

# --- Key Metrics ---
if not panel.empty:
    total_wages = panel["total_wages_paid"].sum()
    total_persondays = panel["persondays_generated"].sum()
    total_assets = int(panel["total_works_completed"].sum())
    avg_util = panel["fund_utilization_pct"].mean()

    render_metric_row([
        {
            "label": "Total Disbursement",
            "value": f"₹{total_wages/100:.0f}K Cr",
            "icon": "💰",
            "delta": "7.81 lakh crore (official)",
        },
        {
            "label": "Person-Days Generated",
            "value": f"{total_persondays/100:.0f}K Lakh",
            "icon": "👷",
        },
        {
            "label": "Rural Assets Created",
            "value": f"{total_assets:,}",
            "icon": "🏗️",
        },
        {
            "label": "Avg Fund Utilization",
            "value": f"{avg_util:.1f}%",
            "icon": "📊",
            "delta": f"{'Good' if avg_util > 70 else 'Needs Improvement'}",
            "delta_positive": avg_util > 70,
        },
    ])

    st.markdown("")

    # --- MGNREGA vs VB-G RAM G Comparison ---
    st.markdown("### 🔄 Scheme Transition: MGNREGA → VB-G RAM G")

    comp_cols = st.columns(3)
    with comp_cols[0]:
        render_comparison_card(
            "Employment Guarantee",
            "MGNREGA", "VB-G RAM G",
            "100 days", "125 days",
            "+25 days increase",
        )
    with comp_cols[1]:
        render_comparison_card(
            "Funding Model",
            "MGNREGA", "VB-G RAM G",
            "Demand-driven", "Normative",
            "Formula-based allocation",
        )
    with comp_cols[2]:
        render_comparison_card(
            "FY2026-27 Allocation",
            "MGNREGA (legacy)", "VB-G RAM G",
            "₹30,000 Cr", "₹95,700 Cr",
            "Largest budget line item",
        )

    st.markdown("---")

    # --- India Map ---
    st.markdown("### 🗺️ State-Level Employment Generation")

    state_data = panel.groupby(["state_code", "state_name"]).agg({
        "persondays_generated": "sum",
        "total_wages_paid": "sum",
        "fund_utilization_pct": "mean",
        "total_works_completed": "sum",
    }).reset_index()

    map_metric = st.selectbox(
        "Color by",
        ["persondays_generated", "total_wages_paid", "fund_utilization_pct", "total_works_completed"],
        format_func=lambda x: x.replace("_", " ").title(),
    )

    fig = india_choropleth(state_data, map_metric, f"India — {map_metric.replace('_', ' ').title()}")
    st.plotly_chart(fig, use_container_width=True)

    # --- Budget Trends ---
    if not budget.empty:
        st.markdown("### 💰 Budget Allocation Trends")
        fig_budget = bar_chart(
            budget,
            x="fiscal_year", y="budget_estimate", color="scheme",
            title="MGNREGA & VB-G RAM G Budget Estimates (₹ Crore)",
            barmode="stack",
        )
        st.plotly_chart(fig_budget, use_container_width=True)

    # --- Transition Progress ---
    if not transition.empty:
        st.markdown("### 🚀 VB-G RAM G Migration Progress")
        latest = transition.sort_values("report_date").groupby("state_code").last().reset_index()

        phase_counts = latest["migration_phase"].value_counts()
        fig_phase = pie_chart(
            pd.DataFrame({"phase": phase_counts.index, "count": phase_counts.values}),
            names="phase", values="count",
            title="State Migration Status",
        )

        col1, col2 = st.columns([1, 2])
        with col1:
            st.plotly_chart(fig_phase, use_container_width=True)
        with col2:
            avg_migration = latest["workers_migrated_pct"].mean()
            st.markdown(f"""
            <div class="info-card">
                <h4>📊 Migration Snapshot (Latest)</h4>
                <p>Average worker migration: <strong>{avg_migration:.1f}%</strong></p>
                <p>States completed: <strong>{(latest['migration_phase'] == 'Completed').sum()}</strong></p>
                <p>States in progress: <strong>{(latest['migration_phase'] == 'In Progress').sum()}</strong></p>
                <p>States not started: <strong>{(latest['migration_phase'] == 'Not Started').sum()}</strong></p>
            </div>
            """, unsafe_allow_html=True)
else:
    st.warning("⚠️ No data loaded. Run `make etl` to generate synthetic data.")
