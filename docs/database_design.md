# Database Design

SmartLead AI implements 7 normalized tables in `database/init.sql` and `database/migrations/versions/0001_initial_schema.py`:

- `users`: `id` (PK), `full_name`, `email` (UNIQUE), `hashed_password`, `role`, `is_active`, timestamps.
- `leads`: `id` (PK), `prospect_id` (UNIQUE), `lead_number` (UNIQUE), demographic & engagement fields, `converted`, `conversion_probability`, `lead_score` (`CHECK 0..100`), `lead_category`, `follow_up_status`, `data_source`, `assigned_user_id` (FK -> `users.id`).
- `model_versions`: `id` (PK), `version` (UNIQUE), `algorithm`, `model_key`, metrics (`accuracy`, `precision_score`, `recall_score`, `f1_score`, `roc_auc`, `cv_roc_auc_mean`), `training_rows`, `feature_count`, `metrics_json`, `artifact_path`, `is_active`.
- `predictions`: `id` (PK), `lead_id` (FK -> `leads.id`), `model_version_id` (FK -> `model_versions.id`), `conversion_probability`, `lead_score`, `lead_category`, `top_features_json`.
- `prediction_history`: `id` (PK), `prediction_id` (FK -> `predictions.id`), `lead_id` (FK -> `leads.id`), `model_version_id` (FK -> `model_versions.id`), score snapshot and `input_snapshot_json`.
- `activity_logs`: `id` (PK), `lead_id` (FK -> `leads.id`), `user_id` (FK -> `users.id`), `action`, `details`, `created_at`.
- `reports`: `id` (PK), `report_name`, `report_type`, `file_path`, `row_count`, `generated_by` (FK -> `users.id`).
