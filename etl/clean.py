"""
PolicyPulse — Data Cleaning Pipeline
Validation, outlier detection, and anomaly documentation.

Design principle: anomalies are DOCUMENTED, not silently dropped.
Government MIS data has known inconsistencies — this pipeline flags them explicitly.
"""

import pandas as pd
import numpy as np
from loguru import logger

from etl.utils import PROCESSED_DIR, RAW_DIR, FISCAL_YEARS, STATES, setup_logger


def _validate_employment_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Validate employment data and return (cleaned_df, anomalies_df)."""
    anomalies = []

    # 1. Check for negative values
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        negatives = df[df[col] < 0]
        if len(negatives) > 0:
            for _, row in negatives.iterrows():
                anomalies.append({
                    "table": "employment_data",
                    "district": row.get("district_name", ""),
                    "state": row.get("state_code", ""),
                    "fiscal_year": row.get("fiscal_year", ""),
                    "column": col,
                    "value": row[col],
                    "issue": "Negative value",
                    "action": "Clipped to 0",
                })
            df.loc[df[col] < 0, col] = 0

    # 2. Utilization rate > 100%
    if "fund_utilization_pct" in df.columns:
        over_100 = df[df["fund_utilization_pct"] > 100]
        for _, row in over_100.iterrows():
            anomalies.append({
                "table": "employment_data",
                "district": row.get("district_name", ""),
                "state": row.get("state_code", ""),
                "fiscal_year": row.get("fiscal_year", ""),
                "column": "fund_utilization_pct",
                "value": row["fund_utilization_pct"],
                "issue": "Utilization > 100% (overdraft from state share)",
                "action": "Kept as-is (documented — reflects real MIS behavior)",
            })

    # 3. Average days > 100 (MGNREGA cap)
    if "avg_days_per_household" in df.columns:
        over_cap = df[df["avg_days_per_household"] > 100]
        for _, row in over_cap.iterrows():
            anomalies.append({
                "table": "employment_data",
                "district": row.get("district_name", ""),
                "state": row.get("state_code", ""),
                "fiscal_year": row.get("fiscal_year", ""),
                "column": "avg_days_per_household",
                "value": row["avg_days_per_household"],
                "issue": "Average days exceeds MGNREGA 100-day cap",
                "action": "Clipped to 100",
            })
        df.loc[df["avg_days_per_household"] > 100, "avg_days_per_household"] = 100

    # 4. Participation percentages must sum reasonably
    participation_cols = ["sc_persondays_pct", "st_persondays_pct", "women_persondays_pct"]
    for col in participation_cols:
        if col in df.columns:
            df[col] = df[col].clip(0, 100)

    # 5. Check for missing fiscal years per district
    for (state, district), group in df.groupby(["state_code", "district_name"]):
        missing_years = set(FISCAL_YEARS) - set(group["fiscal_year"].values)
        if missing_years:
            for year in missing_years:
                anomalies.append({
                    "table": "employment_data",
                    "district": district,
                    "state": state,
                    "fiscal_year": year,
                    "column": "ALL",
                    "value": None,
                    "issue": "Missing data for fiscal year",
                    "action": "Documented — may indicate portal migration gap",
                })

    anomalies_df = pd.DataFrame(anomalies) if anomalies else pd.DataFrame()
    return df, anomalies_df


def _validate_rainfall_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Validate rainfall data."""
    anomalies = []

    # Check for unrealistic values
    if "annual_rainfall_mm" in df.columns:
        too_low = df[df["annual_rainfall_mm"] < 50]
        too_high = df[df["annual_rainfall_mm"] > 6000]
        for _, row in pd.concat([too_low, too_high]).iterrows():
            anomalies.append({
                "table": "rainfall_data",
                "district": row.get("district_name", ""),
                "state": row.get("state_code", ""),
                "fiscal_year": row.get("fiscal_year", ""),
                "column": "annual_rainfall_mm",
                "value": row["annual_rainfall_mm"],
                "issue": "Rainfall outside plausible range (50-6000 mm)",
                "action": "Flagged for review",
            })

    # Clip departures to ±60%
    if "departure_pct" in df.columns:
        df["departure_pct"] = df["departure_pct"].clip(-60, 60)

    anomalies_df = pd.DataFrame(anomalies) if anomalies else pd.DataFrame()
    return df, anomalies_df


