"""
PolicyPulse — ETL Cleaning Tests
"""

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestDataCleaning:
    """Tests for data validation and cleaning logic."""

    def test_negative_values_clipped(self, sample_panel_data):
        """Negative numeric values should be clipped to 0."""
        from etl.clean import _validate_employment_data

        # Inject negative values
        df = sample_panel_data.copy()
        df.loc[0, "persondays_generated"] = -5.0
        df.loc[1, "total_wages_paid"] = -100.0

        cleaned, anomalies = _validate_employment_data(df)

        assert cleaned.loc[0, "persondays_generated"] == 0
        assert cleaned.loc[1, "total_wages_paid"] == 0
        assert len(anomalies) > 0

    def test_utilization_over_100_documented(self, sample_panel_data):
        """Fund utilization > 100% should be documented, not dropped."""
        from etl.clean import _validate_employment_data

        df = sample_panel_data.copy()
        df.loc[0, "fund_utilization_pct"] = 105.5

        cleaned, anomalies = _validate_employment_data(df)

        # Value should be KEPT (not clipped) — it's documented as a real MIS behavior
        assert cleaned.loc[0, "fund_utilization_pct"] == 105.5
        over_100_anomalies = anomalies[
            anomalies["issue"].str.contains("100", na=False)
        ]
        assert len(over_100_anomalies) > 0

    def test_avg_days_capped_at_100(self, sample_panel_data):
        """Average days per household should be capped at 100 (MGNREGA limit)."""
        from etl.clean import _validate_employment_data

        df = sample_panel_data.copy()
        df.loc[0, "avg_days_per_household"] = 120.0

        cleaned, anomalies = _validate_employment_data(df)

        assert cleaned.loc[0, "avg_days_per_household"] == 100.0

    def test_participation_pct_clipped_to_0_100(self, sample_panel_data):
        """Participation percentages should be clipped to [0, 100]."""
        from etl.clean import _validate_employment_data

        df = sample_panel_data.copy()
        df.loc[0, "women_persondays_pct"] = 110.0
        df.loc[1, "sc_persondays_pct"] = -5.0

        cleaned, _ = _validate_employment_data(df)

        assert cleaned.loc[0, "women_persondays_pct"] == 100.0
        assert cleaned.loc[1, "sc_persondays_pct"] == 0.0

    def test_rainfall_departure_clipped(self):
        """Rainfall departure should be clipped to ±60%."""
        from etl.clean import _validate_rainfall_data

        df = pd.DataFrame({
            "annual_rainfall_mm": [500, 1000, 3000],
            "departure_pct": [-70.0, 0, 65.0],
            "district_name": ["A", "B", "C"],
            "state_code": ["RJ", "KL", "BR"],
            "fiscal_year": ["2020-21"] * 3,
        })

        cleaned, _ = _validate_rainfall_data(df)

        assert cleaned["departure_pct"].min() >= -60
        assert cleaned["departure_pct"].max() <= 60


class TestDataGeneration:
    """Tests for synthetic data generation."""

    def test_mgnrega_data_shape(self):
        """MGNREGA data should have correct structure."""
        from etl.ingest_mgnrega import generate_mgnrega_data

        df = generate_mgnrega_data()

        assert len(df) > 100  # Should generate substantial data
        assert "state_code" in df.columns
        assert "district_name" in df.columns
        assert "fiscal_year" in df.columns
        assert "persondays_generated" in df.columns
        assert df["persondays_generated"].min() >= 0

    def test_budget_data_structure(self):
        """Budget data should contain both schemes."""
        from etl.ingest_budget import generate_budget_data

        df = generate_budget_data()

        assert "MGNREGA" in df["scheme"].values
        assert "VB-G RAM G" in df["scheme"].values
        assert df["budget_estimate"].notna().all()

    def test_rainfall_data_drought_classification(self):
        """Rainfall data should have valid drought categories."""
        from etl.ingest_rainfall import generate_rainfall_data

        df = generate_rainfall_data()

        valid_categories = {"Severe Drought", "Deficient", "Normal", "Excess", "Large Excess"}
        assert set(df["drought_category"].unique()).issubset(valid_categories)

    def test_news_corpus_topics(self):
        """News corpus should cover all expected topics."""
        from etl.ingest_news import generate_news_corpus

        df = generate_news_corpus()

        expected_topics = {"wage_delays", "fund_adequacy", "tech_friction",
                           "policy_debate", "worker_rights"}
        assert expected_topics.issubset(set(df["primary_topic"].unique()))
