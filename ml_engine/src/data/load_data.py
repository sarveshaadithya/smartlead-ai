"""Dataset loading utilities for the X Education Lead Scoring dataset."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ml_engine.src.data.compat import read_csv_records, try_import_pandas

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "model_config.yaml"
DEFAULT_DATASET_PATH = Path(__file__).resolve().parents[2] / "data" / "raw" / "Leads.csv"


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load YAML configuration for dataset, features, models, and scoring."""
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def dataset_exists(dataset_path: str | Path | None = None) -> bool:
    """Return True if the real Leads.csv dataset file exists and is non-empty."""
    path = Path(dataset_path) if dataset_path else DEFAULT_DATASET_PATH
    return path.is_file() and path.stat().st_size > 0


def load_raw_leads_records(dataset_path: str | Path | None = None) -> tuple[list[str], list[dict[str, str]]]:
    """Load raw Leads.csv as (columns, list_of_row_dicts) without synthetic fallback."""
    path = Path(dataset_path) if dataset_path else DEFAULT_DATASET_PATH
    if not dataset_exists(path):
        raise FileNotFoundError(
            f"Real X Education dataset not found at '{path}'. "
            "Upload Leads.csv (9,240 records, 37 columns) via the UI or scripts/import_dataset.py."
        )
    return read_csv_records(path)


def load_raw_leads(dataset_path: str | Path | None = None):
    """Load raw Leads.csv as a pandas DataFrame when available, or (columns, records) fallback."""
    path = Path(dataset_path) if dataset_path else DEFAULT_DATASET_PATH
    if not dataset_exists(path):
        raise FileNotFoundError(
            f"Real X Education dataset not found at '{path}'. "
            "Upload Leads.csv (9,240 records, 37 columns) via the UI or scripts/import_dataset.py."
        )
    pd = try_import_pandas()
    if pd is not None:
        return pd.read_csv(path, low_memory=False)
    return load_raw_leads_records(path)
