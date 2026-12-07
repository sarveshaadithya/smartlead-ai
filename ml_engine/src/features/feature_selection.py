"""Leak-free feature selection utilities based on variance and mutual correlation."""

from __future__ import annotations

import numpy as np


def select_informative_features(
    X_train: np.ndarray,
    y_train: np.ndarray,
    feature_names: list[str],
    min_variance: float = 1e-6,
    max_features: int | None = None,
) -> tuple[list[int], list[str], list[dict[str, float]]]:
    """Filter near-zero-variance features and rank remaining features by absolute Pearson correlation
    with the training target (computed strictly on the training split)."""
    variances = np.var(X_train, axis=0)
    keep_indices = [i for i, v in enumerate(variances) if float(v) > min_variance]

    y_centered = y_train.astype(float) - float(np.mean(y_train))
    y_std = float(np.std(y_train)) or 1.0

    scored: list[dict[str, float]] = []
    for idx in keep_indices:
        col = X_train[:, idx]
        col_std = float(np.std(col))
        if col_std <= 0:
            corr = 0.0
        else:
            corr = float(np.mean((col - float(np.mean(col))) * y_centered) / (col_std * y_std))
        scored.append(
            {
                "index": idx,
                "feature": feature_names[idx],
                "abs_correlation": round(abs(corr), 6),
                "correlation": round(corr, 6),
                "variance": round(float(variances[idx]), 6),
            }
        )

    scored.sort(key=lambda d: d["abs_correlation"], reverse=True)
    if max_features is not None and len(scored) > max_features:
        selected_indices = sorted(int(item["index"]) for item in scored[:max_features])
    else:
        selected_indices = sorted(keep_indices)

    selected_names = [feature_names[i] for i in selected_indices]
    return selected_indices, selected_names, scored
