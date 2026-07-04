"""
PolicyPulse — Database Configuration
Data loading utilities for the dashboard and API.
"""

import pandas as pd
from pathlib import Path
from functools import lru_cache
from loguru import logger


DATA_DIR = Path(__file__).parent.parent / "data" / "processed"


@lru_cache(maxsize=1)
def get_panel_data() -> pd.DataFrame:
    """Load the panel dataset (cached)."""
    path = DATA_DIR / "panel_dataset.csv"
    if path.exists():
        df = pd.read_csv(path)
        logger.info(f"Loaded panel data: {len(df)} rows")
        return df
    logger.warning(f"Panel data not found at {path}")
    return pd.DataFrame()


@lru_cache(maxsize=1)
def get_budget_data() -> pd.DataFrame:
    """Load budget allocation data (cached)."""
    path = DATA_DIR / "budget_data_clean.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


@lru_cache(maxsize=1)
def get_transition_data() -> pd.DataFrame:
    """Load transition status data (cached)."""
    path = DATA_DIR / "transition_status.csv"
    if path.exists():
        df = pd.read_csv(path)
        df["report_date"] = pd.to_datetime(df["report_date"])
        return df
    return pd.DataFrame()


@lru_cache(maxsize=1)
def get_risk_predictions() -> pd.DataFrame:
    """Load risk predictions (cached)."""
    path = DATA_DIR / "risk_predictions.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


@lru_cache(maxsize=1)
def get_news_corpus() -> pd.DataFrame:
    """Load news corpus (cached)."""
    path = DATA_DIR / "news_corpus_clean.csv"
    if path.exists():
        df = pd.read_csv(path)
        df["published_date"] = pd.to_datetime(df["published_date"])
        return df
    return pd.DataFrame()


@lru_cache(maxsize=1)
def get_feature_importance() -> pd.DataFrame:
    """Load feature importance (cached)."""
    path = DATA_DIR / "feature_importance.csv"
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def clear_cache():
    """Clear all cached data (e.g., after ETL reruns)."""
    get_panel_data.cache_clear()
    get_budget_data.cache_clear()
    get_transition_data.cache_clear()
    get_risk_predictions.cache_clear()
    get_news_corpus.cache_clear()
    get_feature_importance.cache_clear()
    logger.info("Data cache cleared")
