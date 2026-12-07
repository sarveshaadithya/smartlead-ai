"""Classification evaluation metrics and 5-fold stratified cross-validation."""

from __future__ import annotations

from typing import Any, Callable

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold


def compute_classification_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5) -> dict[str, float]:
    """Compute Accuracy, Precision, Recall, F1, and ROC-AUC from ground truth and probabilities."""
    y_pred = (y_prob >= threshold).astype(int)
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
    }


def cross_validate_model(
    builder_fn: Callable[[], Any],
    X: np.ndarray,
    y: np.ndarray,
    cv_folds: int = 5,
    random_state: int = 42,
) -> dict[str, float]:
    """Run stratified k-fold cross-validation and return mean and std ROC-AUC and F1."""
    skf = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_state)
    aucs: list[float] = []
    f1s: list[float] = []
    accs: list[float] = []

    for train_idx, val_idx in skf.split(X, y):
        model = builder_fn()
        model.fit(X[train_idx], y[train_idx])
        probs = model.predict_proba(X[val_idx])[:, 1]
        preds = (probs >= 0.5).astype(int)
        aucs.append(float(roc_auc_score(y[val_idx], probs)))
        f1s.append(float(f1_score(y[val_idx], preds, zero_division=0)))
        accs.append(float(accuracy_score(y[val_idx], preds)))

    return {
        "cv_folds": cv_folds,
        "cv_roc_auc_mean": round(float(np.mean(aucs)), 4),
        "cv_roc_auc_std": round(float(np.std(aucs)), 4),
        "cv_f1_mean": round(float(np.mean(f1s)), 4),
        "cv_accuracy_mean": round(float(np.mean(accs)), 4),
    }
