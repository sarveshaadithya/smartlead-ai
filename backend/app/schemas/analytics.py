"""Pydantic schemas for analytics, model versions, and dataset status."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class DatasetStatusResponse(BaseModel):
    dataset_present: bool
    dataset_path: str
    db_lead_count: int
    model_ready: bool
    expected_rows: int = 9240
    expected_columns: int = 37
    instructions: str


class ModelVersionResponse(BaseModel):
    id: int
    version: str
    algorithm: str
    model_key: str
    accuracy: float
    precision_score: float
    recall_score: float
    f1_score: float
    roc_auc: float
    cv_roc_auc_mean: float | None
    training_rows: int
    feature_count: int
    is_active: bool
    trained_at: datetime

    model_config = {"from_attributes": True}


class OverviewAnalyticsResponse(BaseModel):
    total_leads: int
    high_potential_count: int
    medium_potential_count: int
    low_potential_count: int
    historical_conversion_rate: float
    model_auc: float | None
    active_model_name: str | None
    active_model_version: str | None
    score_distribution: list[dict[str, Any]]
    lead_source_performance: list[dict[str, Any]]
    conversion_by_origin: list[dict[str, Any]]
    recent_high_potential_leads: list[dict[str, Any]]
