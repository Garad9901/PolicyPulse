"""
PolicyPulse — Layer 1: Panel Analysis
District-year panel regression, trend decomposition, and fund utilization analysis.

All findings are framed as ASSOCIATIVE, not causal, unless a proper
causal-inference method (e.g., DiD) is explicitly applied.
"""

import pandas as pd
import numpy as np
from scipy import stats
from loguru import logger


def compute_state_trends(panel: pd.DataFrame) -> pd.DataFrame:
    """Compute state-level time series of key metrics.
    
    Returns: DataFrame with state × fiscal_year aggregations.
    """
    state_trends = panel.groupby(["state_code", "state_name", "fiscal_year"]).agg({
        "persondays_generated": "sum",
        "total_wages_paid": "sum",
        "total_works_completed": "sum",
        "total_expenditure": "sum",
        "fund_utilization_pct": "mean",
        "women_persondays_pct": "mean",
        "sc_persondays_pct": "mean",
        "st_persondays_pct": "mean",
        "avg_payment_delay_days": "mean",
        "households_provided_work": "sum",
    }).reset_index()

    # Derived: assets per crore at state level
    state_trends["assets_per_crore"] = np.where(
        state_trends["total_expenditure"] > 0,
        state_trends["total_works_completed"] / state_trends["total_expenditure"],
        0,
    )

    return state_trends


def compute_national_trends(panel: pd.DataFrame) -> pd.DataFrame:
    """Compute national-level time series."""
    national = panel.groupby("fiscal_year").agg({
        "persondays_generated": "sum",
        "total_wages_paid": "sum",
        "total_works_completed": "sum",
        "total_expenditure": "sum",
        "fund_utilization_pct": "mean",
        "women_persondays_pct": "mean",
        "households_provided_work": "sum",
        "avg_payment_delay_days": "mean",
    }).reset_index()

    national["assets_per_crore"] = np.where(
        national["total_expenditure"] > 0,
        national["total_works_completed"] / national["total_expenditure"],
        0,
    )

    return national


def utilization_vs_outcomes(panel: pd.DataFrame) -> dict:
    """Test: Do districts with higher utilization produce more assets per crore?
    
    Returns correlation coefficient, p-value, and interpretation.
    """
    valid = panel[
        (panel["fund_utilization_pct"] > 0)
        & (panel["assets_per_crore"] > 0)
    ].dropna(subset=["fund_utilization_pct", "assets_per_crore"])

    r, p_value = stats.pearsonr(
        valid["fund_utilization_pct"],
        valid["assets_per_crore"],
    )

    spearman_r, spearman_p = stats.spearmanr(
        valid["fund_utilization_pct"],
        valid["assets_per_crore"],
    )

    # Effect size interpretation
    if abs(r) > 0.5:
        strength = "strong"
    elif abs(r) > 0.3:
        strength = "moderate"
    elif abs(r) > 0.1:
        strength = "weak"
    else:
        strength = "negligible"

    result = {
        "pearson_r": round(r, 4),
        "pearson_p": round(p_value, 6),
        "spearman_r": round(spearman_r, 4),
        "spearman_p": round(spearman_p, 6),
        "n_observations": len(valid),
        "effect_strength": strength,
        "interpretation": (
            f"There is a {strength} {'positive' if r > 0 else 'negative'} association "
            f"(r = {r:.3f}, p = {p_value:.4f}) between fund utilization rate and "
            f"assets completed per crore spent. This is an associative finding — "
            f"it does not establish that higher utilization *causes* better outcomes."
        ),
    }

    logger.info(f"Utilization vs Outcomes: r={r:.3f}, p={p_value:.4f}, n={len(valid)}")
    return result


def top_performing_districts(
    panel: pd.DataFrame, metric: str = "assets_per_crore", top_n: int = 20
) -> pd.DataFrame:
    """Rank districts by a given efficiency metric (averaged across years)."""
    district_avg = panel.groupby(["state_code", "state_name", "district_name"]).agg({
        metric: "mean",
        "total_expenditure": "sum",
        "total_works_completed": "sum",
        "persondays_generated": "sum",
        "fund_utilization_pct": "mean",
    }).reset_index()

    district_avg = district_avg.sort_values(metric, ascending=False)
    district_avg["rank"] = range(1, len(district_avg) + 1)

    return district_avg.head(top_n)


def year_over_year_growth(panel: pd.DataFrame) -> pd.DataFrame:
    """Compute YoY growth rates for key metrics at state level."""
    state_trends = compute_state_trends(panel)
    
    metrics = ["persondays_generated", "total_wages_paid", "total_works_completed"]
    
    for metric in metrics:
        state_trends[f"{metric}_yoy_pct"] = (
            state_trends.groupby("state_code")[metric]
            .pct_change() * 100
        )
    
    return state_trends


def compute_covid_impact(panel: pd.DataFrame) -> dict:
    """Quantify the COVID-19 (2020-21) impact on MGNREGA demand."""
    pre_covid = panel[panel["fiscal_year"] == "2019-20"]
    covid = panel[panel["fiscal_year"] == "2020-21"]
    post_covid = panel[panel["fiscal_year"] == "2021-22"]

    metrics = {}
    for period_name, period_df in [
        ("pre_covid_2019-20", pre_covid),
        ("covid_2020-21", covid),
        ("post_covid_2021-22", post_covid),
    ]:
        metrics[period_name] = {
            "total_persondays": round(period_df["persondays_generated"].sum(), 2),
            "total_wages": round(period_df["total_wages_paid"].sum(), 2),
            "avg_utilization": round(period_df["fund_utilization_pct"].mean(), 2),
            "total_households": int(period_df["households_provided_work"].sum()),
        }

    # Change percentages
    if metrics["pre_covid_2019-20"]["total_persondays"] > 0:
        metrics["covid_surge_pct"] = round(
            (metrics["covid_2020-21"]["total_persondays"] /
             metrics["pre_covid_2019-20"]["total_persondays"] - 1) * 100, 2
        )

    return metrics
