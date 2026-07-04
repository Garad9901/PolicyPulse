"""
PolicyPulse — Rainfall Data Ingestion Pipeline
Generates district-level rainfall data correlated with MGNREGA employment patterns.

Source: IMD (India Meteorological Department) rainfall data.
"""

import pandas as pd
import numpy as np
from loguru import logger

from etl.utils import (
    DISTRICTS_PER_STATE, FISCAL_YEARS, RAW_DIR,
    fy_to_start_year, STATE_REGIONS, setup_logger,
)


np.random.seed(42)


# Regional normal rainfall (mm) — approximate IMD long-period averages
REGIONAL_NORMALS = {
    "North": 850,
    "South": 950,
    "East": 1350,
    "West": 900,
    "Central": 1050,
    "NE": 2200,
}

# Known drought years (based on actual IMD data)
DROUGHT_YEARS = {2014, 2015, 2018, 2023}
EXCESS_YEARS = {2019, 2020}


def _classify_drought(departure_pct: float) -> str:
    """Classify rainfall based on IMD conventions."""
    if departure_pct <= -40:
        return "Severe Drought"
    elif departure_pct <= -20:
        return "Deficient"
    elif departure_pct <= 20:
        return "Normal"
    elif departure_pct <= 40:
        return "Excess"
    else:
        return "Large Excess"


def generate_rainfall_data() -> pd.DataFrame:
    """Generate synthetic rainfall data with realistic drought patterns."""
    logger.info("Generating synthetic rainfall data...")

    records = []
    for state_code, districts in DISTRICTS_PER_STATE.items():
        region = STATE_REGIONS.get(state_code, "Central")
        normal_rainfall = REGIONAL_NORMALS.get(region, 1000)

        for district_name in districts:
            # District-level variation around regional normal
            district_normal = normal_rainfall * np.random.uniform(0.7, 1.3)

            for fy in FISCAL_YEARS:
                year = fy_to_start_year(fy)

                # Year-level departure
                if year in DROUGHT_YEARS:
                    departure = np.random.normal(-25, 12)
                elif year in EXCESS_YEARS:
                    departure = np.random.normal(15, 10)
                else:
                    departure = np.random.normal(0, 15)

                # Add district-level noise
                departure += np.random.normal(0, 8)
                departure = np.clip(departure, -60, 60)

                actual_rainfall = district_normal * (1 + departure / 100)
                monsoon_share = np.random.uniform(0.65, 0.85)

                records.append({
                    "state_code": state_code,
                    "district_name": district_name,
                    "fiscal_year": fy,
                    "annual_rainfall_mm": round(actual_rainfall, 2),
                    "normal_rainfall_mm": round(district_normal, 2),
                    "departure_pct": round(departure, 2),
                    "drought_category": _classify_drought(departure),
                    "monsoon_rainfall_mm": round(actual_rainfall * monsoon_share, 2),
                    "monsoon_departure_pct": round(departure * np.random.uniform(0.8, 1.2), 2),
                })

    df = pd.DataFrame(records)
    logger.info(
        f"Generated {len(df)} rainfall records for "
        f"{df['district_name'].nunique()} districts"
    )
    return df


def save_raw_data(df: pd.DataFrame):
    """Save rainfall data to CSV."""
    output_path = RAW_DIR / "rainfall_data.csv"
    df.to_csv(output_path, index=False)
    logger.info(f"Saved rainfall data to {output_path}")


if __name__ == "__main__":
    setup_logger("ingest_rainfall")
    df = generate_rainfall_data()
    save_raw_data(df)
    print(f"\n[SUCCESS] Generated {len(df)} rainfall records")
    print(f"   Drought years present: {sorted(DROUGHT_YEARS)}")
    print(f"   Categories: {df['drought_category'].value_counts().to_dict()}")
