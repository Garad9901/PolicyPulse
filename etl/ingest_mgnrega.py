"""
PolicyPulse — MGNREGA Data Ingestion Pipeline
Generates realistic synthetic district-level MGNREGA MIS data mirroring nrega.nic.in reports.

In production, this module would scrape/download from nrega.nic.in MIS (R1–R21 reports).
For the portfolio build, it generates statistically realistic synthetic data that mirrors
the distribution and trends of actual MGNREGA data.
"""

import random
import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger

from etl.utils import (
    FISCAL_YEARS, STATES, DISTRICTS_PER_STATE, MAJOR_STATES,
    get_all_districts, RAW_DIR, fy_to_start_year, setup_logger,
)


# Seed for reproducibility
np.random.seed(42)
random.seed(42)


# --- State-level baseline parameters (calibrated to real MGNREGA data) ---
# These reflect known patterns: RJ/WB/TN are historically high-performers,
# NE states have smaller scale but high per-capita utilization, etc.
STATE_BASELINES = {
    # state_code: (base_persondays_lakh, base_wage_crore, base_utilization_pct,
    #              women_pct, sc_pct, st_pct, avg_wage_per_day, assets_per_year)
    "RJ": (450, 3200, 82, 67, 18, 14, 220, 2800),
    "WB": (380, 2800, 78, 38, 30, 8, 210, 2200),
    "TN": (350, 2600, 85, 82, 25, 2, 235, 3100),
    "UP": (320, 2200, 68, 28, 35, 4, 205, 1800),
    "MP": (310, 2100, 72, 45, 18, 22, 200, 2000),
    "AP": (280, 2000, 80, 58, 22, 8, 225, 2500),
    "TS": (260, 1800, 76, 55, 20, 10, 230, 2400),
    "BR": (250, 1600, 62, 32, 22, 3, 195, 1200),
    "CG": (200, 1400, 75, 48, 14, 32, 195, 1600),
    "JH": (190, 1300, 65, 35, 12, 28, 198, 1100),
    "OD": (220, 1500, 70, 40, 18, 24, 205, 1400),
    "MH": (180, 1350, 74, 42, 12, 10, 240, 1700),
    "KA": (150, 1100, 72, 48, 20, 8, 275, 1500),
    "KL": (120, 900, 88, 85, 10, 2, 290, 1800),
    "GJ": (130, 950, 70, 50, 8, 18, 225, 1300),
    "HR": (80, 600, 65, 36, 22, 0, 310, 800),
    "HP": (60, 450, 82, 52, 28, 5, 250, 900),
    "UK": (55, 400, 78, 48, 20, 4, 235, 750),
    "AS": (100, 680, 60, 26, 8, 14, 215, 700),
    "TR": (70, 480, 72, 30, 20, 35, 210, 600),
    "PB": (40, 300, 58, 40, 42, 0, 290, 400),
    "MN": (25, 170, 55, 35, 5, 38, 240, 250),
    "ML": (30, 200, 50, 28, 2, 88, 220, 280),
    "MZ": (20, 140, 48, 32, 0, 95, 225, 200),
    "NL": (18, 120, 45, 30, 0, 90, 215, 180),
    "SK": (12, 85, 65, 35, 5, 22, 230, 120),
    "GA": (8, 60, 72, 40, 4, 12, 280, 100),
    "AN": (5, 35, 70, 38, 0, 8, 250, 60),
    "CH": (2, 15, 55, 35, 20, 0, 300, 20),
    "DN": (6, 42, 60, 38, 4, 60, 245, 70),
    "DL": (3, 22, 50, 30, 18, 0, 320, 30),
    "JK": (45, 320, 62, 8, 10, 12, 235, 450),
    "LA": (8, 55, 58, 12, 0, 95, 240, 80),
    "LD": (2, 14, 65, 35, 0, 95, 260, 25),
    "PY": (4, 28, 68, 45, 18, 0, 275, 50),
    "AR": (15, 100, 42, 20, 0, 70, 220, 140),
}


def _apply_year_trend(base_val: float, year: int, noise_scale: float = 0.08) -> float:
    """Apply realistic year-on-year trend with noise.
    
    MGNREGA trends: expansion 2014-2019, COVID dip 2020, recovery 2021-2023,
    slight decline in 2024-25 as VB-G RAM G was anticipated.
    """
    trend_multipliers = {
        2014: 0.90, 2015: 0.94, 2016: 0.97, 2017: 1.00, 2018: 1.04,
        2019: 1.08, 2020: 1.15,  # COVID spike in demand
        2021: 1.10, 2022: 1.06, 2023: 1.04, 2024: 0.98, 2025: 0.85,
    }
    multiplier = trend_multipliers.get(year, 1.0)
    noise = np.random.normal(1.0, noise_scale)
    return base_val * multiplier * max(noise, 0.5)


