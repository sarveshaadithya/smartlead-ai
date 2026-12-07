# SmartLead AI — Real-Time Lead Scoring & Conversion Prediction Platform

## 1. Real-World Problem Statement
**X Education** is an online education provider that receives prospective student enquiries across landing pages, search engines, referrals, live chat, and marketing campaigns. Sales counsellors face high lead volume with uneven conversion intent—historically only **38.54%** of leads convert (3,561 of 9,240 records in the X Education public dataset). Without automated propensity scoring, sales teams waste outreach capacity on low-intent leads while missing high-intent prospects.

**SmartLead AI** solves this by analyzing historical X Education lead attributes, removing post-outcome target leakage, predicting conversion probabilities, assigning **0–100 lead scores**, explaining key predictive drivers via **SHAP**, and prioritizing leads inside an interactive enterprise CRM dashboard.

---

## 2. Project Objectives
- Validate, clean, and preprocess all **9,240 records and 37 original columns** of the public X Education `Leads.csv` dataset without synthetic data substitution.
- Eliminate identifier columns (`Prospect ID`, `Lead Number`), constant columns, and post-outcome target leakage (`Tags`, `Lead Quality`, `Last Notable Activity`, `Asymmetrique *`).
- Train and compare 5 supervised ML models (**Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, XGBoost**) using 5-fold stratified cross-validation and a strictly held-out test set.
- Convert calibrated probabilities into **0–100 Lead Scores** and actionable segments:
  - **80–100**: High Potential
  - **50–79**: Medium Potential
  - **0–49**: Low Potential
- Provide a full-stack **FastAPI + PostgreSQL + React + Tailwind + Recharts** platform with JWT authentication, RBAC, simulated live web enquiry intake, SHAP explainability, CSV/JSON/PNG exports, and model retraining.

---

## 3. System Architecture
```
+---------------------------+       Axios / REST (JWT)       +------------------------------+
|  React + Vite + Tailwind  | -----------------------------> |   FastAPI Backend (v1 API)   |
|  Recharts & Dashboard UI  | <----------------------------- |   Pydantic + RBAC + CORS     |
+---------------------------+                                +--------------+---------------+
                                                                            |
                                           +--------------------------------+--------------------------------+
                                           v                                                                 v
                            +------------------------------+                                  +------------------------------+
                            |  PostgreSQL + SQLAlchemy     |                                  |  ML Engine (XGBoost / Sklearn)|
                            |  7 Tables + Alembic          |                                  |  LeadPreprocessor + SHAP     |
                            +------------------------------+                                  +------------------------------+
```

---

## 4. Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS, Recharts, Axios, React Router, Lucide Icons
- **Backend**: Python, FastAPI, Uvicorn, Pydantic v2, PyJWT
- **Machine Learning**: NumPy, SciPy, Scikit-learn, XGBoost, Pandas, SHAP, Joblib, Matplotlib, Seaborn
- **Database**: PostgreSQL 16 (with SQLAlchemy 2.0 & Alembic migrations; SQLite supported for offline local dev/testing)
- **Testing & Deployment**: Pytest, Vitest, React Testing Library, Docker, Docker Compose, Nginx

---

## 5. Dataset Source & Description
- **Dataset**: X Education Lead Scoring public dataset (`ml_engine/data/raw/Leads.csv`)
- **Dimensions**: **9,240 rows × 37 original columns**
- **Target Variable**: `Converted` (`1` = converted: 3,561 rows / 38.54%, `0` = not converted: 5,679 rows / 61.46%)
- **Missing & Placeholder Handling**:
  - Converts **13,380 `'Select'` dropdown placeholders** across `Specialization` (1,942), `How did you hear about X Education` (5,043), `Lead Profile` (4,146), and `City` (2,249) into missing values.
  - Excludes identifier columns (`Prospect ID`, `Lead Number`), 5 zero-variance columns, and 7 post-outcome leakage columns (`Tags`, `Lead Quality`, `Last Notable Activity`, `Asymmetrique *`).
  - If `Leads.csv` is absent, the platform displays a **Dataset Upload & Instructions** screen and never creates synthetic data.

---

## 6. Folder Structure
- `frontend/` — React + Vite + Tailwind enterprise dashboard (`components/`, `pages/`, `services/`, `hooks/`, `context/`, `layouts/`, `utils/`, `tests/`)
- `backend/` — FastAPI REST API (`api/v1/endpoints/`, `core/`, `database/`, `schemas/`, `services/`, `repositories/`, `middleware/`, `utils/`, `tests/`)
- `ml_engine/` — Data validation, cleaning, feature engineering, 5-model training/selection, SHAP explainability, scoring engine, 8 Jupyter notebooks, artifacts, and evaluation reports
- `database/` — `init.sql`, Alembic `migrations/`, `seed_data.py`, `schema_documentation.md`
- `docs/` — Architecture, DB design, API docs, ML methodology, user manual, testing report, and final project report
- `scripts/` — Setup, dataset import, model training, and run scripts
- `deployment/` — `docker-compose.yml`, `Dockerfile.backend`, `Dockerfile.frontend`, `nginx.conf`