def _validate_news_corpus(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Validate news corpus data."""
    anomalies = []

    # Drop duplicates
    n_before = len(df)
    df = df.drop_duplicates(subset=["title", "published_date"])
    n_dupes = n_before - len(df)
    if n_dupes > 0:
        anomalies.append({
            "table": "news_corpus",
            "district": "",
            "state": "",
            "fiscal_year": "",
            "column": "title+date",
            "value": n_dupes,
            "issue": f"Removed {n_dupes} duplicate articles",
            "action": "Deduplicated",
        })

    # Sentiment bounds
    if "sentiment_score" in df.columns:
        df["sentiment_score"] = df["sentiment_score"].clip(-1.0, 1.0)

    anomalies_df = pd.DataFrame(anomalies) if anomalies else pd.DataFrame()
    return df, anomalies_df


def clean_all_data():
    """Run full cleaning pipeline on all raw data."""
    logger.info("Starting data cleaning pipeline...")
    all_anomalies = []

    # --- Employment Data ---
    emp_path = RAW_DIR / "mgnrega_district_data.csv"
    if emp_path.exists():
        logger.info("Cleaning employment data...")
        emp_df = pd.read_csv(emp_path)
        emp_df, emp_anomalies = _validate_employment_data(emp_df)
        emp_df.to_csv(PROCESSED_DIR / "employment_data_clean.csv", index=False)
        if not emp_anomalies.empty:
            all_anomalies.append(emp_anomalies)
        logger.info(f"Employment: {len(emp_df)} records, {len(emp_anomalies)} anomalies")
    else:
        logger.warning(f"Employment data not found at {emp_path}")

    # --- Budget Data ---
    budget_path = RAW_DIR / "budget_allocations.csv"
    if budget_path.exists():
        logger.info("Cleaning budget data...")
        budget_df = pd.read_csv(budget_path)
        budget_df.to_csv(PROCESSED_DIR / "budget_data_clean.csv", index=False)
        logger.info(f"Budget: {len(budget_df)} records")

    # --- Rainfall Data ---
    rain_path = RAW_DIR / "rainfall_data.csv"
    if rain_path.exists():
        logger.info("Cleaning rainfall data...")
        rain_df = pd.read_csv(rain_path)
        rain_df, rain_anomalies = _validate_rainfall_data(rain_df)
        rain_df.to_csv(PROCESSED_DIR / "rainfall_data_clean.csv", index=False)
        if not rain_anomalies.empty:
            all_anomalies.append(rain_anomalies)
        logger.info(f"Rainfall: {len(rain_df)} records, {len(rain_anomalies)} anomalies")

    # --- News Corpus ---
    news_path = RAW_DIR / "news_corpus.csv"
    if news_path.exists():
        logger.info("Cleaning news corpus...")
        news_df = pd.read_csv(news_path)
        news_df, news_anomalies = _validate_news_corpus(news_df)
        news_df.to_csv(PROCESSED_DIR / "news_corpus_clean.csv", index=False)
        if not news_anomalies.empty:
            all_anomalies.append(news_anomalies)
        logger.info(f"News: {len(news_df)} records, {len(news_anomalies)} anomalies")

    # Save anomaly log
    if all_anomalies:
        combined_anomalies = pd.concat(all_anomalies, ignore_index=True)
        combined_anomalies.to_csv(PROCESSED_DIR / "anomaly_log.csv", index=False)
        logger.info(f"Total anomalies documented: {len(combined_anomalies)}")
    else:
        logger.info("No anomalies found")

    logger.info("✅ Data cleaning pipeline complete")


if __name__ == "__main__":
    setup_logger("clean")
    clean_all_data()
