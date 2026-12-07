"""Select the best performing model based on validation metrics."""

from __future__ import annotations

from typing import Any


def select_best_model(
    candidates: list[dict[str, Any]],
    primary_metric: str = "roc_auc",
) -> dict[str, Any]:
    """Select the candidate maximizing primary_metric on the validation split,
    breaking ties with validation f1_score then cv_roc_auc_mean."""
    if not candidates:
        raise ValueError("No candidate models supplied for selection.")

    return max(
        candidates,
        key=lambda item: (
            float(item["val_metrics"].get(primary_metric, 0.0)),
            float(item["val_metrics"].get("f1_score", 0.0)),
            float(item["cv_metrics"].get("cv_roc_auc_mean", 0.0)),
        ),
    )
