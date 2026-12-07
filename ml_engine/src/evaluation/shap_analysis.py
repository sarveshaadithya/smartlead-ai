"""Global and per-lead SHAP explainability (uses shap library or exact TreeSHAP via XGBoost)."""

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
import xgboost as xgb


def compute_shap_values(
    model: Any,
    X_sample: np.ndarray,
    feature_names: list[str],
    background_mean: np.ndarray | None = None,
) -> np.ndarray:
    """Compute SHAP values matrix of shape (n_samples, n_features)."""
    try:
        import shap  # type: ignore

        if isinstance(model, xgb.XGBClassifier):
            explainer = shap.TreeExplainer(model)
            vals = explainer.shap_values(X_sample)
            return np.asarray(vals, dtype=float)
        if hasattr(model, "coef_"):
            bg = background_mean.reshape(1, -1) if background_mean is not None else np.zeros((1, X_sample.shape[1]))
            explainer = shap.LinearExplainer(model, bg)
            return np.asarray(explainer.shap_values(X_sample), dtype=float)
        explainer = shap.TreeExplainer(model)
        vals = explainer.shap_values(X_sample)
        if isinstance(vals, list):
            return np.asarray(vals[1], dtype=float)
        return np.asarray(vals, dtype=float)
    except Exception:
        # Exact TreeSHAP via XGBoost booster pred_contribs=True
        if isinstance(model, xgb.XGBClassifier):
            dmat = xgb.DMatrix(X_sample)
            contribs = model.get_booster().predict(dmat, pred_contribs=True)
            return np.asarray(contribs[:, :-1], dtype=float)
        # Linear exact log-odds contributions
        if hasattr(model, "coef_"):
            w = np.asarray(model.coef_, dtype=float).ravel()
            bg = background_mean if background_mean is not None else np.zeros(X_sample.shape[1])
            return (X_sample - bg) * w
        # Surrogate sensitivity fallback for custom trees
        base = model.predict_proba(X_sample)[:, 1]
        bg = background_mean if background_mean is not None else np.zeros(X_sample.shape[1])
        shap_mat = np.zeros_like(X_sample, dtype=float)
        for j in range(X_sample.shape[1]):
            X_perm = X_sample.copy()
            X_perm[:, j] = bg[j]
            shap_mat[:, j] = base - model.predict_proba(X_perm)[:, 1]
        return shap_mat


def summarize_global_shap(
    shap_values: np.ndarray,
    feature_names: list[str],
    output_image_path: str | Path | None = None,
    top_n: int = 15,
) -> list[dict[str, float | str]]:
    """Compute mean absolute SHAP values and export summary bar plot."""
    mean_abs = np.mean(np.abs(shap_values), axis=0)
    ranked = sorted(
        [{"feature": f, "mean_abs_shap": round(float(v), 6)} for f, v in zip(feature_names, mean_abs)],
        key=lambda d: float(d["mean_abs_shap"]),
        reverse=True,
    )

    if output_image_path is not None and ranked:
        top = ranked[:top_n]
        out_path = Path(output_image_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig, ax = plt.subplots(figsize=(8, 5.2))
        ax.barh(
            [item["feature"] for item in top][::-1],
            [float(item["mean_abs_shap"]) for item in top][::-1],
            color="#0f766e",
        )
        ax.set_xlabel("Mean |SHAP value| (impact on log-odds / conversion probability)")
        ax.set_title(f"Top {len(top)} Global SHAP Feature Impacts", fontweight="bold")
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        plt.tight_layout()
        fig.savefig(out_path, dpi=150)
        plt.close(fig)

    return ranked


def explain_single_prediction(
    model: Any,
    x_row: np.ndarray,
    feature_names: list[str],
    background_mean: np.ndarray | None = None,
    top_k: int = 6,
) -> list[dict[str, Any]]:
    """Return top contributing features for a single lead prediction."""
    row_2d = x_row.reshape(1, -1)
    shap_row = compute_shap_values(model, row_2d, feature_names, background_mean=background_mean)[0]
    items = [
        {
            "feature": fname,
            "impact": round(float(val), 4),
            "direction": "positive" if val >= 0 else "negative",
        }
        for fname, val in zip(feature_names, shap_row)
    ]
    items.sort(key=lambda d: abs(float(d["impact"])), reverse=True)
    return items[:top_k]
