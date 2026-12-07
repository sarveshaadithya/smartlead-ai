"""API v1 router registration."""

from fastapi import APIRouter

from backend.app.api.v1.endpoints import (
    analytics,
    auth,
    leads,
    model_management,
    predictions,
    reports,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(leads.router)
api_router.include_router(predictions.router)
api_router.include_router(analytics.router)
api_router.include_router(reports.router)
api_router.include_router(model_management.router)
