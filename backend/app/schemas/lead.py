"""Pydantic schemas for leads, filters, web enquiry simulation, and activity logs."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class LeadBase(BaseModel):
    full_name: str | None = Field(default=None, max_length=140)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    lead_origin: str = Field(default="Landing Page Submission", min_length=1, max_length=100)
    lead_source: str | None = Field(default="Google", max_length=100)
    do_not_email: Literal["Yes", "No"] = "No"
    do_not_call: Literal["Yes", "No"] = "No"
    total_visits: float | None = Field(default=0, ge=0)
    total_time_spent_on_website: float | None = Field(default=0, ge=0)
    page_views_per_visit: float | None = Field(default=0, ge=0)
    last_activity: str | None = Field(default="Page Visited on Website", max_length=120)
    country: str | None = Field(default="India", max_length=100)
    specialization: str | None = Field(default=None, max_length=120)
    how_heard: str | None = Field(default=None, max_length=120)
    current_occupation: str | None = Field(default="Unemployed", max_length=120)
    what_matters_most: str | None = Field(default="Better Career Prospects", max_length=140)
    city: str | None = Field(default=None, max_length=100)
    lead_profile: str | None = Field(default=None, max_length=100)
    free_copy_interview: Literal["Yes", "No"] = "No"
    notes: str | None = None


class LeadCreate(LeadBase):
    prospect_id: str | None = None
    lead_number: int | None = None
    converted: int | None = Field(default=None, ge=0, le=1)
    follow_up_status: str = "New"
    data_source: str = "crm_manual"


class WebEnquiryCreate(LeadBase):
    """Simulated prospective student website enquiry payload."""

    full_name: str = Field(..., min_length=2, max_length=140)
    email: str = Field(..., min_length=5, max_length=255)


class LeadUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=140)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    lead_origin: str | None = None
    lead_source: str | None = None
    do_not_email: Literal["Yes", "No"] | None = None
    do_not_call: Literal["Yes", "No"] | None = None
    total_visits: float | None = Field(default=None, ge=0)
    total_time_spent_on_website: float | None = Field(default=None, ge=0)
    page_views_per_visit: float | None = Field(default=None, ge=0)
    last_activity: str | None = None
    country: str | None = None
    specialization: str | None = None
    how_heard: str | None = None
    current_occupation: str | None = None
    what_matters_most: str | None = None
    city: str | None = None
    lead_profile: str | None = None
    free_copy_interview: Literal["Yes", "No"] | None = None
    converted: int | None = Field(default=None, ge=0, le=1)
    follow_up_status: str | None = None
    notes: str | None = None


class ActivityCreate(BaseModel):
    action: str = Field(..., min_length=2, max_length=80)
    details: str = Field(..., min_length=1, max_length=2000)
    follow_up_status: str | None = None


class ActivityLogResponse(BaseModel):
    id: int
    lead_id: int | None
    user_id: int | None
    action: str
    details: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class LeadResponse(BaseModel):
    id: int
    prospect_id: str
    lead_number: int | None
    full_name: str | None
    email: str | None
    phone: str | None
    lead_origin: str
    lead_source: str | None
    do_not_email: str
    do_not_call: str
    total_visits: float | None
    total_time_spent_on_website: float | None
    page_views_per_visit: float | None
    last_activity: str | None
    country: str | None
    specialization: str | None
    how_heard: str | None
    current_occupation: str | None
    what_matters_most: str | None
    city: str | None
    lead_profile: str | None
    free_copy_interview: str
    converted: int | None
    conversion_probability: float | None
    lead_score: int | None
    lead_category: str | None
    follow_up_status: str
    notes: str | None
    data_source: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LeadListResponse(BaseModel):
    items: list[LeadResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class LeadDetailResponse(BaseModel):
    lead: LeadResponse
    predictions: list[dict[str, Any]]
    activity_logs: list[ActivityLogResponse]
    explanation: list[dict[str, Any]]
