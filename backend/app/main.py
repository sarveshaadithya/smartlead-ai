"""FastAPI application entrypoint for SmartLead AI."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.v1.api import api_router
from backend.app.core.config import get_settings
from backend.app.core.logging import setup_logging
from backend.app.database.connection import Base, engine
from backend.app.database.session import SessionLocal
from backend.app.middleware.error_handler import register_exception_handlers
from database.seed_data import seed_demo_users, sync_active_model_version


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    setup_logging(settings.DEBUG)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_demo_users(db)
        sync_active_model_version(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="SmartLead AI API",
        description="Real-Time Lead Scoring and Conversion Prediction Platform for X Education",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix="/api/v1")

    @app.get("/health", tags=["Health"])
    def health_check():
        return {"status": "healthy", "service": settings.APP_NAME}

    return app


app = create_app()
