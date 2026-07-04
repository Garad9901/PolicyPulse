"""
PolicyPulse — Layer 1 API: Historical Impact Analytics Endpoints
"""

from fastapi import APIRouter, Query
from typing import Optional
from backend.database import get_panel_data, get_budget_data

router = APIRouter()


@router.get("/trends")
async def get_trends(
    state_code: Optional[str] = Query(None, description="Filter by state code"),
    metric: str = Query("persondays_generated", description="Metric to trend"),
):
    """Get time-series trends for a metric, optionally filtered by state."""
    panel = get_panel_data()
    if panel.empty:
        return {"error": "Panel data not loaded. Run ETL pipeline first."}

    if state_code:
        panel = panel[panel["state_code"] == state_code]

    trends = panel.groupby("fiscal_year").agg({
        metric: ["sum", "mean", "std"],
        "state_code": "nunique",
        "district_name": "nunique",
    }).reset_index()

    trends.columns = ["fiscal_year", f"{metric}_total", f"{metric}_avg",
                       f"{metric}_std", "n_states", "n_districts"]

    return {
        "metric": metric,
        "state_filter": state_code,
        "data": trends.to_dict("records"),
    }


@router.get("/efficiency")
async def get_efficiency(
    top_n: int = Query(20, description="Number of top districts"),
    state_code: Optional[str] = Query(None),
):
    """Get top districts by assets-per-crore efficiency."""
    panel = get_panel_data()
    if panel.empty:
        return {"error": "Panel data not loaded"}

    if state_code:
        panel = panel[panel["state_code"] == state_code]

    district_avg = panel.groupby(["state_code", "state_name", "district_name"]).agg({
        "assets_per_crore": "mean",
        "fund_utilization_pct": "mean",
        "total_expenditure": "sum",
        "total_works_completed": "sum",
    }).reset_index()

    district_avg = district_avg.sort_values("assets_per_crore", ascending=False).head(top_n)

    return {"top_districts": district_avg.to_dict("records")}


@router.get("/budget-trends")
async def get_budget_trends():
    """Get MGNREGA and VB-G RAM G budget allocation trends."""
    budget = get_budget_data()
    if budget.empty:
        return {"error": "Budget data not loaded"}

    import numpy as np
    return {"data": budget.replace({np.nan: None}).to_dict("records")}


@router.get("/state-comparison")
async def get_state_comparison(
    fiscal_year: Optional[str] = Query(None),
    metric: str = Query("persondays_generated"),
):
    """Compare states on a given metric."""
    panel = get_panel_data()
    if panel.empty:
        return {"error": "Panel data not loaded"}

    if fiscal_year:
        panel = panel[panel["fiscal_year"] == fiscal_year]

    state_data = panel.groupby(["state_code", "state_name"]).agg({
        metric: ["sum", "mean"],
        "district_name": "nunique",
    }).reset_index()

    state_data.columns = ["state_code", "state_name", f"{metric}_total",
                           f"{metric}_avg", "n_districts"]
    state_data = state_data.sort_values(f"{metric}_total", ascending=False)

    return {
        "metric": metric,
        "fiscal_year": fiscal_year or "all",
        "data": state_data.to_dict("records"),
    }
