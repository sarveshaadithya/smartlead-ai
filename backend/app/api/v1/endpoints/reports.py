"""Reports, CSV exports, model metrics download, and chart image serving endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user
from backend.app.database.models import Report
from backend.app.database.session import get_db
from backend.app.services.analytics_service import get_model_evaluation_details
from backend.app.services.report_service import (
    generate_analytics_json_report,
    generate_scored_leads_csv_report,
    list_available_charts,
    resolve_chart_path,
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("")
def list_reports(db: Session = Depends(get_db), _current_user=Depends(get_current_user)):
    reports = db.query(Report).order_by(Report.created_at.desc()).limit(50).all()
    return {
        "reports": [
            {
                "id": r.id,
                "report_name": r.report_name,
                "report_type": r.report_type,
                "row_count": r.row_count,
                "created_at": r.created_at,
            }
            for r in reports
        ],
        "charts": list_available_charts(),
    }


@router.get("/export/scored-leads")
def export_scored_leads(
    category: str | None = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    csv_path = generate_scored_leads_csv_report(db, user_id=current_user.id, category=category)
    return FileResponse(
        path=str(csv_path),
        media_type="text/csv",
        filename=csv_path.name,
    )


@router.get("/export/analytics-summary")
def export_analytics_summary(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    payload = generate_analytics_json_report(db, user_id=current_user.id)
    return JSONResponse(
        content=payload,
        headers={"Content-Disposition": 'attachment; filename="smartlead_analytics_report.json"'},
    )


@router.get("/export/model-metrics")
def export_model_metrics(_current_user=Depends(get_current_user)):
    details = get_model_evaluation_details()
    return JSONResponse(
        content=details,
        headers={"Content-Disposition": 'attachment; filename="smartlead_model_metrics.json"'},
    )


@router.get("/charts/{chart_name}")
def download_chart(chart_name: str):
    path = resolve_chart_path(chart_name)
    return FileResponse(path=str(path), media_type="image/png", filename=path.name)
