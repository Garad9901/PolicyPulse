"""
PolicyPulse — Page 3: Transition Risk Analysis
Risk heatmap, funding delta, migration tracker, feature importance.
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from dashboard.components.sidebar import render_sidebar
from dashboard.components.charts import (
    bar_chart, risk_distribution_chart, scatter_chart, line_chart,
)
from dashboard.components.metrics_cards import render_metric_row
from dashboard.components.map_view import india_choropleth
from backend.database import (
    get_panel_data, get_risk_predictions, get_transition_data, get_feature_importance,
)
from etl.utils import STATES

st.set_page_config(page_title="PolicyPulse — Transition Risk", page_icon="⚠️", layout="wide")

css_path = Path(__file__).parent.parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{open(css_path).read()}</style>", unsafe_allow_html=True)

panel = get_panel_data()
risk = get_risk_predictions()
transition = get_transition_data()
importance = get_feature_importance()

filters = render_sidebar(panel)

st.markdown("""
<h1 style="font-size: 2rem; font-weight: 800; color: #F1F5F9;">
    ⚠️ Transition Risk Analysis
</h1>
<p style="color: #94A3B8;">Layer 2 — Predicting which districts face friction in the VB-G RAM G transition</p>
""", unsafe_allow_html=True)

st.markdown("---")

if risk.empty:
    st.warning("⚠️ Risk predictions not available. Run `make train` to train the model.")
    st.info("The transition risk model uses LightGBM to classify districts as Low/Medium/High risk based on historical demand patterns, funding formula deltas, and state capacity scores.")
else:
    # Apply filters
    df_risk = risk.copy()
    if filters["states"]:
        df_risk = df_risk[df_risk["state_code"].isin(filters["states"])]

    # --- Key Metrics ---
    risk_counts = df_risk["risk_category"].value_counts()
    render_metric_row([
        {
            "label": "Total Districts Analyzed",
            "value": f"{len(df_risk):,}",
            "icon": "📍",
        },
        {
            "label": "High Risk Districts",
            "value": f"{risk_counts.get('High', 0):,}",
            "icon": "🔴",
            "delta": f"{risk_counts.get('High', 0)/len(df_risk)*100:.1f}% of total",
            "delta_positive": False,
        },
        {
            "label": "Medium Risk Districts",
            "value": f"{risk_counts.get('Medium', 0):,}",
            "icon": "🟡",
        },
        {
            "label": "Low Risk Districts",
            "value": f"{risk_counts.get('Low', 0):,}",
            "icon": "🟢",
            "delta": f"{risk_counts.get('Low', 0)/len(df_risk)*100:.1f}% of total",
            "delta_positive": True,
        },
    ])

    st.markdown("---")

    # --- Risk Distribution ---
    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### 📊 Risk Distribution")
        fig_risk = risk_distribution_chart(risk_counts.to_dict())
        st.plotly_chart(fig_risk, use_container_width=True)

    with col2:
        st.markdown("### 🗺️ Risk by State")
        state_risk = df_risk.groupby(["state_code"]).agg({
            "risk_score": "mean",
        }).reset_index()
        state_risk["state_name"] = state_risk["state_code"].map(STATES)
        state_risk = state_risk.dropna(subset=["state_name"])

        fig_map = india_choropleth(
            state_risk, "risk_score",
            title="Average Transition Risk Score by State",
            colorscale="RdYlGn_r",
        )
        st.plotly_chart(fig_map, use_container_width=True)

    st.markdown("---")

    # --- Funding Delta Analysis ---
    st.markdown("### 💸 Funding Delta: Historical Demand vs Normative Allocation")
    st.markdown("""
    <div class="info-card">
        <p>Districts where the new normative formula would allocate significantly less than 
        their historical demand-based draw are flagged as potential transition friction points.</p>
    </div>
    """, unsafe_allow_html=True)

    if "funding_delta_pct" in df_risk.columns:
        delta_data = df_risk.sort_values("funding_delta_pct").head(30)
        fig_delta = bar_chart(
            delta_data,
            x="district_name", y="funding_delta_pct",
            title="Top 30 Districts with Largest Negative Funding Delta (%)",
        )
        fig_delta.update_xaxes(tickangle=45)
        fig_delta.update_traces(
            marker_color=[
                "#F43F5E" if v < -20 else "#F59E0B" if v < 0 else "#10B981"
                for v in delta_data["funding_delta_pct"]
            ]
        )
        st.plotly_chart(fig_delta, use_container_width=True)

    st.markdown("---")

    # --- Districts to Watch ---
    st.markdown("### 🔍 Districts to Watch — Highest Risk")

    high_risk = df_risk[df_risk["risk_category"] == "High"].sort_values(
        "risk_score", ascending=False
    ).head(15)

    if not high_risk.empty:
        display_cols = ["state_code", "district_name", "risk_score", "risk_category"]
        if "funding_delta_pct" in high_risk.columns:
            display_cols.append("funding_delta_pct")
        if "state_capacity_score" in high_risk.columns:
            display_cols.append("state_capacity_score")

        st.dataframe(
            high_risk[display_cols].reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No high-risk districts in current filter selection.")

    # --- Feature Importance ---
    if not importance.empty:
        st.markdown("---")
        st.markdown("### 🧠 Model Feature Importance")
        st.markdown("*What drives the risk prediction?*")

        fig_imp = bar_chart(
            importance.head(15),
            x="importance_pct" if "importance_pct" in importance.columns else "importance",
            y="feature",
            title="Top 15 Features by Importance",
            orientation="h",
        )
        st.plotly_chart(fig_imp, use_container_width=True)

# --- Migration Tracker ---
if not transition.empty:
    st.markdown("---")
    st.markdown("### 🚀 State Migration Progress Tracker")

    latest = transition.sort_values("report_date").groupby("state_code").last().reset_index()
    latest["state_name"] = latest["state_code"].map(STATES)
    latest = latest.sort_values("workers_migrated_pct", ascending=False)

    for _, row in latest.head(20).iterrows():
        pct = row["workers_migrated_pct"]
        phase = row["migration_phase"]
        color = "#10B981" if phase == "Completed" else "#F59E0B" if phase == "In Progress" else "#64748B"

        st.markdown(f"""
        <div style="margin-bottom: 0.75rem;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
                <span style="color: #E2E8F0; font-weight: 600; font-size: 0.9rem;">
                    {row.get('state_name', row['state_code'])}
                </span>
                <span style="color: {color}; font-weight: 700; font-size: 0.9rem;">
                    {pct:.1f}%
                </span>
            </div>
            <div class="progress-container">
                <div class="progress-bar" style="width: {pct}%; background: {color};"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
