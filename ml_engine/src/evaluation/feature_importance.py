"""Global feature importance extraction and chart export."""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
from typing import Any

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "mplconfig"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def extract_feature_importance(
    model: Any,
    feature_names: list[str],
    output_image_path: str | Path | None = None,
    top_n: int = 15,
    model_name: str = "Best Model",
) -> list[dict[str, Any]]:
    """Extract normalized global feature importances from tree or linear models."""
    if hasattr(model, "feature_importances_"):
        raw_scores = np.asarray(model.feature_importances_, dtype=float)
    elif hasattr(model, "coef_"):
        raw_scores = np.abs(np.asarray(model.coef_, dtype=float).ravel())
    else:
        raw_scores = np.ones(len(feature_names), dtype=float)

    total = float(np.sum(raw_scores)) or 1.0
    norm_scores = raw_scores / total

    ranked = sorted(
        [
            {"feature": fname, "importance": round(float(score), 6)}
            for fname, score in zip(feature_names, norm_scores)
        ],
        key=lambda d: d["importance"],
        reverse=True,
    )

    if output_image_path is not None and ranked:
        top = ranked[:top_n]
        out_path = Path(output_image_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(8, 5.2))
        ax.barh(
            [item["feature"] for item in top][::-1],
            [item["importance"] * 100.0 for item in top][::-1],
            color="#0d9488",
        )
        ax.set_xlabel("Relative Importance (%)")
        ax.set_title(f"Top {len(top)} Feature Importances — {model_name}", fontweight="bold")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        plt.tight_layout()
        fig.savefig(out_path, dpi=150)
        plt.close(fig)

    return ranked
