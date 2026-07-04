"""
PolicyPulse — Dashboard API: Aggregated KPI Endpoints
"""

from fastapi import APIRouter
import pandas as pd
from backend.database import (
    get_panel_data, get_budget_data, get_transition_data,
    get_risk_predictions, get_news_corpus,
)

router = APIRouter()


@router.get("/summary")
async def get_dashboard_summary():
    """Aggregated KPIs for the dashboard landing page."""
    panel = get_panel_data()
    budget = get_budget_data()
    transition = get_transition_data()
    risk = get_risk_predictions()
    corpus = get_news_corpus()

    summary = {
        "employment": {},
        "budget": {},
        "transition": {},
        "sentiment": {},
    }

    # Employment KPIs
    if not panel.empty:
        summary["employment"] = {
            "total_persondays_lakh": float(round(panel["persondays_generated"].sum(), 2)),
            "total_wages_crore": float(round(panel["total_wages_paid"].sum(), 2)),
            "total_assets": int(panel["total_works_completed"].sum()),
            "total_districts": int(panel["district_name"].nunique()),
            "total_states": int(panel["state_code"].nunique()),
            "fiscal_years": sorted(panel["fiscal_year"].unique().tolist()),
            "avg_utilization": float(round(panel["fund_utilization_pct"].mean(), 2)),
            "avg_women_pct": float(round(panel["women_persondays_pct"].mean(), 2)),
        }

    # Budget KPIs
    if not budget.empty:
        mgnrega = budget[budget["scheme"] == "MGNREGA"]
        vbg = budget[budget["scheme"] == "VB-G RAM G"]
        summary["budget"] = {
            "mgnrega_total_allocated": float(round(mgnrega["budget_estimate"].sum(), 2)),
            "vbg_ramg_allocation": float(round(vbg["budget_estimate"].sum(), 2))
                if not vbg.empty and pd.notna(vbg["budget_estimate"].sum()) else None,
            "latest_year": str(budget["fiscal_year"].max()),
        }

    # Transition KPIs
    if not transition.empty:
        latest = transition.sort_values("report_date").groupby("state_code").last()
        summary["transition"] = {
            "states_completed": int((latest["migration_phase"] == "Completed").sum()),
            "states_in_progress": int((latest["migration_phase"] == "In Progress").sum()),
            "states_not_started": int((latest["migration_phase"] == "Not Started").sum()),
            "avg_workers_migrated_pct": float(round(latest["workers_migrated_pct"].mean(), 2)),
        }

    # Sentiment KPIs
    if not corpus.empty:
        summary["sentiment"] = {
            "total_articles": int(len(corpus)),
            "avg_sentiment": float(round(corpus["sentiment_score"].mean(), 3)),
            "sentiment_distribution": {
                str(k): int(v)
                for k, v in corpus["sentiment_label"].value_counts().to_dict().items()
            },
        }

    return summary
