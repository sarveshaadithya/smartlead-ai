# SmartLead AI — Database Schema Documentation

## Overview
SmartLead AI uses **PostgreSQL** (with SQLAlchemy 2.0 ORM and Alembic migrations in `database/migrations/`). Seven relational tables enforce referential integrity, numeric validation constraints, and full auditability for lead scoring and sales follow-up.

## Entity Relationship Summary

| Table | Primary Key | Foreign Keys | Purpose |
| :--- | :--- | :--- | :--- |
| `users` | `id` | — | Authenticated staff accounts (`admin`, `manager`, `sales_rep`) with hashed passwords |
| `leads` | `id` | `assigned_user_id -> users.id` | Prospective student records (historical X Education imports & simulated live web enquiries) |
| `model_versions` | `id` | — | Versioned ML training runs, algorithm metadata, ROC-AUC, F1, and artifact paths |
| `predictions` | `id` | `lead_id -> leads.id`, `model_version_id -> model_versions.id` | Latest conversion probability, 0–100 score, segment, and SHAP top drivers per lead |
| `prediction_history` | `id` | `prediction_id -> predictions.id`, `lead_id -> leads.id`, `model_version_id -> model_versions.id` | Immutable time-series audit trail of every score evaluation |
| `activity_logs` | `id` | `lead_id -> leads.id`, `user_id -> users.id` | Sales follow-up notes, lead lifecycle changes, CSV imports, and retraining events |
| `reports` | `id` | `generated_by -> users.id` | Exported CSVs, analytics reports, and downloadable artifacts |

## Key Constraints & Indexes
- `leads.prospect_id`: `UNIQUE`, indexed.
- `leads.lead_score`: `CHECK (lead_score IS NULL OR (lead_score >= 0 AND lead_score <= 100))`, indexed descending (`idx_leads_score`).
- `leads.total_visits` & `leads.total_time_spent_on_website`: non-negative `CHECK` constraints.
- Cascading deletes on `predictions`, `prediction_history`, and lead-scoped `activity_logs`.
