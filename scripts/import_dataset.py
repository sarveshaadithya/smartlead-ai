"""CLI script to validate and import the X Education Leads.csv dataset into the database."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.core.config import get_settings
from backend.app.database.connection import Base, engine
from backend.app.database.session import SessionLocal
from database.seed_data import import_real_leads_into_db, seed_demo_users
from ml_engine.src.data.load_data import load_raw_leads_records
from ml_engine.src.data.validate_data import validate_leads_dataframe


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and import Leads.csv into SmartLead AI DB.")
    parser.add_argument("--csv", type=str, required=False, help="Path to Leads.csv file")
    args = parser.parse_args()

    settings = get_settings()
    target_path = Path(settings.DATASET_PATH)
    if args.csv:
        src = Path(args.csv)
        if not src.is_file():
            raise FileNotFoundError(f"CSV file not found: {src}")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target_path)

    headers, rows = load_raw_leads_records(target_path)
    report = validate_leads_dataframe((headers, rows))
    if not report.is_valid:
        raise ValueError(f"CSV validation failed: {report.errors}")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_demo_users(db)
        imported = import_real_leads_into_db(db, target_path)
        print(f"Validated {report.row_count} rows ({report.column_count} cols). Imported {imported} leads.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
