"""
PolicyPulse — Layer 2 API: Transition Risk Model Endpoints
"""

from fastapi import APIRouter, Query
from typing import Optional
from backend.database import get_risk_predictions, get_transition_data, get_feature_importance

router = APIRouter()


@router.get("/risk-scores")
async def get_risk_scores(
    state_code: Optional[str] = Query(None),
    risk_category: Optional[str] = Query(None, description="Low, Medium, or High"),
):
    """Get district-level transition risk predictions."""
    predictions = get_risk_predictions()
    if predictions.empty:
        return {"error": "Risk predictions not available. Run model training first."}

    if state_code:
        predictions = predictions[predictions["state_code"] == state_code]
    if risk_category:
        predictions = predictions[predictions["risk_category"] == risk_category]

    return {
        "total_districts": len(predictions),
        "risk_distribution": predictions["risk_category"].value_counts().to_dict(),
        "data": predictions[[
            "state_code", "district_name", "risk_category", "risk_score",
            "funding_delta_pct", "state_capacity_score",
        ]].to_dict("records")[:100],  # Cap at 100 for API response size
    }


@router.get("/migration-status")
async def get_migration_status(
    state_code: Optional[str] = Query(None),
    latest_only: bool = Query(True),
):
    """Get state-level VB-G RAM G migration progress."""
    transition = get_transition_data()
    if transition.empty:
        return {"error": "Transition data not available"}

    if state_code:
        transition = transition[transition["state_code"] == state_code]

    if latest_only:
        transition = transition.sort_values("report_date").groupby("state_code").last().reset_index()

    return {
        "data": transition.to_dict("records"),
    }


@router.get("/funding-delta")
async def get_funding_delta(
    state_code: Optional[str] = Query(None),
    threshold_pct: float = Query(-20, description="Flag districts below this delta %"),
):
    """Get funding delta analysis: historical demand vs normative allocation."""
    predictions = get_risk_predictions()
    if predictions.empty:
        return {"error": "Risk predictions not available"}

    if state_code:
        predictions = predictions[predictions["state_code"] == state_code]

    flagged = predictions[predictions["funding_delta_pct"] < threshold_pct]

    return {
        "threshold_pct": threshold_pct,
        "total_flagged": len(flagged),
        "flagged_districts": flagged[[
            "state_code", "district_name", "historical_avg_draw",
            "normative_allocation", "funding_delta_pct",
        ]].sort_values("funding_delta_pct").to_dict("records"),
    }


@router.get("/feature-importance")
async def get_feature_importance_endpoint():
    """Get model feature importance rankings."""
    importance = get_feature_importance()
    if importance.empty:
        return {"error": "Feature importance not available"}

    return {"data": importance.to_dict("records")}
