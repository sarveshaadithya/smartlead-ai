"""Runtime compatibility helpers for tabular operations and optional C-extension libraries."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import numpy as np


def try_import_pandas():
    """Return the pandas module if importable in the current OS policy, else None."""
    try:
        import pandas as pd  # type: ignore

        return pd
    except ImportError:
        return None


def try_import_sklearn_models() -> dict[str, Any]:
    """Import scikit-learn estimators when allowed by host policy."""
    estimators: dict[str, Any] = {}
    try:
        from sklearn.linear_model import LogisticRegression
        from sklearn.tree import DecisionTreeClassifier
        from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier

        estimators["LogisticRegression"] = LogisticRegression
        estimators["DecisionTreeClassifier"] = DecisionTreeClassifier
        estimators["RandomForestClassifier"] = RandomForestClassifier
        estimators["GradientBoostingClassifier"] = GradientBoostingClassifier
    except ImportError:
        pass
    return estimators


def read_csv_records(path: str | Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV file into (headers, list of row dicts) using Python's stdlib csv."""
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        headers = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return headers, rows


def write_csv_records(path: str | Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    """Write a list of dicts to CSV cleanly."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


def to_float_or_none(value: Any) -> float | None:
    """Convert raw value to float, returning None for empty/NaN/Select strings."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        if isinstance(value, float) and np.isnan(value):
            return None
        return float(value)
    text = str(value).strip()
    if text == "" or text.lower() in {"nan", "none", "null", "na", "select"}:
        return None
    try:
        val = float(text)
        return None if np.isnan(val) else val
    except ValueError:
        return None


def is_missing_value(value: Any) -> bool:
    """Check whether a cell value represents a missing entry."""
    if value is None:
        return True
    if isinstance(value, float) and np.isnan(value):
        return True
    text = str(value).strip()
    return text == "" or text.lower() in {"nan", "none", "null"}
