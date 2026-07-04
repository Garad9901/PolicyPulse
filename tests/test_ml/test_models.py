"""
PolicyPulse — ML Layer Tests
"""

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestHistoricalAnalysis:
    """Tests for Layer 1: Historical Impact Analytics."""

    def test_utilization_vs_outcomes(self, sample_panel_data):
        """Correlation analysis should return valid statistics."""
        from ml.layer1_historical.panel_analysis import utilization_vs_outcomes

        result = utilization_vs_outcomes(sample_panel_data)

        assert "pearson_r" in result
        assert "pearson_p" in result
        assert "effect_strength" in result
        assert -1 <= result["pearson_r"] <= 1
        assert 0 <= result["pearson_p"] <= 1

    def test_state_trends(self, sample_panel_data):
        """State trends should aggregate correctly."""
        from ml.layer1_historical.panel_analysis import compute_state_trends

        trends = compute_state_trends(sample_panel_data)

        assert len(trends) > 0
        assert "state_code" in trends.columns
        assert "persondays_generated" in trends.columns

    def test_national_trends(self, sample_panel_data):
        """National trends should produce one row per fiscal year."""
        from ml.layer1_historical.panel_analysis import compute_national_trends

        trends = compute_national_trends(sample_panel_data)

        assert len(trends) == sample_panel_data["fiscal_year"].nunique()

    def test_top_districts(self, sample_panel_data):
        """District ranking should return correct number of results."""
        from ml.layer1_historical.panel_analysis import top_performing_districts

        top = top_performing_districts(sample_panel_data, top_n=5)

        assert len(top) <= 5
        assert "rank" in top.columns


class TestEfficiencyScoring:
    """Tests for efficiency scoring module."""

    def test_composite_score_range(self, sample_panel_data):
        """Composite efficiency scores should be in valid range."""
        from ml.layer1_historical.efficiency_scorer import compute_efficiency_scores

        scores = compute_efficiency_scores(sample_panel_data)

        assert "composite_efficiency" in scores.columns
        assert scores["composite_efficiency"].min() >= 0
        assert scores["composite_efficiency"].max() <= 100

    def test_quartile_assignment(self, sample_panel_data):
        """All districts should receive a quartile label."""
        from ml.layer1_historical.efficiency_scorer import compute_efficiency_scores

        scores = compute_efficiency_scores(sample_panel_data)

        assert "efficiency_quartile" in scores.columns
        assert scores["efficiency_quartile"].notna().all()


class TestRainfallCorrelation:
    """Tests for rainfall-employment analysis."""

    def test_correlation_returns_valid_result(self, sample_panel_data):
        """Rainfall correlation should return structured results."""
        from ml.layer1_historical.rainfall_correlation import rainfall_employment_correlation

        result = rainfall_employment_correlation(sample_panel_data)

        assert "overall" in result
        assert "interpretation" in result
        assert result["overall"]["n_observations"] > 0


class TestTransitionRiskModel:
    """Tests for Layer 2: Transition Risk Model."""

    def test_model_init_and_predict(self, sample_panel_data):
        """Model should initialize, train, and predict."""
        from ml.layer2_transition.features import engineer_features, get_feature_columns
        from ml.layer2_transition.model import TransitionRiskModel

        features = engineer_features(sample_panel_data)
        feature_cols = get_feature_columns()
        available = [c for c in feature_cols if c in features.columns]

        X = features[available].fillna(0)
        # Ensure multiple classes are present for test classifier fitting
        y = pd.Series(["Low", "Medium", "High", "Low", "Medium", "High"][:len(X)], index=X.index)

        model = TransitionRiskModel(use_lightgbm=False)  # Use sklearn for test simplicity
        model.fit(X, y)
        predictions = model.predict(X)

        assert len(predictions) == len(X)
        assert all(p in ["Low", "Medium", "High"] for p in predictions)

    def test_feature_importance(self, sample_panel_data):
        """Feature importance should return ranked features."""
        from ml.layer2_transition.features import engineer_features, get_feature_columns
        from ml.layer2_transition.model import TransitionRiskModel

        features = engineer_features(sample_panel_data)
        feature_cols = get_feature_columns()
        available = [c for c in feature_cols if c in features.columns]

        X = features[available].fillna(0)
        # Ensure multiple classes are present for test classifier fitting
        y = pd.Series(["Low", "Medium", "High", "Low", "Medium", "High"][:len(X)], index=X.index)

        model = TransitionRiskModel(use_lightgbm=False)
        model.fit(X, y)
        importance = model.feature_importance()

        assert len(importance) == len(available)
        assert "feature" in importance.columns
        assert "importance" in importance.columns


class TestNLP:
    """Tests for Layer 3: NLP Sentiment & Topic Mining."""

    def test_sentiment_scoring(self, sample_news_corpus):
        """Sentiment scoring should produce valid scores."""
        from ml.layer3_nlp.sentiment import score_sentiment

        scored = score_sentiment(sample_news_corpus, method="rule_based")

        assert "sentiment_score" in scored.columns
        assert "sentiment_label" in scored.columns
        assert scored["sentiment_score"].between(-1, 1).all()

    def test_topic_assignment(self, sample_news_corpus):
        """Topic assignment should label all articles."""
        from ml.layer3_nlp.corpus_builder import build_corpus
        from ml.layer3_nlp.topic_model import assign_topics

        corpus = build_corpus(sample_news_corpus)
        labeled = assign_topics(corpus)

        assert "predicted_topic" in labeled.columns
        assert labeled["predicted_topic"].notna().all()

    def test_corpus_builder(self, sample_news_corpus):
        """Corpus builder should clean and tokenize text."""
        from ml.layer3_nlp.corpus_builder import build_corpus

        corpus = build_corpus(sample_news_corpus)

        assert "clean_text" in corpus.columns
        assert "tokens" in corpus.columns
        assert all(isinstance(t, list) for t in corpus["tokens"])