---

## 7. Database Schema (7 Tables)
1. `users` — Staff accounts (`admin`, `manager`, `sales_rep`) with salted password hashes
2. `leads` — Prospective student CRM records (`prospect_id`, `lead_number`, engagement metrics, scores, segments)
3. `model_versions` — Registered training runs, hyperparameters/metrics, active deployment flag
4. `predictions` — Latest model probability, 0–100 score, segment, and SHAP drivers per lead
5. `prediction_history` — Audit log of historical scoring events and feature snapshots
6. `activity_logs` — Sales follow-ups, pipeline status changes, CSV uploads, and retraining logs
7. `reports` — Exported CSVs and executive analytics reports

---

## 8. Key API Endpoints (`/api/v1`)
- `POST /auth/register`, `POST /auth/login`, `GET /auth/me`
- `GET /leads/dataset-status`, `POST /leads/upload-csv`
- `POST /leads/web-enquiry` (Simulated student web enquiry intake & live scoring)
- `GET /leads`, `POST /leads`, `GET /leads/{id}`, `PUT /leads/{id}`, `DELETE /leads/{id}`, `POST /leads/{id}/activity`
- `POST /predictions/predict`, `POST /predictions/batch`, `GET /predictions/history/{lead_id}`
- `GET /analytics/overview`, `GET /analytics/model-evaluation`
- `GET /reports`, `GET /reports/export/scored-leads`, `GET /reports/export/analytics-summary`, `GET /reports/export/model-metrics`, `GET /reports/charts/{name}`
- `GET /models`, `POST /models/retrain`

---

## 9. ML Algorithms & Actual Evaluation Results
Evaluated on **9,240 real X Education leads** (Train: 6,468 | Validation: 1,386 | Held-out Test: 1,386) with 94 engineered/encoded leak-free features:

| Model | Val Accuracy | Val Precision | Val Recall | Val F1 | Val ROC-AUC | 5-Fold CV ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **XGBoost (Selected)** | **82.83%** | **79.72%** | **74.34%** | **76.94%** | **0.9043** | **0.9204 ± 0.0074** |
| Gradient Boosting | 82.68% | 79.40% | 74.34% | 76.79% | 0.9041 | 0.9193 ± 0.0081 |
| Logistic Regression | 81.89% | 75.40% | 78.65% | 76.99% | 0.8951 | 0.9101 ± 0.0103 |
| Random Forest | 81.75% | 80.48% | 69.48% | 74.57% | 0.8949 | 0.9126 ± 0.0084 |
| Decision Tree | 80.81% | 73.59% | 78.28% | 75.86% | 0.8823 | 0.8991 ± 0.0085 |

**Final Held-Out Test Set Evaluation (XGBoost, n=1,386 untouched leads):**
- **Accuracy**: `0.8268` (82.68%)
- **Precision**: `0.7940` (79.40%)
- **Recall**: `0.7434` (74.34%)
- **F1 Score**: `0.7679` (76.79%)
- **ROC-AUC**: `0.8981`
- **Average Precision**: `0.8449`
- **Confusion Matrix**: `TN=749, FP=103, FN=137, TP=397`

---

## 10. Visual Analytics Artifacts
Generated plots are stored in `ml_engine/reports/figures/`:
- `eda_conversion_distribution.png`
- `eda_lead_origin_conversion.png`
- `eda_time_spent_distribution.png`
- `eda_missing_values.png`
- `confusion_matrix.png`
- `roc_curve.png`
- `pr_curve.png`
- `feature_importance.png`
- `shap_summary.png`

---

## 11. Installation & Execution

### Docker Compose (Recommended for PostgreSQL + Full Stack)
```bash
cp .env.example .env
# Place Leads.csv in ml_engine/data/raw/Leads.csv (or upload via UI)
cd deployment
docker compose up --build
```
- Frontend: `http://localhost:3000`
- Backend API Docs: `http://localhost:8000/docs`

### Local Development
```bash
# 1. Backend & ML setup
python -m venv .venv
.venv\Scripts\activate   # or source .venv/bin/activate
pip install -r requirements.txt
python scripts/train_model.py
python -m database.seed_data

# 2. Start Backend
set PYTHONPATH=.
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000

# 3. Start Frontend
cd frontend
npm install
npm run dev
```

### Fictional Demo Accounts (Dev/Testing Only)
- **Admin**: `admin@smartlead.demo` / `AdminDemo#2026`
- **Manager**: `manager@smartlead.demo` / `ManagerDemo#2026`
- **Sales Rep**: `sales@smartlead.demo` / `SalesDemo#2026`

---

## 12. Future Enhancements
- Real-time webhook connectors for HubSpot, Salesforce, and website tracking pixels
- Automated data drift & concept drift monitoring on incoming web enquiries
- Probability calibration curves (Platt scaling / Isotonic regression) for cost-sensitive outreach optimization
- Multi-course propensity segmentation and automated counsellor routing
