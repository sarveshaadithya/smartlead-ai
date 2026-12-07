"""Analytics aggregation service for dashboard KPIs, source breakdowns, and ML evaluation."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sqlalchemy import case, func
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.database.models import Lead
from backend.app.services.prediction_service import get_active_model_version


def get_overview_analytics(db: Session) -> dict[str, Any]:
    total_leads = int(db.query(func.count(Lead.id)).scalar() or 0)
    high_cnt = int(db.query(func.count(Lead.id)).filter(Lead.lead_category == "High Potential").scalar() or 0)
    med_cnt = int(db.query(func.count(Lead.id)).filter(Lead.lead_category == "Medium Potential").scalar() or 0)
    low_cnt = int(db.query(func.count(Lead.id)).filter(Lead.lead_category == "Low Potential").scalar() or 0)

    # Historical conversion rate strictly computed from rows with known Converted outcome
    hist_total = int(db.query(func.count(Lead.id)).filter(Lead.converted.isnot(None)).scalar() or 0)
    hist_converted = int(db.query(func.count(Lead.id)).filter(Lead.converted == 1).scalar() or 0)
    hist_rate = round((hist_converted / hist_total) * 100.0, 2) if hist_total > 0 else 0.0

    active_model = get_active_model_version(db)
    model_auc = round(float(active_model.roc_auc), 4) if active_model else None

    # Score distribution buckets
    score_buckets = [
        ("0-19", 0, 19),
        ("20-39", 20, 39),
        ("40-49", 40, 49),
        ("50-64", 50, 64),
        ("65-79", 65, 79),
        ("80-100", 80, 100),
    ]
    score_dist = []
    for label, lo, hi in score_buckets:
        cnt = int(
            db.query(func.count(Lead.id))
            .filter(Lead.lead_score >= lo, Lead.lead_score <= hi)
            .scalar()
            or 0
        )
        score_dist.append({"bucket": label, "count": cnt})

    # Lead source performance (top 8 sources)
    source_rows = (
        db.query(
            func.coalesce(Lead.lead_source, "Missing").label("source"),
            func.count(Lead.id).label("total"),
            func.sum(case((Lead.converted == 1, 1), else_=0)).label("converted_cnt"),
            func.avg(Lead.lead_score).label("avg_score"),
        )
        .group_by(func.coalesce(Lead.lead_source, "Missing"))
        .order_by(func.count(Lead.id).desc())
        .limit(8)
        .all()
    )
    lead_source_perf = [
        {
            "source": r.source,
            "total": int(r.total),
            "converted": int(r.converted_cnt or 0),
            "conversion_rate": round(((r.converted_cnt or 0) / r.total) * 100.0, 1) if r.total else 0.0,
            "avg_score": round(float(r.avg_score or 0.0), 1),
        }
        for r in source_rows
    ]

    # Conversion by Lead Origin
    origin_rows = (
        db.query(
            Lead.lead_origin,
            func.count(Lead.id).label("total"),
            func.sum(case((Lead.converted == 1, 1), else_=0)).label("converted_cnt"),
            func.avg(Lead.lead_score).label("avg_score"),
        )
        .group_by(Lead.lead_origin)
        .order_by(func.count(Lead.id).desc())
        .all()
    )
    origin_perf = [
        {
            "origin": r.lead_origin,
            "total": int(r.total),
            "converted": int(r.converted_cnt or 0),
            "conversion_rate": round(((r.converted_cnt or 0) / r.total) * 100.0, 1) if r.total else 0.0,
            "avg_score": round(float(r.avg_score or 0.0), 1),
        }
        for r in origin_rows
    ]

    recent_high = (
        db.query(Lead)
        .filter(Lead.lead_category == "High Potential")
        .order_by(Lead.created_at.desc(), Lead.lead_score.desc())
        .limit(8)
        .all()
    )
    recent_high_list = [
        {
            "id": l.id,
            "lead_number": l.lead_number,
            "prospect_id": l.prospect_id,
            "full_name": l.full_name,
            "lead_source": l.lead_source or "Missing",
            "lead_origin": l.lead_origin,
            "total_visits": l.total_visits,
            "total_time_spent_on_website": l.total_time_spent_on_website,
            "last_activity": l.last_activity or "Missing",
            "conversion_probability": l.conversion_probability,
            "lead_score": l.lead_score,
            "lead_category": l.lead_category,
            "data_source": l.data_source,
            "follow_up_status": l.follow_up_status,
        }
        for l in recent_high
    ]

    return {
        "total_leads": total_leads,
        "high_potential_count": high_cnt,
        "medium_potential_count": med_cnt,
        "low_potential_count": low_cnt,
        "historical_conversion_rate": hist_rate,
        "model_auc": model_auc,
        "active_model_name": active_model.algorithm if active_model else None,
        "active_model_version": active_model.version if active_model else None,
        "score_distribution": score_dist,
        "lead_source_performance": lead_source_perf,
        "conversion_by_origin": origin_perf,
        "recent_high_potential_leads": recent_high_list,
    }


def get_model_evaluation_details() -> dict[str, Any]:
    settings = get_settings()
    metrics_dir = Path(settings.ML_REPORTS_DIR) / "metrics"
    eval_path = metrics_dir / "evaluation_summary.json"
    fi_path = metrics_dir / "feature_importance.json"
    shap_path = metrics_dir / "shap_summary.json"

    if not eval_path.is_file():
        return {"available": False, "detail": "No ML evaluation artifacts generated yet."}

    eval_data = json.loads(eval_path.read_text(encoding="utf-8"))
    feat_imp = json.loads(fi_path.read_text(encoding="utf-8")) if fi_path.is_file() else []
    shap_imp = json.loads(shap_path.read_text(encoding="utf-8")) if shap_path.is_file() else []

    return {
        "available": True,
        "evaluation": eval_data,
        "feature_importance": feat_imp,
        "shap_summary": shap_imp,
    }
