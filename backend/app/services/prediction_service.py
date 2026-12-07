"""ML prediction service bridging FastAPI payloads and ml_engine PredictionPipeline."""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.database.models import ModelVersion
from ml_engine.src.pipelines.prediction_pipeline import PredictionPipeline


_PIPELINE_CACHE: PredictionPipeline | None = None


def get_prediction_pipeline(force_reload: bool = False) -> PredictionPipeline:
    """Return cached PredictionPipeline, reloading when requested after retraining."""
    global _PIPELINE_CACHE
    if _PIPELINE_CACHE is None or force_reload:
        settings = get_settings()
        _PIPELINE_CACHE = PredictionPipeline.load_default(settings.ML_ARTIFACTS_DIR)
    return _PIPELINE_CACHE


def clear_pipeline_cache() -> None:
    global _PIPELINE_CACHE
    _PIPELINE_CACHE = None


def is_model_ready() -> bool:
    try:
        get_prediction_pipeline()
        return True
    except FileNotFoundError:
        return False


def to_ml_feature_dict(payload: dict[str, Any]) -> dict[str, Any]:
    """Convert snake_case API/ORM fields into exact X Education column names expected by LeadPreprocessor."""
    return {
        "Lead Origin": payload.get("lead_origin") or payload.get("Lead Origin") or "Landing Page Submission",
        "Lead Source": payload.get("lead_source") or payload.get("Lead Source"),
        "Do Not Email": payload.get("do_not_email") or payload.get("Do Not Email") or "No",
        "Do Not Call": payload.get("do_not_call") or payload.get("Do Not Call") or "No",
        "TotalVisits": payload.get("total_visits") if "total_visits" in payload else payload.get("TotalVisits"),
        "Total Time Spent on Website": (
            payload.get("total_time_spent_on_website")
            if "total_time_spent_on_website" in payload
            else payload.get("Total Time Spent on Website")
        ),
        "Page Views Per Visit": (
            payload.get("page_views_per_visit")
            if "page_views_per_visit" in payload
            else payload.get("Page Views Per Visit")
        ),
        "Last Activity": payload.get("last_activity") or payload.get("Last Activity"),
        "Country": payload.get("country") or payload.get("Country"),
        "Specialization": payload.get("specialization") or payload.get("Specialization"),
        "How did you hear about X Education": (
            payload.get("how_heard") or payload.get("How did you hear about X Education")
        ),
        "What is your current occupation": (
            payload.get("current_occupation") or payload.get("What is your current occupation")
        ),
        "What matters most to you in choosing a course": (
            payload.get("what_matters_most")
            or payload.get("What matters most to you in choosing a course")
        ),
        "City": payload.get("city") or payload.get("City"),
        "Lead Profile": payload.get("lead_profile") or payload.get("Lead Profile"),
        "A free copy of Mastering The Interview": (
            payload.get("free_copy_interview")
            or payload.get("A free copy of Mastering The Interview")
            or "No"
        ),
    }


def predict_single_lead(payload: dict[str, Any]) -> dict[str, Any]:
    pipeline = get_prediction_pipeline()
    ml_dict = to_ml_feature_dict(payload)
    return pipeline.score_single(ml_dict)


def predict_batch_leads(payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pipeline = get_prediction_pipeline()
    ml_dicts = [to_ml_feature_dict(p) for p in payloads]
    return pipeline.score_batch(ml_dicts)


def get_active_model_version(db: Session) -> ModelVersion | None:
    return db.query(ModelVersion).filter(ModelVersion.is_active.is_(True)).order_by(ModelVersion.id.desc()).first()
