"""Logistic Regression classifier (scikit-learn when available, L-BFGS-B SciPy fallback)."""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


class _NumpyLogisticRegression:
    """L2-regularized binary Logistic Regression solved with L-BFGS-B."""

    def __init__(self, C: float = 1.0, max_iter: int = 500, class_weight: str | None = "balanced"):
        self.C = C
        self.max_iter = max_iter
        self.class_weight = class_weight
        self.coef_: np.ndarray | None = None
        self.intercept_: np.ndarray | None = None
        self.classes_ = np.array([0, 1])

    def fit(self, X: np.ndarray, y: np.ndarray) -> "_NumpyLogisticRegression":
        X_arr = np.asarray(X, dtype=np.float64)
        y_arr = np.asarray(y, dtype=np.float64)
        n, d = X_arr.shape

        if self.class_weight == "balanced":
            n_pos = max(float(np.sum(y_arr == 1)), 1.0)
            n_neg = max(float(np.sum(y_arr == 0)), 1.0)
            w_pos = n / (2.0 * n_pos)
            w_neg = n / (2.0 * n_neg)
            sample_w = np.where(y_arr == 1, w_pos, w_neg)
        else:
            sample_w = np.ones(n, dtype=np.float64)

        reg = 1.0 / max(self.C, 1e-6)

        def loss_and_grad(params: np.ndarray) -> tuple[float, np.ndarray]:
            w = params[:d]
            b = params[d]
            logits = np.clip(X_arr @ w + b, -30.0, 30.0)
            preds = expit(logits)
            eps = 1e-12
            loss = -np.sum(sample_w * (y_arr * np.log(preds + eps) + (1.0 - y_arr) * np.log(1.0 - preds + eps)))
            loss = loss / n + 0.5 * (reg / n) * float(np.dot(w, w))
            err = sample_w * (preds - y_arr) / n
            grad_w = X_arr.T @ err + (reg / n) * w
            grad_b = np.sum(err)
            return float(loss), np.concatenate([grad_w, [grad_b]])

        res = minimize(
            loss_and_grad,
            np.zeros(d + 1, dtype=np.float64),
            method="L-BFGS-B",
            jac=True,
            options={"maxiter": self.max_iter},
        )
        self.coef_ = res.x[:d].reshape(1, -1)
        self.intercept_ = np.array([res.x[d]], dtype=np.float64)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.coef_ is None or self.intercept_ is None:
            raise RuntimeError("Model is not fitted.")
        logits = np.clip(np.asarray(X, dtype=np.float64) @ self.coef_[0] + self.intercept_[0], -30.0, 30.0)
        p1 = expit(logits)
        return np.column_stack([1.0 - p1, p1])

    def predict(self, X: np.ndarray) -> np.ndarray:
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


def build_logistic_regression(random_state: int = 42):
    """Return scikit-learn LogisticRegression if permitted, else L-BFGS-B implementation."""
    try:
        from sklearn.linear_model import LogisticRegression

        return LogisticRegression(C=1.0, max_iter=1000, class_weight="balanced", random_state=random_state)
    except ImportError:
        return _NumpyLogisticRegression(C=1.0, max_iter=600, class_weight="balanced")
