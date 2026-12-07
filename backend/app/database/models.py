"""SQLAlchemy ORM models for all 7 SmartLead AI database tables."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.database.connection import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="sales_rep", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    leads: Mapped[list["Lead"]] = relationship(back_populates="assigned_user")
    activity_logs: Mapped[list["ActivityLog"]] = relationship(back_populates="user")
    reports: Mapped[list["Report"]] = relationship(back_populates="generated_by_user")


class Lead(Base):
    __tablename__ = "leads"
    __table_args__ = (
        CheckConstraint("total_visits IS NULL OR total_visits >= 0", name="ck_leads_total_visits_nonneg"),
        CheckConstraint(
            "total_time_spent_on_website IS NULL OR total_time_spent_on_website >= 0",
            name="ck_leads_time_nonneg",
        ),
        CheckConstraint("lead_score IS NULL OR (lead_score >= 0 AND lead_score <= 100)", name="ck_leads_score_range"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    prospect_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    lead_number: Mapped[int | None] = mapped_column(Integer, unique=True, index=True, nullable=True)
    full_name: Mapped[str | None] = mapped_column(String(140), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(40), nullable=True)
    lead_origin: Mapped[str] = mapped_column(String(100), nullable=False)
    lead_source: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    do_not_email: Mapped[str] = mapped_column(String(10), default="No", nullable=False)
    do_not_call: Mapped[str] = mapped_column(String(10), default="No", nullable=False)
    total_visits: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_time_spent_on_website: Mapped[float | None] = mapped_column(Float, nullable=True)
    page_views_per_visit: Mapped[float | None] = mapped_column(Float, nullable=True)
    last_activity: Mapped[str | None] = mapped_column(String(120), index=True, nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    specialization: Mapped[str | None] = mapped_column(String(120), nullable=True)
    how_heard: Mapped[str | None] = mapped_column(String(120), nullable=True)
    current_occupation: Mapped[str | None] = mapped_column(String(120), nullable=True)
    what_matters_most: Mapped[str | None] = mapped_column(String(140), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    lead_profile: Mapped[str | None] = mapped_column(String(100), nullable=True)
    free_copy_interview: Mapped[str] = mapped_column(String(10), default="No", nullable=False)

    converted: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    conversion_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    lead_score: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    lead_category: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)
    follow_up_status: Mapped[str] = mapped_column(String(40), default="New", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    data_source: Mapped[str] = mapped_column(String(32), default="historical_csv", nullable=False)

    assigned_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False
    )

    assigned_user: Mapped["User | None"] = relationship(back_populates="leads")
    predictions: Mapped[list["Prediction"]] = relationship(
        back_populates="lead", cascade="all, delete-orphan"
    )
    activity_logs: Mapped[list["ActivityLog"]] = relationship(
        back_populates="lead", cascade="all, delete-orphan"
    )


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    version: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    algorithm: Mapped[str] = mapped_column(String(80), nullable=False)
    model_key: Mapped[str] = mapped_column(String(50), nullable=False)
    accuracy: Mapped[float] = mapped_column(Float, nullable=False)
    precision_score: Mapped[float] = mapped_column(Float, nullable=False)
    recall_score: Mapped[float] = mapped_column(Float, nullable=False)
    f1_score: Mapped[float] = mapped_column(Float, nullable=False)
    roc_auc: Mapped[float] = mapped_column(Float, nullable=False)
    cv_roc_auc_mean: Mapped[float | None] = mapped_column(Float, nullable=True)
    training_rows: Mapped[int] = mapped_column(Integer, nullable=False)
    feature_count: Mapped[int] = mapped_column(Integer, nullable=False)
    metrics_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    artifact_path: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    trained_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    predictions: Mapped[list["Prediction"]] = relationship(back_populates="model_version")
    prediction_histories: Mapped[list["PredictionHistory"]] = relationship(back_populates="model_version")


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"), index=True, nullable=False)
    model_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True
    )
    conversion_probability: Mapped[float] = mapped_column(Float, nullable=False)
    lead_score: Mapped[int] = mapped_column(Integer, nullable=False)
    lead_category: Mapped[str] = mapped_column(String(32), nullable=False)
    top_features_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    predicted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    lead: Mapped["Lead"] = relationship(back_populates="predictions")
    model_version: Mapped["ModelVersion | None"] = relationship(back_populates="predictions")
    history_entries: Mapped[list["PredictionHistory"]] = relationship(
        back_populates="prediction", cascade="all, delete-orphan"
    )


class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    prediction_id: Mapped[int] = mapped_column(
        ForeignKey("predictions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"), index=True, nullable=False)
    model_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True
    )
    conversion_probability: Mapped[float] = mapped_column(Float, nullable=False)
    lead_score: Mapped[int] = mapped_column(Integer, nullable=False)
    lead_category: Mapped[str] = mapped_column(String(32), nullable=False)
    input_snapshot_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    prediction: Mapped["Prediction"] = relationship(back_populates="history_entries")
    model_version: Mapped["ModelVersion | None"] = relationship(back_populates="prediction_histories")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    lead_id: Mapped[int | None] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"), index=True, nullable=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    lead: Mapped["Lead | None"] = relationship(back_populates="activity_logs")
    user: Mapped["User | None"] = relationship(back_populates="activity_logs")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    report_name: Mapped[str] = mapped_column(String(140), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), nullable=False)
    file_path: Mapped[str] = mapped_column(String(255), nullable=False)
    row_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    generated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    generated_by_user: Mapped["User | None"] = relationship(back_populates="reports")
