"""
PolicyPulse — Layer 1: Efficiency Scoring
Assets-per-crore metric, state/district ranking, and quartile classification.
"""

import pandas as pd
import numpy as np
from loguru import logger


def compute_efficiency_scores(panel: pd.DataFrame) -> pd.DataFrame:
    """Compute multi-dimensional efficiency scores for each district.
    
    Efficiency dimensions:
    1. Assets per crore (output efficiency)
    2. Fund utilization rate (absorption capacity)
    3. Person-days per household (employment reach)
    4. Payment timeliness (inverse of delay)
    """
    district_scores = panel.groupby(
        ["state_code", "state_name", "district_name"]
    ).agg({
        "total_works_completed": "sum",
        "total_expenditure": "sum",
        "fund_utilization_pct": "mean",
        "avg_days_per_household": "mean",
        "avg_payment_delay_days": "mean",
        "persondays_generated": "sum",
        "total_wages_paid": "sum",
        "households_provided_work": "sum",
        "women_persondays_pct": "mean",
        "sc_persondays_pct": "mean",
        "st_persondays_pct": "mean",
    }).reset_index()

    # Dimension 1: Assets per crore
    district_scores["assets_per_crore"] = np.where(
        district_scores["total_expenditure"] > 0,
        district_scores["total_works_completed"] / district_scores["total_expenditure"],
        0,
    )

    # Dimension 2: Fund utilization (already have mean)

    # Dimension 3: Employment reach (person-days per household)
    district_scores["persondays_per_household"] = np.where(
        district_scores["households_provided_work"] > 0,
        district_scores["persondays_generated"] * 100000
        / district_scores["households_provided_work"],
        0,
    )

    # Dimension 4: Payment timeliness (inverse — lower delay = better)
    max_delay = district_scores["avg_payment_delay_days"].max()
    district_scores["timeliness_score"] = np.where(
        max_delay > 0,
        1 - (district_scores["avg_payment_delay_days"] / max_delay),
        1,
    )

    # Normalize each dimension to 0–100 scale
    for col in ["assets_per_crore", "fund_utilization_pct",
                 "persondays_per_household", "timeliness_score"]:
        min_val = district_scores[col].min()
        max_val = district_scores[col].max()
        if max_val > min_val:
            district_scores[f"{col}_normalized"] = (
                (district_scores[col] - min_val) / (max_val - min_val) * 100
            )
        else:
            district_scores[f"{col}_normalized"] = 50

    # Composite efficiency index (weighted average)
    weights = {
        "assets_per_crore_normalized": 0.30,
        "fund_utilization_pct_normalized": 0.25,
        "persondays_per_household_normalized": 0.25,
        "timeliness_score_normalized": 0.20,
    }

    district_scores["composite_efficiency"] = sum(
        district_scores[col] * weight
        for col, weight in weights.items()
    )

    # Quartile classification
    district_scores["efficiency_quartile"] = pd.qcut(
        district_scores["composite_efficiency"],
        q=4,
        labels=["Q1-Low", "Q2-Below Avg", "Q3-Above Avg", "Q4-High"],
    )

    # State-level rankings
    district_scores["state_rank"] = (
        district_scores.groupby("state_code")["composite_efficiency"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    district_scores["national_rank"] = (
        district_scores["composite_efficiency"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    logger.info(f"Computed efficiency scores for {len(district_scores)} districts")
    return district_scores


def state_efficiency_summary(district_scores: pd.DataFrame) -> pd.DataFrame:
    """Aggregate district efficiency scores to state level."""
    state_summary = district_scores.groupby(
        ["state_code", "state_name"]
    ).agg({
        "composite_efficiency": ["mean", "median", "std", "min", "max"],
        "assets_per_crore": "mean",
        "fund_utilization_pct": "mean",
        "timeliness_score": "mean",
        "total_expenditure": "sum",
        "total_works_completed": "sum",
    })

    # Flatten multi-level columns
    state_summary.columns = [
        f"{col[0]}_{col[1]}" if col[1] else col[0]
        for col in state_summary.columns
    ]
    state_summary = state_summary.reset_index()

    # Rank states
    state_summary["state_efficiency_rank"] = (
        state_summary["composite_efficiency_mean"]
        .rank(ascending=False, method="min")
        .astype(int)
    )

    return state_summary.sort_values("state_efficiency_rank")


def get_outlier_districts(
    district_scores: pd.DataFrame,
    metric: str = "composite_efficiency",
    n_sigma: float = 2.0,
) -> dict[str, pd.DataFrame]:
    """Identify outlier districts (both high and low performers)."""
    mean = district_scores[metric].mean()
    std = district_scores[metric].std()

    high_outliers = district_scores[
        district_scores[metric] > mean + n_sigma * std
    ].sort_values(metric, ascending=False)

    low_outliers = district_scores[
        district_scores[metric] < mean - n_sigma * std
    ].sort_values(metric)

    logger.info(
        f"Outliers ({n_sigma}σ): {len(high_outliers)} high, {len(low_outliers)} low"
    )

    return {"high_performers": high_outliers, "low_performers": low_outliers}
