"""Business logic for Lead management, dataset upload, scoring, and sales follow-up."""

from __future__ import annotations

from pathlib import Path
from typing import Any
import uuid

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.database.models import ActivityLog, Lead, Prediction
from backend.app.repositories.lead_repository import (
    add_activity_log,
    add_prediction_and_history,
    create_lead_record,
    delete_lead_record,
    get_lead_by_id,
    update_lead_record,
)
from backend.app.schemas.lead import LeadCreate, LeadUpdate
from backend.app.services.prediction_service import (
    get_active_model_version,
    is_model_ready,
    predict_single_lead,
    to_ml_feature_dict,
)
from backend.app.utils.csv_validator import validate_uploaded_csv_bytes
from backend.app.utils.file_handler import save_uploaded_bytes, validate_csv_filename
from database.seed_data import import_real_leads_into_db, sync_active_model_version
from ml_engine.src.data.load_data import dataset_exists
from ml_engine.src.pipelines.training_pipeline import run_training_pipeline


def get_dataset_status(db: Session) -> dict[str, Any]:
    settings = get_settings()
    csv_present = dataset_exists(settings.DATASET_PATH)
    db_count = db.query(func.count(Lead.id)).scalar() or 0
    model_ready = is_model_ready()
    return {
        "dataset_present": csv_present,
        "dataset_path": settings.DATASET_PATH,
        "db_lead_count": int(db_count),
        "model_ready": model_ready,
        "expected_rows": 9240,
        "expected_columns": 37,
        "instructions": (
            "Upload the official X Education Lead Scoring CSV (Leads.csv: 9,240 records and 37 columns "
            "including 'Prospect ID', 'Lead Number', and 'Converted'). SmartLead AI never substitutes synthetic data."
        ),
    }


def ingest_uploaded_dataset(db: Session, filename: str | None, raw_bytes: bytes, user_id: int | None = None) -> dict[str, Any]:
    safe_name = validate_csv_filename(filename)
    report, _, _ = validate_uploaded_csv_bytes(raw_bytes, require_target=True)
    if not report.is_valid:
        raise ValueError(f"CSV validation failed: {'; '.join(report.errors)}")

    settings = get_settings()
    dest = save_uploaded_bytes(raw_bytes, settings.DATASET_PATH)

    # Clear previous historical CSV rows before fresh dataset import if requested
    db.query(Lead).filter(Lead.data_source == "historical_csv").delete()
    db.commit()

    trained = False
    if not is_model_ready():
        run_training_pipeline(dataset_path=dest)
        sync_active_model_version(db)
        trained = True

    imported_count = import_real_leads_into_db(db, csv_path=dest)
    add_activity_log(
        db,
        action="CSV_DATASET_UPLOADED",
        details=f"Uploaded '{safe_name}' ({report.row_count} rows, {report.column_count} columns). Imported {imported_count} leads.",
        user_id=user_id,
    )
    return {
        "filename": safe_name,
        "validation": report.to_dict(),
        "leads_imported": imported_count,
        "model_trained": trained,
    }


def create_and_score_lead(
    db: Session,
    payload: LeadCreate,
    user_id: int | None = None,
) -> tuple[Lead, dict[str, Any] | None]:
    max_num = db.query(func.max(Lead.lead_number)).scalar() or 660000
    prospect_id = payload.prospect_id or str(uuid.uuid4())
    lead_number = payload.lead_number or (int(max_num) + 1)

    lead = Lead(
        prospect_id=prospect_id,
        lead_number=lead_number,
        full_name=payload.full_name,
        email=payload.email,
        phone=payload.phone,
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
        converted=payload.converted,
        follow_up_status=payload.follow_up_status,
        notes=payload.notes,
        data_source=payload.data_source,
        assigned_user_id=user_id,
    )

    prediction_result: dict[str, Any] | None = None
    if is_model_ready():
        prediction_result = predict_single_lead(payload.model_dump())
        lead.conversion_probability = prediction_result["conversion_probability"]
        lead.lead_score = prediction_result["lead_score"]
        lead.lead_category = prediction_result["lead_category"]

    saved_lead = create_lead_record(db, lead)

    if prediction_result is not None:
        mv = get_active_model_version(db)
        add_prediction_and_history(
            db,
            lead_id=saved_lead.id,
            model_version_id=mv.id if mv else None,
            probability=prediction_result["conversion_probability"],
            score=prediction_result["lead_score"],
            category=prediction_result["lead_category"],
            top_features=prediction_result["top_contributing_features"],
            input_snapshot=to_ml_feature_dict(payload.model_dump()),
        )

    add_activity_log(
        db,
        lead_id=saved_lead.id,
        user_id=user_id,
        action="LEAD_CREATED",
        details=f"Lead {saved_lead.lead_number} created via {saved_lead.data_source} (Score: {saved_lead.lead_score}).",
    )
    return saved_lead, prediction_result


