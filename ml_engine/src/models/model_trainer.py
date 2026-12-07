"""Train all candidate models and evaluate on validation split + 5-fold CV."""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

from ml_engine.src.evaluation.metrics import compute_classification_metrics, cross_validate_model
from ml_engine.src.models.decision_tree import build_decision_tree
from ml_engine.src.models.gradient_boosting import build_gradient_boosting, build_xgboost
from ml_engine.src.models.logistic_regression import build_logistic_regression
from ml_engine.src.models.random_forest import build_random_forest


MODEL_BUILDERS: dict[str, tuple[str, Callable[[int], Any]]] = {
    "logistic_regression": ("Logistic Regression", build_logistic_regression),
    "decision_tree": ("Decision Tree", build_decision_tree),
    "random_forest": ("Random Forest", build_random_forest),
    "gradient_boosting": ("Gradient Boosting", build_gradient_boosting),
    "xgboost": ("XGBoost", build_xgboost),
}


def train_and_evaluate_candidates(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    candidate_keys: list[str] | None = None,
    cv_folds: int = 5,
    random_state: int = 42,
) -> list[dict[str, Any]]:
    """Train each candidate model strictly on X_train/y_train and evaluate on X_val/y_val."""
    keys = candidate_keys or list(MODEL_BUILDERS.keys())
    results: list[dict[str, Any]] = []

    for key in keys:
        if key not in MODEL_BUILDERS:
            continue
        display_name, builder = MODEL_BUILDERS[key]
        model = builder(random_state)
        model.fit(X_train, y_train)

        train_probs = model.predict_proba(X_train)[:, 1]
        val_probs = model.predict_proba(X_val)[:, 1]

        train_metrics = compute_classification_metrics(y_train, train_probs)
        val_metrics = compute_classification_metrics(y_val, val_probs)
        cv_metrics = cross_validate_model(
            lambda b=builder: b(random_state),
            X_train,
            y_train,
            cv_folds=cv_folds,
            random_state=random_state,
        )

        results.append(
            {
                "key": key,
                "name": display_name,
                "estimator": model,
                "train_metrics": train_metrics,
                "val_metrics": val_metrics,
                "cv_metrics": cv_metrics,
            }
        )

    return results
