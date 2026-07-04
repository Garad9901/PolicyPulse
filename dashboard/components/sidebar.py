"""
PolicyPulse — Sidebar Component
Filters: state, district, year range, layer toggle.
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from etl.utils import STATES, MAJOR_STATES, FISCAL_YEARS


def render_sidebar(panel_df: pd.DataFrame | None = None) -> dict:
    """Render the sidebar with filters and return selected values."""

    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <h2 style="
                font-size: 1.4rem;
                font-weight: 800;
                background: linear-gradient(135deg, #00D2FF, #6C63FF);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
            ">📊 PolicyPulse</h2>
            <p style="color: #64748B; font-size: 0.8rem; margin-top: -0.5rem;">
                MGNREGA → VB-G RAM G Analytics
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # State filter
        st.markdown("##### 🗺️ State / UT")
        available_states = (
            sorted(panel_df["state_code"].unique().tolist())
            if panel_df is not None and not panel_df.empty
            else sorted(STATES.keys())
        )

        state_options = {code: STATES.get(code, code) for code in available_states}
        selected_states = st.multiselect(
            "Select States",
            options=list(state_options.keys()),
            format_func=lambda x: state_options[x],
            default=None,
            key="sidebar_states",
        )

        # District filter (depends on state selection)
        selected_districts = []
        if selected_states and panel_df is not None and not panel_df.empty:
            st.markdown("##### 📍 District")
            available_districts = sorted(
                panel_df[panel_df["state_code"].isin(selected_states)]["district_name"]
                .unique().tolist()
            )
            selected_districts = st.multiselect(
                "Select Districts",
                options=available_districts,
                key="sidebar_districts",
            )

        st.markdown("---")

        # Year range
        st.markdown("##### 📅 Fiscal Year Range")
        available_years = (
            sorted(panel_df["fiscal_year"].unique().tolist())
            if panel_df is not None and not panel_df.empty
            else FISCAL_YEARS
        )

        if len(available_years) >= 2:
            year_range = st.select_slider(
                "Year Range",
                options=available_years,
                value=(available_years[0], available_years[-1]),
                key="sidebar_years",
            )
        else:
            year_range = (available_years[0], available_years[-1]) if available_years else ("2014-15", "2025-26")

        st.markdown("---")

        # Data info
        st.markdown("##### ℹ️ Data Info")
        if panel_df is not None and not panel_df.empty:
            st.caption(f"📊 {len(panel_df):,} records")
            st.caption(f"🗺️ {panel_df['state_code'].nunique()} states/UTs")
            st.caption(f"📍 {panel_df['district_name'].nunique()} districts")
            st.caption(f"📅 {panel_df['fiscal_year'].nunique()} fiscal years")
        else:
            st.caption("⚠️ No data loaded")
            st.caption("Run `make etl` to generate data")

    return {
        "states": selected_states,
        "districts": selected_districts,
        "year_range": year_range,
    }
