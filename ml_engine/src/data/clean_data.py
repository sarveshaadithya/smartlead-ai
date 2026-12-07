"""Data cleaning and leakage removal for X Education lead records."""

from __future__ import annotations

from typing import Any

import numpy as np

from ml_engine.src.data.compat import is_missing_value, to_float_or_none
from ml_engine.src.data.load_data import load_config


def clean_leads_records(
    records: list[dict[str, Any]],
    config: dict[str, Any] | None = None,
    keep_identifiers: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Clean raw X Education records:
    - Deduplicate exact duplicate rows / Prospect IDs
    - Convert 'Select' placeholder values into None (missing)
    - Normalize categorical casing quirks (e.g. 'google' -> 'Google')
    - Coerce numeric columns cleanly
    - Exclude identifier, constant, and post-outcome target leakage columns from model features
    """
    cfg = config or load_config()
    ds_cfg = cfg["dataset"]
    id_cols = set(ds_cfg["identifier_columns"])
    leakage_cols = set(ds_cfg["leakage_columns"])
    constant_cols = set(ds_cfg["constant_columns"])
    num_cols = set(cfg["features"]["numeric_columns"])
    target_col = ds_cfg["target_column"]

    dropped_cols = leakage_cols | constant_cols
    if not keep_identifiers:
        dropped_cols |= id_cols

    seen_prospects: set[str] = set()
    cleaned: list[dict[str, Any]] = []
    select_replaced = 0
    duplicates_removed = 0

    for row in records:
        pid = str(row.get("Prospect ID", "")).strip()
        if pid:
            if pid in seen_prospects:
                duplicates_removed += 1
                continue
            seen_prospects.add(pid)

        out: dict[str, Any] = {}
        for col, val in row.items():
            if col in dropped_cols:
                continue

            if col == target_col:
                parsed_t = to_float_or_none(val)
                out[col] = int(parsed_t) if parsed_t is not None else None
                continue

            if col in num_cols:
                out[col] = to_float_or_none(val)
                continue

            if is_missing_value(val):
                out[col] = None
                continue

            text = str(val).strip()
            if text == "Select":
                out[col] = None
                select_replaced += 1
            elif col == "Lead Source" and text.lower() == "google":
                out[col] = "Google"
            elif col == "Lead Source" and text.lower() == "bing":
                out[col] = "Bing"
            elif col == "Lead Source" and text.lower() == "youtubechannel":
                out[col] = "YouTube Channel"
            elif col == "What is your current occupation" and text == "Housewife":
                out[col] = "Homemaker"
            else:
                out[col] = text

        cleaned.append(out)

    # Compute outlier bounds on numeric columns (1st and 99th percentiles) for diagnostics
    outlier_summary: dict[str, dict[str, float]] = {}
    for col in sorted(num_cols):
        vals = [r[col] for r in cleaned if r.get(col) is not None]
        if vals:
            arr = np.asarray(vals, dtype=float)
            q1, q99 = float(np.percentile(arr, 1)), float(np.percentile(arr, 99))
            outlier_summary[col] = {
                "min": float(arr.min()),
                "p01": q1,
                "median": float(np.median(arr)),
                "p99": q99,
                "max": float(arr.max()),
                "above_p99_count": int(np.sum(arr > q99)),
            }

    summary = {
        "input_rows": len(records),
        "cleaned_rows": len(cleaned),
        "duplicates_removed": duplicates_removed,
        "select_placeholders_converted": select_replaced,
        "dropped_leakage_columns": sorted(leakage_cols),
        "dropped_constant_columns": sorted(constant_cols),
        "dropped_identifier_columns": sorted(id_cols) if not keep_identifiers else [],
        "outlier_summary": outlier_summary,
    }
    return cleaned, summary
