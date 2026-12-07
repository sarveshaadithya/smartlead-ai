"""Seed database with fictional demo users, active ML model metadata, and real Leads.csv records."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password
from backend.app.database.connection import Base, engine
from backend.app.database.models import ActivityLog, Lead, ModelVersion, Prediction, PredictionHistory, User
from backend.app.database.session import SessionLocal
from ml_engine.src.data.clean_data import clean_leads_records
from ml_engine.src.data.compat import to_float_or_none
from ml_engine.src.data.load_data import dataset_exists, load_raw_leads_records
from ml_engine.src.pipelines.prediction_pipeline import PredictionPipeline


DEMO_USERS = [
    {
        "full_name": "Aarav Sharma (Demo Admin)",
        "email": "admin@smartlead.demo",
        "password_env": "DEMO_ADMIN_PASSWORD",
        "default_pw": "AdminDemo#2026",
        "role": "admin",
    },
    {
        "full_name": "Priya Nair (Demo Sales Manager)",
        "email": "manager@smartlead.demo",
        "password_env": "DEMO_MANAGER_PASSWORD",
        "default_pw": "ManagerDemo#2026",
        "role": "manager",
    },
    {
        "full_name": "Rohan Verma (Demo Sales Rep)",
        "email": "sales@smartlead.demo",
        "password_env": "DEMO_SALES_PASSWORD",
        "default_pw": "SalesDemo#2026",
        "role": "sales_rep",
    },
]


def seed_demo_users(db: Session) -> list[User]:
    """Ensure fictional demo accounts exist without overwriting existing users."""
    created_or_existing: list[User] = []
    for spec in DEMO_USERS:
        existing = db.query(User).filter(User.email == spec["email"]).first()
        if existing:
            created_or_existing.append(existing)
            continue
        pw = os.getenv(spec["password_env"], spec["default_pw"])
        user = User(
            full_name=spec["full_name"],
            email=spec["email"],
            hashed_password=hash_password(pw),
            role=spec["role"],
            is_active=True,
        )
        db.add(user)
        db.flush()
        created_or_existing.append(user)
    db.commit()
    return created_or_existing


def sync_active_model_version(db: Session) -> ModelVersion | None:
    """Register the latest trained ML artifact metadata into model_versions."""
    settings = get_settings()
    meta_path = Path(settings.ML_ARTIFACTS_DIR) / "metadata" / "model_metadata.json"
    if not meta_path.is_file():
        return None
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    existing = db.query(ModelVersion).filter(ModelVersion.version == meta["version"]).first()
    if existing:
        return existing

    db.query(ModelVersion).update({ModelVersion.is_active: False})
    metrics = meta.get("metrics", {})
    cv_metrics = meta.get("cv_metrics", {})
    eval_path = Path(settings.ML_REPORTS_DIR) / "metrics" / "evaluation_summary.json"
    eval_data = json.loads(eval_path.read_text(encoding="utf-8")) if eval_path.is_file() else {}
    train_rows = int(eval_data.get("dataset", {}).get("train_rows", 6468))

    mv = ModelVersion(
        version=meta["version"],
        algorithm=meta["algorithm"],
        model_key=meta["model_key"],
        accuracy=float(metrics.get("accuracy", 0.0)),
        precision_score=float(metrics.get("precision", 0.0)),
        recall_score=float(metrics.get("recall", 0.0)),
        f1_score=float(metrics.get("f1_score", 0.0)),
        roc_auc=float(metrics.get("roc_auc", 0.0)),
        cv_roc_auc_mean=float(cv_metrics.get("cv_roc_auc_mean", 0.0)),
        training_rows=train_rows,
        feature_count=int(meta.get("feature_count", 0)),
        metrics_json=eval_data,
        artifact_path=str(meta.get("model_path", "")),
        is_active=True,
        trained_at=datetime.fromisoformat(meta["trained_at"]) if meta.get("trained_at") else datetime.now(timezone.utc),
    )
    db.add(mv)
    db.commit()
    db.refresh(mv)
    return mv


def import_real_leads_into_db(db: Session, csv_path: str | Path | None = None, limit: int | None = None) -> int:
    """Import real X Education Leads.csv records and score them if model artifacts exist.
    Never generates synthetic fallback data."""
    settings = get_settings()
    target_path = Path(csv_path) if csv_path else Path(settings.DATASET_PATH)
    if not dataset_exists(target_path):
        return 0

    existing_count = db.query(Lead).count()
    if existing_count > 0:
        return 0

    _, raw_rows = load_raw_leads_records(target_path)
    if limit is not None:
        raw_rows = raw_rows[:limit]

    cleaned_rows, _ = clean_leads_records(raw_rows, keep_identifiers=True)

    pipeline: PredictionPipeline | None = None
    try:
        pipeline = PredictionPipeline.load_default(settings.ML_ARTIFACTS_DIR)
    except FileNotFoundError:
        pipeline = None

    batch_scores = pipeline.score_batch(cleaned_rows) if pipeline is not None else []
    active_model = sync_active_model_version(db)
    model_version_id = active_model.id if active_model else None

    leads_to_insert: list[Lead] = []
    for idx, row in enumerate(cleaned_rows):
        score_info = batch_scores[idx] if idx < len(batch_scores) else {}
        lead_num_raw = to_float_or_none(row.get("Lead Number"))
        lead_num = int(lead_num_raw) if lead_num_raw is not None else None
        prospect_id = str(row.get("Prospect ID") or f"LEAD-{idx + 1}")

        leads_to_insert.append(
            Lead(
                prospect_id=prospect_id,
                lead_number=lead_num,
                lead_origin=str(row.get("Lead Origin") or "Unknown"),
                lead_source=row.get("Lead Source"),
                do_not_email=str(row.get("Do Not Email") or "No"),
                do_not_call=str(row.get("Do Not Call") or "No"),
                total_visits=to_float_or_none(row.get("TotalVisits")),
                total_time_spent_on_website=to_float_or_none(row.get("Total Time Spent on Website")),
                page_views_per_visit=to_float_or_none(row.get("Page Views Per Visit")),
                last_activity=row.get("Last Activity"),
                country=row.get("Country"),
                specialization=row.get("Specialization"),
                how_heard=row.get("How did you hear about X Education"),
                current_occupation=row.get("What is your current occupation"),
                what_matters_most=row.get("What matters most to you in choosing a course"),
                city=row.get("City"),
                lead_profile=row.get("Lead Profile"),
                free_copy_interview=str(row.get("A free copy of Mastering The Interview") or "No"),
                converted=int(row["Converted"]) if row.get("Converted") is not None else None,
                conversion_probability=score_info.get("conversion_probability"),
                lead_score=score_info.get("lead_score"),
                lead_category=score_info.get("lead_category"),
                follow_up_status="Converted" if row.get("Converted") == 1 else "New",
                data_source="historical_csv",
            )
        )

    db.bulk_save_objects(leads_to_insert)
    db.commit()

    # Record initial predictions for top 200 scored leads in predictions + prediction_history
    if pipeline is not None:
        seeded_leads = db.query(Lead).order_by(Lead.id.asc()).limit(200).all()
        for lead in seeded_leads:
            if lead.conversion_probability is None or lead.lead_score is None:
                continue
            pred = Prediction(
                lead_id=lead.id,
                model_version_id=model_version_id,
                conversion_probability=lead.conversion_probability,
                lead_score=lead.lead_score,
                lead_category=lead.lead_category or "Low Potential",
                top_features_json=[],
            )
            db.add(pred)
            db.flush()
            db.add(
                PredictionHistory(
                    prediction_id=pred.id,
                    lead_id=lead.id,
                    model_version_id=model_version_id,
                    conversion_probability=lead.conversion_probability,
                    lead_score=lead.lead_score,
                    lead_category=lead.lead_category or "Low Potential",
                    input_snapshot_json={"lead_origin": lead.lead_origin, "lead_source": lead.lead_source},
                )
            )
        db.add(
            ActivityLog(
                action="DATASET_IMPORTED",
                details=f"Imported {len(leads_to_insert)} real X Education records from {target_path.name}.",
            )
        )
        db.commit()

    return len(leads_to_insert)


def run_seed() -> dict[str, Any]:
    """Initialize tables, seed demo users, register active model, and import real Leads.csv."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        users = seed_demo_users(db)
        mv = sync_active_model_version(db)
        imported = import_real_leads_into_db(db)
        return {
            "users_count": len(users),
            "active_model_version": mv.version if mv else None,
            "leads_imported": imported,
            "total_leads_in_db": db.query(Lead).count(),
        }
    finally:
        db.close()


if __name__ == "__main__":
    print(run_seed())
