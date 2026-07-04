"""
PolicyPulse — FastAPI Application
Main entry point for the REST API.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # Startup
    print("[STARTUP] PolicyPulse API starting up...")
    yield
    # Shutdown
    print("[SHUTDOWN] PolicyPulse API shutting down...")


app = FastAPI(
    title="PolicyPulse API",
    description=(
        "AI-Driven Analytics for India's Rural Employment Guarantee Transition. "
        "Three analytical layers: Historical Impact, Transition Risk, NLP Sentiment."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "project": "PolicyPulse",
        "version": "1.0.0",
        "status": "healthy",
        "description": "AI-Driven Analytics for MGNREGA → VB-G RAM G Transition",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "layers": {
            "layer1_historical": "active",
            "layer2_transition": "active",
            "layer3_nlp": "active",
        },
    }
