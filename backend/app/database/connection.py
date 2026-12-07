"""SQLAlchemy database engine and declarative base configuration."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase

from backend.app.core.config import get_settings


class Base(DeclarativeBase):
    """Base ORM declarative model."""


def _normalize_database_url(url: str) -> str:
    """Use pg8000 pure-Python driver if psycopg2 is unavailable in current host environment."""
    if url.startswith("postgresql+psycopg2://"):
        try:
            import psycopg2  # noqa: F401
        except ImportError:
            return url.replace("postgresql+psycopg2://", "postgresql+pg8000://", 1)
    return url


def build_engine(database_url: str | None = None):
    raw_url = database_url or get_settings().DATABASE_URL
    url = _normalize_database_url(raw_url)
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, pool_pre_ping=True, connect_args=connect_args)


engine = build_engine()
