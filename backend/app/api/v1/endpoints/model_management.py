"""Model version history and retraining endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import get_current_user, require_roles
from backend.app.database.models import ModelVersion
from backend.app.database.session import get_db
from backend.app.repositories.lead_repository import add_activity_log
from backend.app.schemas.analytics import ModelVersionResponse
from backend.app.services.prediction_service import clear_pipeline_cache
from database.seed_data import sync_active_model_version
from ml_engine.src.pipelines.training_pipeline import run_training_pipeline

router = APIRouter(prefix="/models", tags=["Model Management"])


@router.get("", response_model=list[ModelVersionResponse])
def list_model_versions(
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    versions = db.query(ModelVersion).order_by(ModelVersion.trained_at.desc(), ModelVersion.id.desc()).all()
    return [ModelVersionResponse.model_validate(v) for v in versions]


@router.post("/retrain")
def retrain_models(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "manager")),
):
    settings = get_settings()
    summary = run_training_pipeline(dataset_path=settings.DATASET_PATH)
    clear_pipeline_cache()
    mv = sync_active_model_version(db)
    add_activity_log(
        db,
        action="MODEL_RETRAINED",
        details=f"Retrained models; selected {summary['selected_model']['name']} (Test AUC={summary['selected_model']['test_metrics']['roc_auc']}).",
        user_id=current_user.id,
    )
    return {
        "message": "Models retrained and active predictor updated.",
        "active_model": ModelVersionResponse.model_validate(mv) if mv else None,
        "summary": summary["selected_model"],
    }
