"""AI Lead Scoring & SHAP Explainability prediction endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.models import PredictionHistory
from backend.app.database.session import get_db
from backend.app.schemas.lead import LeadCreate
from backend.app.schemas.prediction import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    PredictionHistoryResponse,
    PredictionInput,
    PredictionOutput,
)
from backend.app.services.lead_service import create_and_score_lead
from backend.app.services.prediction_service import predict_batch_leads, predict_single_lead

router = APIRouter(prefix="/predictions", tags=["Predictions"])


@router.post("/predict", response_model=PredictionOutput)
def predict_lead(
    payload: PredictionInput,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = payload.model_dump()
    if payload.save_to_crm:
        lead_create = LeadCreate(
            full_name=payload.full_name,
            email=payload.email,
            lead_origin=payload.lead_origin,
            lead_source=payload.lead_source,
            do_not_email=payload.do_not_email,
            do_not_call=payload.do_not_call,
            total_visits=payload.total_visits,
            total_time_spent_on_website=payload.total_time_spent_on_website,
            page_views_per_visit=payload.page_views_per_visit,
            last_activity=payload.last_activity,
            country=payload.country,
            specialization=payload.specialization,
            how_heard=payload.how_heard,
            current_occupation=payload.current_occupation,
            what_matters_most=payload.what_matters_most,
            city=payload.city,
            lead_profile=payload.lead_profile,
            free_copy_interview=payload.free_copy_interview,
            data_source="ai_scoring_tool",
        )
        saved_lead, result = create_and_score_lead(db, lead_create, user_id=current_user.id)
        assert result is not None
        return PredictionOutput(**result, saved_lead_id=saved_lead.id)

    result = predict_single_lead(data)
    return PredictionOutput(**result, saved_lead_id=None)


@router.post("/batch", response_model=BatchPredictionResponse)
def predict_batch(
    payload: BatchPredictionRequest,
    _current_user=Depends(get_current_user),
):
    results = predict_batch_leads([item.model_dump() for item in payload.leads])
    return BatchPredictionResponse(count=len(results), results=results)


@router.get("/history/{lead_id}", response_model=list[PredictionHistoryResponse])
def get_prediction_history(
    lead_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    rows = (
        db.query(PredictionHistory)
        .filter(PredictionHistory.lead_id == lead_id)
        .order_by(PredictionHistory.recorded_at.desc())
        .all()
    )
    return [PredictionHistoryResponse.model_validate(r) for r in rows]
