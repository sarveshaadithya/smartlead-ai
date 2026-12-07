@echo off
python -m venv .venv
call .venv\Scripts\activate.bat
pip install -r requirements.txt
cd frontend
call npm install
cd ..
echo Setup complete. Copy .env.example to .env and place Leads.csv in ml_engine\data\raw\Leads.csv.
