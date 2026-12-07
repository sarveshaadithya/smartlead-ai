# API Documentation (`/api/v1`)

## Authentication
- `POST /auth/register` — Register a sales rep or manager account; returns JWT token.
- `POST /auth/login` — Authenticate with email/password; returns JWT Bearer token.
- `GET /auth/me` — Return authenticated user profile.

## Leads & Dataset Ingestion
- `GET /leads/dataset-status` — Check whether `Leads.csv` and DB records exist.
- `POST /leads/upload-csv` — Upload and validate 37-column X Education `Leads.csv`.
- `POST /leads/web-enquiry` — Public simulated student website enquiry endpoint; stores and scores lead immediately.
- `GET /leads` — Paginated lead list with search, category, origin, pipeline, and score sorting.
- `GET /leads/{id}` — Full lead details, SHAP explanation, prediction history, and sales activity timeline.
- `POST /leads` / `PUT /leads/{id}` / `DELETE /leads/{id}` — CRM CRUD (delete restricted to `admin`/`manager`).
- `POST /leads/{id}/activity` — Record follow-up notes and update pipeline status.

## Predictions, Analytics, Reports & Models
- `POST /predictions/predict` — Score single lead with SHAP drivers (optional `save_to_crm`).
- `POST /predictions/batch` — Batch score up to 500 leads.
- `GET /predictions/history/{lead_id}` — Audit history for lead predictions.
- `GET /analytics/overview` — Dashboard KPIs, score distribution, source & origin metrics.
- `GET /analytics/model-evaluation` — Candidate metrics, confusion matrix, ROC curve, feature importance, SHAP summary.
- `GET /reports/export/scored-leads` — Download scored leads CSV.
- `GET /reports/export/analytics-summary` — Download analytics JSON report.
- `GET /reports/export/model-metrics` — Download model evaluation JSON.
- `GET /reports/charts/{chart_name}` — Serve generated PNG figures.
- `GET /models` / `POST /models/retrain` — Inspect model registry and trigger retraining (`admin`/`manager`).
