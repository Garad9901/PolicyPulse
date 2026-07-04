"""
PolicyPulse — Panel Dataset Assembly
Joins employment, budget, rainfall, and transition data into a unified panel dataset.

Output: district × fiscal_year panel with all metrics joined.
"""

import random
import pandas as pd
import numpy as np
from loguru import logger

from etl.utils import (
    PROCESSED_DIR, STATES, DISTRICTS_PER_STATE, MAJOR_STATES,
    STATE_REGIONS, UTS, setup_logger,
)


np.random.seed(42)
random.seed(42)


def _generate_transition_status() -> pd.DataFrame:
    """Generate state-level VB-G RAM G transition status data."""
    logger.info("Generating transition status data...")

    records = []
    report_dates = pd.date_range("2025-12-01", "2026-06-30", freq="MS")

    # States vary in migration progress
    state_speed = {}
    for state_code in STATES:
        if state_code in {"KL", "TN", "AP", "TS", "KA"}:
            speed = "fast"  # Tech-ready southern states
        elif state_code in {"RJ", "MP", "GJ", "MH", "HR"}:
            speed = "medium"
        elif state_code in {"BR", "JH", "UP", "AS"}:
            speed = "slow"  # Large, capacity-constrained states
        elif state_code in UTS:
            speed = "fast"
        else:
            speed = "medium"
        state_speed[state_code] = speed

    for state_code in STATES:
        speed = state_speed[state_code]

        for i, date in enumerate(report_dates):
            month_progress = i / len(report_dates)

            if speed == "fast":
                base_progress = min(month_progress * 1.4, 1.0)
            elif speed == "medium":
                base_progress = min(month_progress * 1.0, 0.95)
            else:
                base_progress = min(month_progress * 0.6, 0.80)

            noise = np.random.uniform(-0.05, 0.05)
            workers_pct = round(min(max(base_progress + noise, 0) * 100, 100), 2)
            cards_pct = round(min(max(base_progress + noise * 0.8 + 0.05, 0) * 100, 100), 2)
            muster_pct = round(min(max(base_progress + noise * 1.2 - 0.03, 0) * 100, 100), 2)

            if workers_pct >= 95:
                phase = "Completed"
            elif workers_pct >= 20:
                phase = "In Progress"
            else:
                phase = "Not Started"

            bio_ready = workers_pct >= 40 or speed == "fast"
            app_deployed = workers_pct >= 30
            satellite_active = workers_pct >= 50

            issues = []
            if workers_pct < 50 and speed == "slow":
                issues.append("Staff training delays")
            if not bio_ready:
                issues.append("Biometric infra pending")
            if workers_pct < 60:
                issues.append("Connectivity issues in remote blocks")

            records.append({
                "state_code": state_code,
                "report_date": date.strftime("%Y-%m-%d"),
                "migration_phase": phase,
                "workers_migrated_pct": workers_pct,
                "job_cards_migrated_pct": cards_pct,
                "muster_rolls_migrated_pct": muster_pct,
                "biometric_infra_ready": bio_ready,
                "mobile_app_deployed": app_deployed,
                "satellite_mapping_active": satellite_active,
                "reported_issues": "; ".join(issues) if issues else None,
            })

    return pd.DataFrame(records)


def build_panel_dataset() -> pd.DataFrame:
    """Join all cleaned datasets into a single panel."""
    logger.info("Building panel dataset...")

    # Load cleaned data
    emp_df = pd.read_csv(PROCESSED_DIR / "employment_data_clean.csv")
    rain_df = pd.read_csv(PROCESSED_DIR / "rainfall_data_clean.csv")
    budget_df = pd.read_csv(PROCESSED_DIR / "budget_data_clean.csv")

    # Join employment + rainfall on (state_code, district_name, fiscal_year)
    panel = emp_df.merge(
        rain_df,
        on=["state_code", "district_name", "fiscal_year"],
        how="left",
        suffixes=("", "_rain"),
    )

    # Add budget data (national level, joins on fiscal_year)
    mgnrega_budget = budget_df[budget_df["scheme"] == "MGNREGA"][
        ["fiscal_year", "budget_estimate", "revised_estimate", "actual_expenditure"]
    ].rename(columns={
        "budget_estimate": "national_budget_estimate",
        "revised_estimate": "national_revised_estimate",
        "actual_expenditure": "national_actual_expenditure",
    })
    panel = panel.merge(mgnrega_budget, on="fiscal_year", how="left")

    # Add state metadata
    panel["state_name"] = panel["state_code"].map(STATES)
    panel["region"] = panel["state_code"].map(STATE_REGIONS)
    panel["is_ut"] = panel["state_code"].isin(UTS)

    # Derived metrics
    panel["assets_per_crore"] = np.where(
        panel["total_expenditure"] > 0,
        panel["total_works_completed"] / panel["total_expenditure"],
        0,
    )
    panel["efficiency_quartile"] = pd.qcut(
        panel["assets_per_crore"].clip(lower=0),
        q=4,
        labels=["Q1-Low", "Q2", "Q3", "Q4-High"],
    )

    # Save panel
    panel.to_csv(PROCESSED_DIR / "panel_dataset.csv", index=False)
    logger.info(f"Panel dataset: {len(panel)} rows, {len(panel.columns)} columns")

    return panel


def save_transition_data():
    """Generate and save transition status data."""
    transition_df = _generate_transition_status()
    transition_df.to_csv(PROCESSED_DIR / "transition_status.csv", index=False)
    logger.info(f"Transition status: {len(transition_df)} records")
    return transition_df


if __name__ == "__main__":
    setup_logger("join")
    panel = build_panel_dataset()
    transition = save_transition_data()
    print(f"\n[SUCCESS] Panel dataset: {len(panel)} rows × {len(panel.columns)} columns")
    print(f"[SUCCESS] Transition status: {len(transition)} records")
    print(f"   States: {panel['state_code'].nunique()}")
    print(f"   Districts: {panel['district_name'].nunique()}")
    print(f"   Fiscal years: {panel['fiscal_year'].nunique()}")
