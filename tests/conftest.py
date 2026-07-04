"""
PolicyPulse — Test Fixtures
Shared fixtures for all test modules.
"""

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def sample_panel_data():
    """Generate a small panel dataset for testing."""
    np.random.seed(42)
    records = []
    states = [("RJ", "Rajasthan"), ("KL", "Kerala"), ("BR", "Bihar")]
    districts = {
        "RJ": ["Barmer", "Jodhpur"],
        "KL": ["Wayanad", "Palakkad"],
        "BR": ["Patna", "Gaya"],
    }
    fiscal_years = ["2018-19", "2019-20", "2020-21", "2021-22", "2022-23", "2023-24"]

    for state_code, state_name in states:
        for district in districts[state_code]:
            for fy in fiscal_years:
                records.append({
                    "state_code": state_code,
                    "state_name": state_name,
                    "district_name": district,
                    "fiscal_year": fy,
                    "region": "North" if state_code == "RJ" else "South" if state_code == "KL" else "East",
                    "persondays_generated": np.random.uniform(10, 100),
                    "total_wages_paid": np.random.uniform(50, 500),
                    "households_provided_work": np.random.randint(1000, 10000),
                    "individuals_provided_work": np.random.randint(1500, 15000),
                    "avg_days_per_household": np.random.uniform(30, 80),
                    "total_works_completed": np.random.randint(100, 1000),
                    "works_in_progress": np.random.randint(50, 300),
                    "total_funds_available": np.random.uniform(100, 600),
                    "total_expenditure": np.random.uniform(80, 500),
                    "fund_utilization_pct": np.random.uniform(50, 95),
                    "avg_wage_per_day": np.random.uniform(200, 300),
                    "sc_persondays_pct": np.random.uniform(10, 30),
                    "st_persondays_pct": np.random.uniform(5, 25),
                    "women_persondays_pct": np.random.uniform(30, 80),
                    "avg_payment_delay_days": np.random.uniform(3, 30),
                    "annual_rainfall_mm": np.random.uniform(400, 2000),
                    "normal_rainfall_mm": np.random.uniform(600, 1500),
                    "departure_pct": np.random.uniform(-40, 30),
                    "drought_category": np.random.choice(
                        ["Normal", "Deficient", "Severe Drought", "Excess"]
                    ),
                    "assets_per_crore": np.random.uniform(1, 10),
                })

    return pd.DataFrame(records)


@pytest.fixture
def sample_news_corpus():
    """Generate a small news corpus for testing."""
    articles = [
        {
            "title": "MGNREGA workers await wages in Rajasthan",
            "source": "The Hindu",
            "published_date": "2026-01-15",
            "content": "Workers in rural Rajasthan report wage payment delays of over 30 days.",
            "primary_topic": "wage_delays",
            "sentiment_score": -0.4,
            "sentiment_label": "negative",
        },
        {
            "title": "VB-G RAM G rollout praised in Kerala",
            "source": "Indian Express",
            "published_date": "2026-02-20",
            "content": "Kerala completes migration of 95% workers to the new scheme.",
            "primary_topic": "policy_debate",
            "sentiment_score": 0.5,
            "sentiment_label": "positive",
        },
        {
            "title": "Budget allocation concerns for rural employment",
            "source": "NDTV",
            "published_date": "2026-03-10",
            "content": "States demand higher funding under VB-G RAM G normative formula.",
            "primary_topic": "fund_adequacy",
            "sentiment_score": -0.2,
            "sentiment_label": "negative",
        },
        {
            "title": "Biometric app crashes in Bihar gram panchayats",
            "source": "The Wire",
            "published_date": "2026-04-05",
            "content": "Mobile app for biometric attendance faces connectivity issues.",
            "primary_topic": "tech_friction",
            "sentiment_score": -0.5,
            "sentiment_label": "negative",
        },
        {
            "title": "Women workers lead VB-G RAM G awareness campaign",
            "source": "Down To Earth",
            "published_date": "2026-05-12",
            "content": "Women panchayat members drive scheme awareness in rural areas.",
            "primary_topic": "worker_rights",
            "sentiment_score": 0.3,
            "sentiment_label": "positive",
        },
    ]

    df = pd.DataFrame(articles)
    df["published_date"] = pd.to_datetime(df["published_date"])
    return df


@pytest.fixture
def sample_budget_data():
    """Generate sample budget data."""
    return pd.DataFrame([
        {"fiscal_year": "2022-23", "scheme": "MGNREGA", "budget_estimate": 73000, "revised_estimate": 89400, "actual_expenditure": 89585},
        {"fiscal_year": "2023-24", "scheme": "MGNREGA", "budget_estimate": 60000, "revised_estimate": 86000, "actual_expenditure": 84587},
        {"fiscal_year": "2024-25", "scheme": "MGNREGA", "budget_estimate": 86000, "revised_estimate": 74000, "actual_expenditure": 72000},
        {"fiscal_year": "2025-26", "scheme": "MGNREGA", "budget_estimate": 30000, "revised_estimate": 30000, "actual_expenditure": None},
        {"fiscal_year": "2025-26", "scheme": "VB-G RAM G", "budget_estimate": 95700, "revised_estimate": None, "actual_expenditure": None},
    ])
