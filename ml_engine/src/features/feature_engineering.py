"""Domain-driven feature engineering for lead engagement signals."""

from __future__ import annotations

from typing import Any

import numpy as np

from ml_engine.src.data.compat import to_float_or_none


def engineer_features_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Compute leak-free engagement and opt-out features from raw lead attributes.

    Engineered features:
    - avg_time_per_visit: Total Time Spent on Website / max(TotalVisits, 1)
    - engagement_intensity: log1p(Total Time Spent on Website) * (Page Views Per Visit + 1)
    - is_repeat_visitor: 1.0 if TotalVisits >= 2 else 0.0
    - has_email_opt_out: 1.0 if Do Not Email == 'Yes' else 0.0
    - has_call_opt_out: 1.0 if Do Not Call == 'Yes' else 0.0
    """
    enriched: list[dict[str, Any]] = []
    for row in records:
        out = dict(row)
        visits = to_float_or_none(out.get("TotalVisits"))
        time_spent = to_float_or_none(out.get("Total Time Spent on Website"))
        pages_per_visit = to_float_or_none(out.get("Page Views Per Visit"))

        safe_visits = visits if visits is not None and visits > 0 else 1.0
        safe_time = max(time_spent, 0.0) if time_spent is not None else 0.0
        safe_pages = max(pages_per_visit, 0.0) if pages_per_visit is not None else 0.0

        out["avg_time_per_visit"] = round(safe_time / safe_visits, 4)
        out["engagement_intensity"] = round(float(np.log1p(safe_time)) * (safe_pages + 1.0), 4)
        out["is_repeat_visitor"] = 1.0 if (visits is not None and visits >= 2.0) else 0.0
        out["has_email_opt_out"] = 1.0 if str(out.get("Do Not Email", "")).strip().lower() == "yes" else 0.0
        out["has_call_opt_out"] = 1.0 if str(out.get("Do Not Call", "")).strip().lower() == "yes" else 0.0
        enriched.append(out)
    return enriched
