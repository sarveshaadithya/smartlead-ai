"""CLI script to train and evaluate SmartLead AI ML models on Leads.csv."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml_engine.src.pipelines.training_pipeline import run_training_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Train SmartLead AI lead scoring models.")
    parser.add_argument("--dataset", type=str, default=None, help="Optional path to Leads.csv")
    parser.add_argument("--version", type=str, default=None, help="Optional version tag")
    args = parser.parse_args()
    summary = run_training_pipeline(dataset_path=args.dataset, version_tag=args.version)
    print(f"Training complete. Selected model: {summary['selected_model']['name']}")
    print(f"Holdout Test Metrics: {summary['selected_model']['test_metrics']}")


if __name__ == "__main__":
    main()
