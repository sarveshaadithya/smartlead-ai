"""Pydantic schemas for AI predictions and batch scoring."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class PredictionInput(BaseModel):
    lead_origin: str = Field(default="Landing Page Submission", min_length=1)
    lead_source: str | None = "Google"
    do_not_email: Literal["Yes", "No"] = "No"
    do_not_call: Literal["Yes", "No"] = "No"
    total_visits: float = Field(default=3.0, ge=0)
    total_time_spent_on_website: float = Field(default=350.0, ge=0)
    page_views_per_visit: float = Field(default=2.5, ge=0)
    last_activity: str | None = "Email Opened"
    country: str | None = "India"
    specialization: str | None = None
    how_heard: str | None = None
    current_occupation: str | None = "Unemployed"
    what_matters_most: str | None = "Better Career Prospects"
    city: str | None = None
    lead_profile: str | None = None
    free_copy_interview: Literal["Yes", "No"] = "No"
    save_to_crm: bool = False
    full_name: str | None = None
    email: str | None = None


class ContributingFeature(BaseModel):
    feature: str
    impact: float
    direction: Literal["positive", "negative"]


class PredictionOutput(BaseModel):
    conversion_probability: float
    lead_score: int
    lead_category: str
    model_version: str
    algorithm: str
    top_contributing_features: list[ContributingFeature]
    saved_lead_id: int | None = None


class BatchPredictionRequest(BaseModel):
    leads: list[PredictionInput] = Field(..., min_length=1, max_length=500)


class BatchPredictionResponse(BaseModel):
    count: int
    results: list[dict[str, Any]]


class PredictionHistoryResponse(BaseModel):
    id: int
    prediction_id: int
    lead_id: int
    conversion_probability: float
    lead_score: int
    lead_category: str
    recorded_at: datetime

    model_config = {"from_attributes": True}
