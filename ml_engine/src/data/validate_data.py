"""Schema, completeness, and integrity validation for the X Education Leads dataset."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ml_engine.src.data.compat import is_missing_value, read_csv_records, to_float_or_none

EXPECTED_COLUMNS: list[str] = [
    "Prospect ID",
    "Lead Number",
    "Lead Origin",
    "Lead Source",
    "Do Not Email",
    "Do Not Call",
    "Converted",
    "TotalVisits",
    "Total Time Spent on Website",
    "Page Views Per Visit",
    "Last Activity",
    "Country",
    "Specialization",
    "How did you hear about X Education",
    "What is your current occupation",
    "What matters most to you in choosing a course",
    "Search",
    "Magazine",
    "Newspaper Article",
    "X Education Forums",
    "Newspaper",
    "Digital Advertisement",
    "Through Recommendations",
    "Receive More Updates About Our Courses",
    "Tags",
    "Lead Quality",
    "Update me on Supply Chain Content",
    "Get updates on DM Content",
    "Lead Profile",
    "City",
    "Asymmetrique Activity Index",
    "Asymmetrique Profile Index",
    "Asymmetrique Activity Score",
    "Asymmetrique Profile Score",
    "I agree to pay the amount through cheque",
    "A free copy of Mastering The Interview",
    "Last Notable Activity",
]

REQUIRED_SCORING_COLUMNS: list[str] = [
    "Lead Origin",
    "Lead Source",
    "TotalVisits",
    "Total Time Spent on Website",
    "Page Views Per Visit",
    "Last Activity",
]


@dataclass
class ValidationReport:
    is_valid: bool
    row_count: int
    column_count: int
    missing_columns: list[str] = field(default_factory=list)
    extra_columns: list[str] = field(default_factory=list)
    duplicate_rows: int = 0
    duplicate_prospect_ids: int = 0
    select_counts: dict[str, int] = field(default_factory=dict)
    missing_counts: dict[str, int] = field(default_factory=dict)
    target_distribution: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "row_count": self.row_count,
            "column_count": self.column_count,
            "missing_columns": self.missing_columns,
            "extra_columns": self.extra_columns,
            "duplicate_rows": self.duplicate_rows,
            "duplicate_prospect_ids": self.duplicate_prospect_ids,
            "select_counts": self.select_counts,
            "missing_counts": self.missing_counts,
            "target_distribution": self.target_distribution,
            "errors": self.errors,
            "warnings": self.warnings,
        }


def _to_records(data: Any) -> tuple[list[str], list[dict[str, Any]]]:
    """Normalize DataFrame, (headers, rows), or Path into (headers, records)."""
    if isinstance(data, (str, Path)):
        return read_csv_records(data)
    if isinstance(data, tuple) and len(data) == 2:
        return list(data[0]), list(data[1])
    if hasattr(data, "columns") and hasattr(data, "to_dict"):
        return list(data.columns), data.to_dict(orient="records")
    raise TypeError(f"Unsupported dataset object type: {type(data)!r}")


def validate_leads_dataframe(data: Any, require_target: bool = True) -> ValidationReport:
    """Validate structure, types, duplicates, 'Select' placeholders, and target values."""
    cols, records = _to_records(data)
    errors: list[str] = []
    warnings: list[str] = []

    if len(records) == 0:
        errors.append("Dataset contains zero rows.")

    expected = EXPECTED_COLUMNS if require_target else [c for c in EXPECTED_COLUMNS if c != "Converted"]
    missing_cols = [c for c in expected if c not in cols]
    extra_cols = [c for c in cols if c not in EXPECTED_COLUMNS]

    if missing_cols:
        errors.append(f"Missing expected X Education columns: {missing_cols}")

    target_dist: dict[str, int] = {}
    if require_target and "Converted" in cols:
        target_counter: Counter[str] = Counter()
        invalid_targets: list[Any] = []
        missing_targets = 0
        for row in records:
            raw = row.get("Converted")
            if is_missing_value(raw):
                missing_targets += 1
                continue
            val = to_float_or_none(raw)
            if val not in (0.0, 1.0):
                invalid_targets.append(raw)
            else:
                target_counter[str(int(val))] += 1
        target_dist = dict(target_counter)
        if missing_targets > 0:
            errors.append(f"Target column 'Converted' contains {missing_targets} missing values.")
        if invalid_targets:
            errors.append(f"Target column 'Converted' must be binary (0/1), found: {invalid_targets[:5]}")

    for num_col in ("TotalVisits", "Total Time Spent on Website", "Page Views Per Visit"):
        if num_col in cols:
            bad = 0
            for row in records:
                raw = row.get(num_col)
                if not is_missing_value(raw) and to_float_or_none(raw) is None:
                    bad += 1
            if bad > 0:
                errors.append(f"Column '{num_col}' contains {bad} non-numeric values.")

    seen_rows: set[tuple[Any, ...]] = set()
    duplicate_rows = 0
    for row in records:
        key = tuple(row.get(c, "") for c in cols)
        if key in seen_rows:
            duplicate_rows += 1
        else:
            seen_rows.add(key)

    duplicate_prospects = 0
    if "Prospect ID" in cols:
        seen_ids: set[str] = set()
        for row in records:
            pid = str(row.get("Prospect ID", "")).strip()
            if pid:
                if pid in seen_ids:
                    duplicate_prospects += 1
                else:
                    seen_ids.add(pid)

    if duplicate_rows > 0:
        warnings.append(f"Found {duplicate_rows} exact duplicate rows.")
    if duplicate_prospects > 0:
        warnings.append(f"Found {duplicate_prospects} duplicate Prospect ID values.")

    select_counts: dict[str, int] = {}
    missing_counts: dict[str, int] = {}
    for col in cols:
        na_cnt = 0
        sel_cnt = 0
        for row in records:
            val = row.get(col)
            if is_missing_value(val):
                na_cnt += 1
            elif str(val).strip() == "Select":
                sel_cnt += 1
        if na_cnt > 0:
            missing_counts[col] = na_cnt
        if sel_cnt > 0:
            select_counts[col] = sel_cnt

    if len(records) != 9240 and require_target and len(records) > 0:
        warnings.append(f"Expected 9,240 rows for standard X Education dataset; received {len(records)} rows.")

    return ValidationReport(
        is_valid=len(errors) == 0,
        row_count=len(records),
        column_count=len(cols),
        missing_columns=missing_cols,
        extra_columns=extra_cols,
        duplicate_rows=duplicate_rows,
        duplicate_prospect_ids=duplicate_prospects,
        select_counts=select_counts,
        missing_counts=missing_counts,
        target_distribution=target_dist,
        errors=errors,
        warnings=warnings,
    )
