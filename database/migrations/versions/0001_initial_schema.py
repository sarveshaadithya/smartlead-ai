"""Initial SmartLead AI schema with 7 relational tables.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-07 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("role", sa.String(32), nullable=False, server_default="sales_rep"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "leads",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("prospect_id", sa.String(64), nullable=False, unique=True),
        sa.Column("lead_number", sa.Integer(), nullable=True, unique=True),
        sa.Column("full_name", sa.String(140), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(40), nullable=True),
        sa.Column("lead_origin", sa.String(100), nullable=False),
        sa.Column("lead_source", sa.String(100), nullable=True),
        sa.Column("do_not_email", sa.String(10), nullable=False, server_default="No"),
        sa.Column("do_not_call", sa.String(10), nullable=False, server_default="No"),
        sa.Column("total_visits", sa.Float(), nullable=True),
        sa.Column("total_time_spent_on_website", sa.Float(), nullable=True),
        sa.Column("page_views_per_visit", sa.Float(), nullable=True),
        sa.Column("last_activity", sa.String(120), nullable=True),
        sa.Column("country", sa.String(100), nullable=True),
        sa.Column("specialization", sa.String(120), nullable=True),
        sa.Column("how_heard", sa.String(120), nullable=True),
        sa.Column("current_occupation", sa.String(120), nullable=True),
        sa.Column("what_matters_most", sa.String(140), nullable=True),
        sa.Column("city", sa.String(100), nullable=True),
        sa.Column("lead_profile", sa.String(100), nullable=True),
        sa.Column("free_copy_interview", sa.String(10), nullable=False, server_default="No"),
        sa.Column("converted", sa.Integer(), nullable=True),
        sa.Column("conversion_probability", sa.Float(), nullable=True),
        sa.Column("lead_score", sa.Integer(), nullable=True),
        sa.Column("lead_category", sa.String(32), nullable=True),
        sa.Column("follow_up_status", sa.String(40), nullable=False, server_default="New"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("data_source", sa.String(32), nullable=False, server_default="historical_csv"),
        sa.Column("assigned_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "model_versions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("version", sa.String(64), nullable=False, unique=True),
        sa.Column("algorithm", sa.String(80), nullable=False),
        sa.Column("model_key", sa.String(50), nullable=False),
        sa.Column("accuracy", sa.Float(), nullable=False),
        sa.Column("precision_score", sa.Float(), nullable=False),
        sa.Column("recall_score", sa.Float(), nullable=False),
        sa.Column("f1_score", sa.Float(), nullable=False),
        sa.Column("roc_auc", sa.Float(), nullable=False),
        sa.Column("cv_roc_auc_mean", sa.Float(), nullable=True),
        sa.Column("training_rows", sa.Integer(), nullable=False),
        sa.Column("feature_count", sa.Integer(), nullable=False),
        sa.Column("metrics_json", sa.JSON(), nullable=True),
        sa.Column("artifact_path", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("trained_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "predictions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("model_version_id", sa.Integer(), sa.ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("conversion_probability", sa.Float(), nullable=False),
        sa.Column("lead_score", sa.Integer(), nullable=False),
        sa.Column("lead_category", sa.String(32), nullable=False),
        sa.Column("top_features_json", sa.JSON(), nullable=True),
        sa.Column("predicted_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "prediction_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("prediction_id", sa.Integer(), sa.ForeignKey("predictions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False),
        sa.Column("model_version_id", sa.Integer(), sa.ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("conversion_probability", sa.Float(), nullable=False),
        sa.Column("lead_score", sa.Integer(), nullable=False),
        sa.Column("lead_category", sa.String(32), nullable=False),
        sa.Column("input_snapshot_json", sa.JSON(), nullable=True),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "activity_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("action", sa.String(80), nullable=False),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("report_name", sa.String(140), nullable=False),
        sa.Column("report_type", sa.String(50), nullable=False),
        sa.Column("file_path", sa.String(255), nullable=False),
        sa.Column("row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("generated_by", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("reports")
    op.drop_table("activity_logs")
    op.drop_table("prediction_history")
    op.drop_table("predictions")
    op.drop_table("model_versions")
    op.drop_table("leads")
    op.drop_table("users")
