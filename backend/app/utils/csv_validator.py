"""CSV upload validation wrapper using ml_engine schema checks."""

from __future__ import annotations

import csv
import io
from typing import Any

from ml_engine.src.data.validate_data import ValidationReport, validate_leads_dataframe


def validate_uploaded_csv_bytes(raw_bytes: bytes, require_target: bool = True) -> tuple[ValidationReport, list[str], list[dict[str, Any]]]:
    """Decode uploaded CSV bytes and run full X Education 37-column validation."""
    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Uploaded file must be UTF-8 encoded CSV.") from exc

    reader = csv.DictReader(io.StringIO(text))
    headers = list(reader.fieldnames or [])
    rows = [dict(row) for row in reader]
    report = validate_leads_dataframe((headers, rows), require_target=require_target)
    return report, headers, rows
