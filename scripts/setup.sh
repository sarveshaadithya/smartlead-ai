#!/usr/bin/env bash
set -e
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd frontend && npm install && cd ..
echo "Setup complete. Copy .env.example to .env and place Leads.csv in ml_engine/data/raw/Leads.csv."
