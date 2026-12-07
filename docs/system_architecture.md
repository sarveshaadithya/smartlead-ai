# System Architecture

- **Presentation Tier (`frontend/`)**: React 18 SPA bundled with Vite, styled with Tailwind CSS (white & teal theme), visualizing KPIs and ML curves via Recharts, communicating over Axios with JWT Bearer headers.
- **Application Tier (`backend/`)**: FastAPI REST service exposing `/api/v1` endpoints, Pydantic v2 schema validation, role-based access control (`admin`, `manager`, `sales_rep`), CSV ingestion, and structured error handling.
- **ML Engine (`ml_engine/`)**: Leak-free `LeadPreprocessor`, 5 candidate model trainers, validation selector, holdout evaluator, TreeSHAP explainer, and `PredictionPipeline`.
- **Persistence Tier (`database/`)**: PostgreSQL 16 schema managed via SQLAlchemy 2.0 ORM and Alembic migrations across 7 relational tables (`users`, `leads`, `model_versions`, `predictions`, `prediction_history`, `activity_logs`, `reports`).
