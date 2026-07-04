"""
PolicyPulse — Application Configuration
Settings loaded from environment variables.
"""

from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with env variable support."""

    # Project
    PROJECT_NAME: str = "PolicyPulse"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "sqlite:///./data/policypulse.db"

    # Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_RELOAD: bool = True

    # Security
    SECRET_KEY: str = "dev-secret-change-in-production"

    # Data paths
    RAW_DATA_DIR: str = "data/raw"
    PROCESSED_DATA_DIR: str = "data/processed"
    EXTERNAL_DATA_DIR: str = "data/external"

    # ML
    MODEL_DIR: str = "ml/models"
    RANDOM_SEED: int = 42

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
