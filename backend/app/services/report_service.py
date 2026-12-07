"""Report generation and export service."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.database.models import Lead, Report
from backend.app.services.analytics_service import get_model_evaluation_details, get_overview_analytics
from backend.app.utils.file_handler import export_records_to_csv


def generate_scored_leads_csv_report(db: Session, user_id: int | None = None, category: str | None = None) -> Path:
    settings = get_settings()
    query = db.query(Lead)
    if category:
        query = query.filter(Lead.lead_category == category)
    leads = query.order_by(Lead.lead_score.desc(), Lead.id.asc()).all()

    fieldnames = [
        "Lead ID",
        "Prospect ID",
        "Lead Source",
        "Website Visits",
        "Time Spent on Website",
        "Last Activity",
        "Conversion Probability",
        "Lead Score",
        "Lead Category",
        "Follow-Up Status",
        "Data Source",
    ]
    rows = [
        {
            "Lead ID": l.lead_number or l.id,
            "Prospect ID": l.prospect_id,
            "Lead Source": l.lead_source or "Missing",
            "Website Visits": l.total_visits if l.total_visits is not None else "",
            "Time Spent on Website": l.total_time_spent_on_website if l.total_time_spent_on_website is not None else "",
            "Last Activity": l.last_activity or "Missing",
            "Conversion Probability": round(float(l.conversion_probability), 4) if l.conversion_probability is not None else "",
            "Lead Score": l.lead_score if l.lead_score is not None else "",
            "Lead Category": l.lead_category or "Unscored",
            "Follow-Up Status": l.follow_up_status,
            "Data Source": l.data_source,
        }
        for l in leads
    ]

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_path = Path(settings.ML_REPORTS_DIR) / "scored_leads" / f"scored_leads_export_{ts}.csv"
    export_records_to_csv(out_path, fieldnames, rows)

    db.add(
        Report(
            report_name=out_path.name,
            report_type="scored_leads_csv",
            file_path=str(out_path),
            row_count=len(rows),
            generated_by=user_id,
        )
    )
    db.commit()
    return out_path


def generate_analytics_json_report(db: Session, user_id: int | None = None) -> dict[str, Any]:
    settings = get_settings()
    overview = get_overview_analytics(db)
    eval_details = get_model_evaluation_details()
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "overview": overview,
        "model_evaluation": eval_details,
    }
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_path = Path(settings.ML_REPORTS_DIR) / "metrics" / f"analytics_report_{ts}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    db.add(
        Report(
            report_name=out_path.name,
            report_type="analytics_report",
            file_path=str(out_path),
            row_count=overview["total_leads"],
            generated_by=user_id,
        )
    )
    db.commit()
    return payload


def list_available_charts() -> list[dict[str, str]]:
    settings = get_settings()
    fig_dir = Path(settings.ML_REPORTS_DIR) / "figures"
    if not fig_dir.is_dir():
        return []
    return [
        {"name": p.name, "url": f"/api/v1/reports/charts/{p.name}"}
        for p in sorted(fig_dir.glob("*.png"))
    ]


def resolve_chart_path(chart_name: str) -> Path:
    settings = get_settings()
    safe_name = Path(chart_name).name
    fig_path = Path(settings.ML_REPORTS_DIR) / "figures" / safe_name
    if not fig_path.is_file() or fig_path.suffix.lower() != ".png":
        raise FileNotFoundError(f"Chart '{safe_name}' not found.")
    return fig_path