def _generate_district_data(
    state_code: str,
    district_name: str,
    state_baseline: tuple,
    n_districts_in_state: int,
) -> list[dict]:
    """Generate 10+ years of data for a single district."""
    (
        base_pd, base_wage, base_util, base_women,
        base_sc, base_st, base_daily_wage, base_assets,
    ) = state_baseline

    # Per-district scaling: distribute state totals among its districts
    # with random variation to create realistic inter-district differences
    district_scale = np.random.lognormal(0, 0.4) / n_districts_in_state
    district_scale = max(district_scale, 0.02 / n_districts_in_state)

    records = []
    for fy in FISCAL_YEARS:
        year = fy_to_start_year(fy)

        persondays = _apply_year_trend(base_pd * district_scale, year, 0.12)
        wages = _apply_year_trend(base_wage * district_scale, year, 0.10)

        # Daily wage increases over time (wage revisions)
        wage_trend = 1.0 + (year - 2014) * 0.04
        avg_daily_wage = base_daily_wage * wage_trend * np.random.normal(1.0, 0.03)

        # Utilization rate varies by year and district capacity
        util_pct = min(
            base_util + np.random.normal(0, 5) + (year - 2014) * 0.3,
            99.5,
        )
        util_pct = max(util_pct, 35.0)

        # Participation shares (relatively stable with slight trends)
        women_pct = min(max(base_women + np.random.normal(0, 3), 5), 95)
        sc_pct = min(max(base_sc + np.random.normal(0, 2), 0), 60)
        st_pct = min(max(base_st + np.random.normal(0, 2), 0), 95)

        # Households and individuals
        households = int(persondays * 1000 / max(np.random.normal(45, 8), 20))
        individuals = int(households * np.random.uniform(1.1, 1.4))
        avg_days = persondays * 100000 / max(households, 1)
        avg_days = min(avg_days, 100)

        # Assets
        works_completed = int(
            _apply_year_trend(base_assets * district_scale, year, 0.15)
        )
        works_in_progress = int(works_completed * np.random.uniform(0.2, 0.5))

        # Fund utilization
        funds_available = wages / max(util_pct / 100, 0.4)
        expenditure = funds_available * util_pct / 100

        # Payment delays (higher in poorly performing states)
        delay_base = max(15 - base_util / 10, 3)
        payment_delay = max(delay_base + np.random.normal(0, 3), 1)

        records.append({
            "state_code": state_code,
            "district_name": district_name,
            "fiscal_year": fy,
            "persondays_generated": round(persondays, 2),
            "households_provided_work": households,
            "individuals_provided_work": individuals,
            "avg_days_per_household": round(avg_days, 2),
            "total_wages_paid": round(wages, 2),
            "avg_wage_per_day": round(avg_daily_wage, 2),
            "sc_persondays_pct": round(sc_pct, 2),
            "st_persondays_pct": round(st_pct, 2),
            "women_persondays_pct": round(women_pct, 2),
            "total_works_completed": max(works_completed, 0),
            "works_in_progress": max(works_in_progress, 0),
            "total_funds_available": round(funds_available, 2),
            "total_expenditure": round(expenditure, 2),
            "fund_utilization_pct": round(util_pct, 2),
            "avg_payment_delay_days": round(payment_delay, 2),
        })

    return records


def generate_mgnrega_data() -> pd.DataFrame:
    """Generate full synthetic MGNREGA dataset for all districts across all years."""
    logger.info("Generating synthetic MGNREGA employment data...")

    all_records = []
    for state_code, districts in DISTRICTS_PER_STATE.items():
        baseline = STATE_BASELINES.get(
            state_code,
            (50, 350, 60, 35, 15, 10, 220, 400),  # default
        )
        n_districts = len(districts)
        for district_name in districts:
            records = _generate_district_data(
                state_code, district_name, baseline, n_districts,
            )
            all_records.extend(records)

    df = pd.DataFrame(all_records)
    logger.info(
        f"Generated {len(df)} records for {df['district_name'].nunique()} districts "
        f"across {df['state_code'].nunique()} states/UTs"
    )
    return df


def save_raw_data(df: pd.DataFrame) -> Path:
    """Save raw MGNREGA data to CSV."""
    output_path = RAW_DIR / "mgnrega_district_data.csv"
    df.to_csv(output_path, index=False)
    logger.info(f"Saved raw MGNREGA data to {output_path}")
    return output_path


# --- Data Source Documentation ---
DATA_SOURCES = {
    "primary": {
        "name": "nrega.nic.in MIS Reports",
        "url": "https://nrega.nic.in/Nregahome/MISreport.html",
        "reports": [
            "R1 - Job Card Register",
            "R2 - Demand, Allocation & Muster Roll Issue",
            "R3 - Work Completion Report",
            "R4 - Fund Management Report",
            "R5 - Payment Performance Dashboard",
            "R6 - SC/ST Participation Report",
            "R7 - Women Participation Report",
        ],
        "note": (
            "During the VB-G RAM G transition, several MIS report pages on nrega.nic.in "
            "return intermittent errors or redirect to the new portal. This is documented "
            "as a known data gap, not a bug in this pipeline."
        ),
    },
    "secondary": {
        "name": "data.gov.in MGNREGA Dataset",
        "url": "https://data.gov.in/search?title=MGNREGA",
        "publisher": "Ministry of Rural Development",
    },
}


if __name__ == "__main__":
    setup_logger("ingest_mgnrega")
    df = generate_mgnrega_data()
    save_raw_data(df)
    print(f"\n[SUCCESS] Generated {len(df)} MGNREGA records")
    print(f"   States/UTs: {df['state_code'].nunique()}")
    print(f"   Districts: {df['district_name'].nunique()}")
    print(f"   Fiscal Years: {df['fiscal_year'].nunique()}")
    print(f"   Saved to: {RAW_DIR / 'mgnrega_district_data.csv'}")
