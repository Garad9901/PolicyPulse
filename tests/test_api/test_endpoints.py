"""
PolicyPulse — API Endpoint Tests
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi.testclient import TestClient
from backend.main import app


client = TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints."""

    def test_root(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["project"] == "PolicyPulse"
        assert data["status"] == "healthy"

    def test_health(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "layers" in data


class TestHistoricalAPI:
    """Test Layer 1 API endpoints."""

    def test_trends_endpoint(self):
        response = client.get("/api/v1/historical/trends")
        assert response.status_code == 200

    def test_trends_with_state_filter(self):
        response = client.get("/api/v1/historical/trends?state_code=RJ")
        assert response.status_code == 200

    def test_efficiency_endpoint(self):
        response = client.get("/api/v1/historical/efficiency")
        assert response.status_code == 200

    def test_budget_trends(self):
        response = client.get("/api/v1/historical/budget-trends")
        assert response.status_code == 200

    def test_state_comparison(self):
        response = client.get("/api/v1/historical/state-comparison")
        assert response.status_code == 200


class TestTransitionAPI:
    """Test Layer 2 API endpoints."""

    def test_risk_scores(self):
        response = client.get("/api/v1/transition/risk-scores")
        assert response.status_code == 200

    def test_migration_status(self):
        response = client.get("/api/v1/transition/migration-status")
        assert response.status_code == 200

    def test_funding_delta(self):
        response = client.get("/api/v1/transition/funding-delta")
        assert response.status_code == 200

    def test_feature_importance(self):
        response = client.get("/api/v1/transition/feature-importance")
        assert response.status_code == 200


class TestSentimentAPI:
    """Test Layer 3 API endpoints."""

    def test_topics(self):
        response = client.get("/api/v1/sentiment/topics")
        assert response.status_code == 200

    def test_timeline(self):
        response = client.get("/api/v1/sentiment/timeline")
        assert response.status_code == 200

    def test_concerns(self):
        response = client.get("/api/v1/sentiment/concerns")
        assert response.status_code == 200

    def test_recent_headlines(self):
        response = client.get("/api/v1/sentiment/recent-headlines")
        assert response.status_code == 200


class TestDashboardAPI:
    """Test Dashboard aggregation endpoint."""

    def test_summary(self):
        response = client.get("/api/v1/dashboard/summary")
        assert response.status_code == 200
        data = response.json()
        assert "employment" in data
        assert "budget" in data
        assert "transition" in data
        assert "sentiment" in data
