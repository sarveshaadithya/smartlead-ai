"""Database repository for Lead CRUD, filtering, pagination, and activity logs."""

from __future__ import annotations

import math
from typing import Any

from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session

from backend.app.database.models import ActivityLog, Lead, Prediction, PredictionHistory


def list_leads(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    search: str | None = None,
    category: str | None = None,
    lead_source: str | None = None,
    lead_origin: str | None = None,
    follow_up_status: str | None = None,
    data_source: str | None = None,
    min_score: int | None = None,
    max_score: int | None = None,
    sort_by: str = "lead_score",
    sort_dir: str = "desc",
) -> dict[str, Any]:
    query = db.query(Lead)

    if search:
        term = f"%{search.strip()}%"
        conditions = [
            Lead.prospect_id.ilike(term),
            Lead.full_name.ilike(term),
            Lead.email.ilike(term),
            Lead.lead_source.ilike(term),
            Lead.last_activity.ilike(term),
            Lead.specialization.ilike(term),
        ]
        if search.strip().isdigit():
            conditions.append(Lead.lead_number == int(search.strip()))
        query = query.filter(or_(*conditions))

    if category:
        query = query.filter(Lead.lead_category == category)
    if lead_source:
        query = query.filter(Lead.lead_source == lead_source)
    if lead_origin:
        query = query.filter(Lead.lead_origin == lead_origin)
    if follow_up_status:
        query = query.filter(Lead.follow_up_status == follow_up_status)
    if data_source:
        query = query.filter(Lead.data_source == data_source)
    if min_score is not None:
        query = query.filter(Lead.lead_score >= min_score)
    if max_score is not None:
        query = query.filter(Lead.lead_score <= max_score)

    total = query.count()

    sort_col_map = {
        "id": Lead.id,
        "lead_number": Lead.lead_number,
        "lead_score": Lead.lead_score,
        "conversion_probability": Lead.conversion_probability,
        "total_visits": Lead.total_visits,
        "total_time_spent_on_website": Lead.total_time_spent_on_website,
        "created_at": Lead.created_at,
    }
    col = sort_col_map.get(sort_by, Lead.lead_score)
    order_expr = asc(col) if sort_dir.lower() == "asc" else desc(col)

    items = (
        query.order_by(order_expr, Lead.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    total_pages = max(1, math.ceil(total / page_size)) if total else 1
    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


def get_lead_by_id(db: Session, lead_id: int) -> Lead | None:
    return db.query(Lead).filter(Lead.id == lead_id).first()


def create_lead_record(db: Session, lead_obj: Lead) -> Lead:
    db.add(lead_obj)
    db.commit()
    db.refresh(lead_obj)
    return lead_obj


def update_lead_record(db: Session, lead_obj: Lead) -> Lead:
    db.add(lead_obj)
    db.commit()
    db.refresh(lead_obj)
    return lead_obj


def delete_lead_record(db: Session, lead_obj: Lead) -> None:
    db.delete(lead_obj)
    db.commit()


def add_prediction_and_history(
    db: Session,
    lead_id: int,
    model_version_id: int | None,
    probability: float,
    score: int,
    category: str,
    top_features: list[dict[str, Any]],
    input_snapshot: dict[str, Any],
) -> Prediction:
    pred = Prediction(
        lead_id=lead_id,
        model_version_id=model_version_id,
        conversion_probability=probability,
        lead_score=score,
        lead_category=category,
        top_features_json=top_features,
    )
    db.add(pred)
    db.flush()
    hist = PredictionHistory(
        prediction_id=pred.id,
        lead_id=lead_id,
        model_version_id=model_version_id,
        conversion_probability=probability,
        lead_score=score,
        lead_category=category,
        input_snapshot_json=input_snapshot,
    )
    db.add(hist)
    db.commit()
    db.refresh(pred)
    return pred


def add_activity_log(
    db: Session,
    action: str,
    details: str,
    lead_id: int | None = None,
    user_id: int | None = None,
) -> ActivityLog:
    log = ActivityLog(lead_id=lead_id, user_id=user_id, action=action, details=details)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
