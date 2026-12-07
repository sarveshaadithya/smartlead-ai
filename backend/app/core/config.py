"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_LOCAL_SQLITE = f"sqlite:///{(PROJECT_ROOT / 'smartlead_local.db').as_posix()}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "SmartLead AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "smartlead-dev-secret-key-please-override-in-production-32bytes"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    ALGORITHM: str = "HS256"

    # Defaults to local SQLite only if DATABASE_URL env var is unset and PostgreSQL isn't configured;
    # .env.example and docker-compose.yml explicitly configure PostgreSQL.
    DATABASE_URL: str = DEFAULT_LOCAL_SQLITE

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    DATASET_PATH: str = str(PROJECT_ROOT / "ml_engine" / "data" / "raw" / "Leads.csv")
    ML_ARTIFACTS_DIR: str = str(PROJECT_ROOT / "ml_engine" / "artifacts")
    ML_REPORTS_DIR: str = str(PROJECT_ROOT / "ml_engine" / "reports")

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
