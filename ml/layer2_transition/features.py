"""
PolicyPulse — Layer 2: Feature Engineering
Constructs features for the transition risk classifier.

Features capture the gap between a district's historical demand-based draw
and what the new normative formula would allocate.
"""

import pandas as pd
import numpy as np
from loguru import logger


def engineer_features(panel: pd.DataFrame) -> pd.DataFrame:
    """Build feature matrix for the transition risk model.
    
    Features:
    1. Historical demand metrics (avg, trend, volatility)
    2. Normative allocation estimate (formula-based)
    3. Funding delta (historical vs normative)
    4. State capacity indicators
    5. Participation demographics
    6. Payment performance
    """
    # Aggregate to district level (most recent 5 years for recency weighting)
    recent = panel[panel["fiscal_year"].isin([
        "2020-21", "2021-22", "2022-23", "2023-24", "2024-25"
    ])].copy()

    features = recent.groupby(
        ["state_code", "state_name", "district_name", "region"]
    ).agg({
        # Historical demand
        "persondays_generated": ["mean", "std", "max"],
        "total_wages_paid": ["mean", "sum"],
        "households_provided_work": ["mean", "sum"],
        
        # Utilization & efficiency
        "fund_utilization_pct": ["mean", "std"],
        "total_funds_available": ["mean"],
        "total_expenditure": ["mean", "sum"],
        "assets_per_crore": ["mean"],
        
        # Demographics
        "women_persondays_pct": ["mean"],
        "sc_persondays_pct": ["mean"],
        "st_persondays_pct": ["mean"],
        
        # Payment performance
        "avg_payment_delay_days": ["mean", "max"],
        
        # Rainfall
        "departure_pct": ["mean", "std"],
    }).reset_index()

    # Flatten multi-level columns
    features.columns = [
        f"{col[0]}_{col[1]}" if col[1] else col[0]
        for col in features.columns
    ]

    # --- Normative Allocation Estimate ---
    # The VB-G RAM G normative formula allocates based on:
    # 1. Rural population share (proxy: historical household count)
    # 2. State-wise cost norms
    # 3. Performance weightage
    # We simulate this using available metrics
    
    # Scale national allocation dynamically to match the scale of the historical dataset (with a slight squeeze)
    total_national_allocation = features["total_expenditure_mean"].sum() * 0.95
    
    # Population proxy: historical households served
    total_households = features["households_provided_work_sum"].sum()
    features["pop_share"] = (
        features["households_provided_work_sum"] / total_households
    )
    
    # Performance weight: 30% based on utilization, 70% on population
    features["performance_weight"] = (
        features["fund_utilization_pct_mean"] / 100
    ).clip(0.3, 1.0)
    
    features["normative_allocation"] = (
        total_national_allocation
        * (0.70 * features["pop_share"]
           + 0.30 * features["pop_share"] * features["performance_weight"])
    )

    # --- Funding Delta ---
    features["historical_avg_draw"] = features["total_expenditure_mean"]
    features["funding_delta"] = (
        features["normative_allocation"] - features["historical_avg_draw"]
    )
    features["funding_delta_pct"] = np.where(
        features["historical_avg_draw"] > 0,
        (features["funding_delta"] / features["historical_avg_draw"]) * 100,
        0,
    )

    # --- Demand Volatility ---
    features["demand_volatility"] = np.where(
        features["persondays_generated_mean"] > 0,
        features["persondays_generated_std"] / features["persondays_generated_mean"],
        0,
    )

    # --- Drought Exposure ---
    features["drought_exposure"] = (-features["departure_pct_mean"]).clip(lower=0)
    features["rainfall_volatility"] = features["departure_pct_std"].fillna(0)

    # --- State Capacity Score ---
    # Composite: utilization + timeliness + consistency
    max_delay = features["avg_payment_delay_days_max"].max()
    features["state_capacity_score"] = (
        0.40 * (features["fund_utilization_pct_mean"] / 100)
        + 0.30 * (1 - features["avg_payment_delay_days_mean"] / max(max_delay, 1))
        + 0.30 * (1 - features["demand_volatility"].clip(0, 1))
    ) * 100

    # --- Generate Risk Labels ---
    # Districts with large negative funding deltas AND low capacity = HIGH risk
    risk_score = (
        0.40 * (-features["funding_delta_pct"]).clip(lower=0) / 100
        + 0.25 * (1 - features["state_capacity_score"] / 100)
        + 0.20 * features["demand_volatility"].clip(0, 1)
        + 0.15 * (features["avg_payment_delay_days_mean"] / max(max_delay, 1))
    )
    risk_score = risk_score.clip(0, 1)

    features["risk_score"] = risk_score
    features["risk_category"] = pd.cut(
        risk_score,
        bins=[0, 0.18, 0.25, 1.01],
        labels=["Low", "Medium", "High"],
    )

    logger.info(f"Engineered {len(features)} district feature vectors")
    logger.info(f"Risk distribution: {features['risk_category'].value_counts().to_dict()}")

    return features


def get_feature_columns() -> list[str]:
    """Return the list of feature columns used for model training."""
    return [
        "persondays_generated_mean",
        "persondays_generated_std",
        "persondays_generated_max",
        "total_wages_paid_mean",
        "fund_utilization_pct_mean",
        "fund_utilization_pct_std",
        "assets_per_crore_mean",
        "women_persondays_pct_mean",
        "sc_persondays_pct_mean",
        "st_persondays_pct_mean",
        "avg_payment_delay_days_mean",
        "avg_payment_delay_days_max",
        "funding_delta_pct",
        "demand_volatility",
        "drought_exposure",
        "rainfall_volatility",
        "state_capacity_score",
        "normative_allocation",
        "historical_avg_draw",
    ]