def update_and_rescore_lead(
    db: Session,
    lead_id: int,
    payload: LeadUpdate,
    user_id: int | None = None,
) -> Lead:
    lead = get_lead_by_id(db, lead_id)
    if not lead:
        raise FileNotFoundError(f"Lead with id={lead_id} not found.")

    update_data = payload.model_dump(exclude_unset=True)
    feature_fields = {
        "lead_origin",
        "lead_source",
        "do_not_email",
        "do_not_call",
        "total_visits",
        "total_time_spent_on_website",
        "page_views_per_visit",
        "last_activity",
        "country",
        "specialization",
        "how_heard",
        "current_occupation",
        "what_matters_most",
        "city",
        "lead_profile",
        "free_copy_interview",
    }
    should_rescore = any(k in feature_fields for k in update_data)

    for key, val in update_data.items():
        setattr(lead, key, val)

    if should_rescore and is_model_ready():
        snapshot = {
            "lead_origin": lead.lead_origin,
            "lead_source": lead.lead_source,
            "do_not_email": lead.do_not_email,
            "do_not_call": lead.do_not_call,
            "total_visits": lead.total_visits,
            "total_time_spent_on_website": lead.total_time_spent_on_website,
            "page_views_per_visit": lead.page_views_per_visit,
            "last_activity": lead.last_activity,
            "country": lead.country,
            "specialization": lead.specialization,
            "how_heard": lead.how_heard,
            "current_occupation": lead.current_occupation,
            "what_matters_most": lead.what_matters_most,
            "city": lead.city,
            "lead_profile": lead.lead_profile,
            "free_copy_interview": lead.free_copy_interview,
        }
        pred_res = predict_single_lead(snapshot)
        lead.conversion_probability = pred_res["conversion_probability"]
        lead.lead_score = pred_res["lead_score"]
        lead.lead_category = pred_res["lead_category"]
        mv = get_active_model_version(db)
        add_prediction_and_history(
            db,
            lead_id=lead.id,
            model_version_id=mv.id if mv else None,
            probability=pred_res["conversion_probability"],
            score=pred_res["lead_score"],
            category=pred_res["lead_category"],
            top_features=pred_res["top_contributing_features"],
            input_snapshot=to_ml_feature_dict(snapshot),
        )

    updated = update_lead_record(db, lead)
    add_activity_log(
        db,
        lead_id=updated.id,
        user_id=user_id,
        action="LEAD_UPDATED",
        details=f"Updated fields: {', '.join(sorted(update_data.keys()))}",
    )
    return updated


def get_lead_full_detail(db: Session, lead_id: int) -> dict[str, Any]:
    lead = get_lead_by_id(db, lead_id)
    if not lead:
        raise FileNotFoundError(f"Lead with id={lead_id} not found.")

    preds = (
        db.query(Prediction)
        .filter(Prediction.lead_id == lead.id)
        .order_by(Prediction.predicted_at.desc())
        .limit(10)
        .all()
    )
    logs = (
        db.query(ActivityLog)
        .filter(ActivityLog.lead_id == lead.id)
        .order_by(ActivityLog.created_at.desc())
        .limit(25)
        .all()
    )
    explanation: list[dict[str, Any]] = []
    if is_model_ready():
        snapshot = {
            "lead_origin": lead.lead_origin,
            "lead_source": lead.lead_source,
            "do_not_email": lead.do_not_email,
            "do_not_call": lead.do_not_call,
            "total_visits": lead.total_visits,
            "total_time_spent_on_website": lead.total_time_spent_on_website,
            "page_views_per_visit": lead.page_views_per_visit,
            "last_activity": lead.last_activity,
            "country": lead.country,
            "specialization": lead.specialization,
            "how_heard": lead.how_heard,
            "current_occupation": lead.current_occupation,
            "what_matters_most": lead.what_matters_most,
            "city": lead.city,
            "lead_profile": lead.lead_profile,
            "free_copy_interview": lead.free_copy_interview,
        }
        explanation = predict_single_lead(snapshot)["top_contributing_features"]

    return {
        "lead": lead,
        "predictions": [
            {
                "id": p.id,
                "conversion_probability": p.conversion_probability,
                "lead_score": p.lead_score,
                "lead_category": p.lead_category,
                "top_features_json": p.top_features_json,
                "predicted_at": p.predicted_at,
            }
            for p in preds
        ],
        "activity_logs": logs,
        "explanation": explanation,
    }


def remove_lead(db: Session, lead_id: int, user_id: int | None = None) -> None:
    lead = get_lead_by_id(db, lead_id)
    if not lead:
        raise FileNotFoundError(f"Lead with id={lead_id} not found.")
    lead_num = lead.lead_number or lead.prospect_id
    delete_lead_record(db, lead)
    add_activity_log(
        db,
        lead_id=None,
        user_id=user_id,
        action="LEAD_DELETED",
        details=f"Deleted lead {lead_num}.",
    )
