"""Analytics and ML model evaluation endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.session import get_db
from backend.app.schemas.analytics import OverviewAnalyticsResponse
from backend.app.services.analytics_service import get_model_evaluation_details, get_overview_analytics

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=OverviewAnalyticsResponse)
def overview_analytics(
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    return get_overview_analytics(db)


@router.get("/model-evaluation")
def model_evaluation(_current_user=Depends(get_current_user)):
    return get_model_evaluation_details()
