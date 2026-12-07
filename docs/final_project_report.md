# Final Project Report — SmartLead AI

## Executive Summary
SmartLead AI delivers an end-to-end, production-structured Lead Scoring and Conversion Prediction platform for **X Education** built on the real 9,240-record, 37-column public dataset.

## Key Engineering Highlights
- **Leak-Free ML Pipeline**: Audited all 37 columns, converted 13,380 `'Select'` placeholders to missing values, removed identifiers and 7 post-outcome leakage columns, and kept a strict 15% holdout test split (`n=1,386`) untouched until final evaluation.
- **Model Performance**: Across 5 algorithms compared on validation and 5-fold stratified CV, **XGBoost** achieved the highest validation ROC-AUC (`0.9043`, 5-fold CV `0.9204`) and delivered **0.8981 ROC-AUC**, **82.68% Accuracy**, **79.40% Precision**, **74.34% Recall**, and **76.79% F1** on the final held-out test set.
- **Explainable Scoring**: Every single prediction returns a calibrated conversion probability, 0–100 score, segment (`High Potential`, `Medium Potential`, `Low Potential`), and exact TreeSHAP feature contributions.
- **Enterprise Full Stack**: PostgreSQL 7-table schema + Alembic migrations, FastAPI v1 REST API with JWT & RBAC, React + Vite + Tailwind + Recharts UI, simulated student web enquiry workflow, CSV/JSON/PNG reporting, and Docker Compose deployment.

## Host Environment Note (Windows Python 3.15.2)
On Windows hosts with Smart App Control blocking unsigned C-extension `.pyd` binaries (`pandas`, `sklearn.tree`, `bcrypt`, `psycopg2`), SmartLead AI automatically activates its pure-Python/NumPy/SciPy/XGBoost compatibility adapters (`csv`, `LeadPreprocessor`, L-BFGS-B `LogisticRegression`, CART `DecisionTree`, bagged `RandomForest`, `XGBoost` `pred_contribs=True` TreeSHAP, PBKDF2-HMAC-SHA256, and `pg8000` / pure-Python SQLAlchemy 2.0), while Docker (`python:3.12-slim`) runs full native C extensions directly.
