"""Lead management, dataset status/upload, and simulated web enquiry workflow endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from backend.app.core.security import get_current_user, require_roles
from backend.app.database.session import get_db
from backend.app.repositories.lead_repository import add_activity_log, get_lead_by_id, list_leads, update_lead_record
from backend.app.schemas.analytics import DatasetStatusResponse
from backend.app.schemas.lead import (
    ActivityCreate,
    ActivityLogResponse,
    LeadCreate,
    LeadDetailResponse,
    LeadListResponse,
    LeadResponse,
    LeadUpdate,
    WebEnquiryCreate,
)
from backend.app.services.lead_service import (
    create_and_score_lead,
    get_dataset_status,
    get_lead_full_detail,
    ingest_uploaded_dataset,
    remove_lead,
    update_and_rescore_lead,
)

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.get("/dataset-status", response_model=DatasetStatusResponse)
def dataset_status(db: Session = Depends(get_db)):
    return get_dataset_status(db)


@router.post("/upload-csv")
async def upload_dataset_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    raw_bytes = await file.read()
    return ingest_uploaded_dataset(db, file.filename, raw_bytes, user_id=current_user.id)


@router.post("/web-enquiry", status_code=status.HTTP_201_CREATED)
def submit_simulated_web_enquiry(payload: WebEnquiryCreate, db: Session = Depends(get_db)):
    """Simulated prospective student website enquiry form (demonstrates live CRM + ML scoring)."""
    lead_payload = LeadCreate(
        **payload.model_dump(),
        follow_up_status="New",
        data_source="simulated_web_enquiry",
    )
    saved, prediction = create_and_score_lead(db, lead_payload, user_id=None)
    return {
        "message": "Enquiry submitted, stored in CRM, and scored by SmartLead AI.",
        "lead": LeadResponse.model_validate(saved),
        "prediction": prediction,
    }


@router.get("", response_model=LeadListResponse)
def get_leads(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    search: str | None = None,
    category: str | None = None,
    lead_source: str | None = None,
    lead_origin: str | None = None,
    follow_up_status: str | None = None,
    data_source: str | None = None,
    min_score: int | None = Query(default=None, ge=0, le=100),
    max_score: int | None = Query(default=None, ge=0, le=100),
    sort_by: str = "lead_score",
    sort_dir: str = "desc",
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    result = list_leads(
        db,
        page=page,
        page_size=page_size,
        search=search,
        category=category,
        lead_source=lead_source,
        lead_origin=lead_origin,
        follow_up_status=follow_up_status,
        data_source=data_source,
        min_score=min_score,
        max_score=max_score,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )
    return LeadListResponse(
        items=[LeadResponse.model_validate(item) for item in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@router.get("/{lead_id}", response_model=LeadDetailResponse)
def get_lead_detail(
    lead_id: int,
    db: Session = Depends(get_db),
    _current_user=Depends(get_current_user),
):
    detail = get_lead_full_detail(db, lead_id)
    return LeadDetailResponse(
        lead=LeadResponse.model_validate(detail["lead"]),
        predictions=detail["predictions"],
        activity_logs=[ActivityLogResponse.model_validate(a) for a in detail["activity_logs"]],
        explanation=detail["explanation"],
    )


@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(
    payload: LeadCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    saved, _ = create_and_score_lead(db, payload, user_id=current_user.id)
    return LeadResponse.model_validate(saved)


@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: int,
    payload: LeadUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    updated = update_and_rescore_lead(db, lead_id, payload, user_id=current_user.id)
    return LeadResponse.model_validate(updated)


@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "manager")),
):
    remove_lead(db, lead_id, user_id=current_user.id)
    return None


@router.post("/{lead_id}/activity", response_model=ActivityLogResponse, status_code=status.HTTP_201_CREATED)
def log_follow_up_activity(
    lead_id: int,
    payload: ActivityCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    lead = get_lead_by_id(db, lead_id)
    if not lead:
        raise FileNotFoundError(f"Lead with id={lead_id} not found.")
    if payload.follow_up_status:
        lead.follow_up_status = payload.follow_up_status
        update_lead_record(db, lead)
    log = add_activity_log(
        db,
        action=payload.action,
        details=payload.details,
        lead_id=lead.id,
        user_id=current_user.id,
    )
    return ActivityLogResponse.model_validate(log)
