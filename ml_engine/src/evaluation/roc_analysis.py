"""ROC curve and Precision-Recall curve generation."""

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
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score, roc_curve


def _downsample_curve(x: np.ndarray, y: np.ndarray, max_points: int = 80) -> list[dict[str, float]]:
    if len(x) <= max_points:
        indices = np.arange(len(x))
    else:
        indices = np.unique(np.linspace(0, len(x) - 1, max_points, dtype=int))
    return [{"x": round(float(x[i]), 4), "y": round(float(y[i]), 4)} for i in indices]


def compute_and_save_roc_and_pr(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    roc_image_path: str | Path,
    pr_image_path: str | Path,
    model_name: str = "Best Model",
) -> dict[str, Any]:
    """Compute ROC and PR curve coordinates + AUC scores and export PNG charts."""
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    roc_auc = float(roc_auc_score(y_true, y_prob))
    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    avg_prec = float(average_precision_score(y_true, y_prob))

    roc_path = Path(roc_image_path)
    roc_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 4.6))
    ax.plot(fpr, tpr, color="#0d9488", lw=2.2, label=f"{model_name} (AUC = {roc_auc:.4f})")
    ax.plot([0, 1], [0, 1], color="#94a3b8", linestyle="--", lw=1.2, label="Random Baseline")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title(f"ROC Curve — {model_name}", fontweight="bold")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3, linestyle="--")
    plt.tight_layout()
    fig.savefig(roc_path, dpi=150)
    plt.close(fig)

    pr_path = Path(pr_image_path)
    pr_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 4.6))
    ax.plot(recall, precision, color="#0f766e", lw=2.2, label=f"{model_name} (AP = {avg_prec:.4f})")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_title(f"Precision-Recall Curve — {model_name}", fontweight="bold")
    ax.legend(loc="lower left")
    ax.grid(alpha=0.3, linestyle="--")
    plt.tight_layout()
    fig.savefig(pr_path, dpi=150)
    plt.close(fig)

    roc_points = [{"fpr": pt["x"], "tpr": pt["y"]} for pt in _downsample_curve(fpr, tpr)]
    pr_points = [{"recall": pt["x"], "precision": pt["y"]} for pt in _downsample_curve(recall, precision)]
    return {
        "roc_auc": round(roc_auc, 4),
        "average_precision": round(avg_prec, 4),
        "roc_curve": roc_points,
        "pr_curve": pr_points,
        "roc_image_path": str(roc_path),
        "pr_image_path": str(pr_path),
    }
