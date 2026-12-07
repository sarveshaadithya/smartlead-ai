# Installation & Deployment Guide

## Option A: Docker Compose (PostgreSQL + Backend + Frontend)
1. Copy `.env.example` to `.env` and set a strong `SECRET_KEY`.
2. Ensure `ml_engine/data/raw/Leads.csv` is in place (or upload via UI after startup).
3. Run:
   ```bash
   cd deployment
   docker compose up --build
   ```
4. Access the React dashboard at `http://localhost:3000` and FastAPI Swagger docs at `http://localhost:8000/docs`.

## Option B: Local Development
1. Python setup:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate | Linux/Mac: source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Train ML models and seed database:
   ```bash
   python scripts/train_model.py
   python -m database.seed_data
   ```
3. Start FastAPI backend:
   ```bash
   python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
   ```
4. Start React frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
