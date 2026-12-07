# Automated Testing Report

## 1. Backend Test Suite (`pytest -v backend/tests`)
All **9** backend integration and unit tests passed (`9 passed in 6.15s`):
- `test_register_and_login_flow` — User registration, duplicate email rejection (409), JWT login, `/auth/me` profile.
- `test_invalid_login_and_protected_endpoint` — Invalid password (401) and unauthorized endpoint protection (401).
- `test_dataset_validation_detects_missing_columns_and_select` — 37-column schema checks & `'Select'` counting.
- `test_lead_crud_web_enquiry_and_rbac_delete` — Simulated student web enquiry, search/pagination, update + re-score, activity log, RBAC delete enforcement (403 for sales_rep, 204 for admin).
- `test_csv_upload_validation_rejects_bad_and_accepts_valid_slice` — Rejects malformed CSV (400), ingests valid X Education CSV slice (200).
- `test_score_calculation_and_segmentation_bounds` — Probability clamping `[0, 1]`, 0–100 score bounds, segment boundaries (`80–100`, `50–79`, `0–49`).
- `test_prediction_api_single_and_batch` — Single prediction with SHAP drivers + CRM persistence + prediction history + batch scoring.
- `test_analytics_overview_and_model_evaluation` — Overview KPIs & 5-model evaluation payload.
- `test_reports_and_csv_export` — Scored leads CSV stream, analytics JSON, model metrics JSON, and PNG chart listing.

## 2. Frontend Test Suite (`npm test` / Vitest + React Testing Library)
All **3** frontend tests passed (`Test Files 1 passed, Tests 3 passed`):
- `LeadScoreBadge` rendering across High/Medium/Low Potential tiers.
- `Login` page rendering and fictional demo account quick-fill.
- `Dashboard` missing-dataset state displaying the CSV upload dropzone and 9,240-record/37-column instructions.

## 3. Production Build (`npm run build`)
Vite production bundle compiled cleanly (`2281 modules transformed`, exit code `0`).
