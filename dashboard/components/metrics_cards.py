"""
PolicyPulse — Metric Cards Component
Animated KPI cards with glassmorphism styling.
"""

import streamlit as st


def render_metric_card(
    label: str,
    value: str,
    delta: str | None = None,
    delta_positive: bool = True,
    icon: str = "📊",
):
    """Render a single glassmorphism metric card."""
    delta_html = ""
    if delta:
        delta_class = "positive" if delta_positive else "negative"
        arrow = "↑" if delta_positive else "↓"
        delta_html = f'<div class="metric-delta {delta_class}">{arrow} {delta}</div>'

    st.markdown(f"""
    <div class="metric-card animate-in">
        <div class="metric-label">{icon} {label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def render_metric_row(metrics: list[dict]):
    """Render a row of metric cards.
    
    Args:
        metrics: List of dicts with keys: label, value, delta (optional),
                 delta_positive (optional), icon (optional)
    """
    cols = st.columns(len(metrics))
    for col, metric in zip(cols, metrics):
        with col:
            render_metric_card(
                label=metric["label"],
                value=metric["value"],
                delta=metric.get("delta"),
                delta_positive=metric.get("delta_positive", True),
                icon=metric.get("icon", "📊"),
            )


def render_comparison_card(
    title: str,
    old_scheme: str,
    new_scheme: str,
    old_value: str,
    new_value: str,
    change: str,
):
    """Render a before/after comparison card (MGNREGA vs VB-G RAM G)."""
    st.markdown(f"""
    <div class="info-card" style="text-align: center;">
        <h4 style="color: #E2E8F0; font-size: 1rem; margin-bottom: 1rem;">{title}</h4>
        <div style="display: flex; justify-content: space-around; align-items: center;">
            <div>
                <div style="color: #64748B; font-size: 0.75rem; text-transform: uppercase;">{old_scheme}</div>
                <div style="color: #94A3B8; font-size: 1.5rem; font-weight: 700;">{old_value}</div>
            </div>
            <div style="color: #6366F1; font-size: 1.5rem;">→</div>
            <div>
                <div style="color: #64748B; font-size: 0.75rem; text-transform: uppercase;">{new_scheme}</div>
                <div style="color: #14B8A6; font-size: 1.5rem; font-weight: 700;">{new_value}</div>
            </div>
        </div>
        <div style="margin-top: 0.75rem; color: #F59E0B; font-size: 0.85rem; font-weight: 600;">
            {change}
        </div>
    </div>
    """, unsafe_allow_html=True)
