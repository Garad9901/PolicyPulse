"""
PolicyPulse — API v1 Router
Aggregates all v1 endpoint routers.
"""

from fastapi import APIRouter
from backend.api.v1.historical import router as historical_router
from backend.api.v1.transition import router as transition_router
from backend.api.v1.sentiment import router as sentiment_router
from backend.api.v1.dashboard import router as dashboard_router

api_router = APIRouter()

api_router.include_router(historical_router, prefix="/historical", tags=["Layer 1: Historical"])
api_router.include_router(transition_router, prefix="/transition", tags=["Layer 2: Transition"])
api_router.include_router(sentiment_router, prefix="/sentiment", tags=["Layer 3: Sentiment"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard"])
