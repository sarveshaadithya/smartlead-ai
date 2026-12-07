"""Random Forest classifier (scikit-learn when available, bagged NumPy trees fallback)."""

from __future__ import annotations

import numpy as np

from ml_engine.src.models.decision_tree import _NumpyDecisionTreeClassifier


class _NumpyRandomForestClassifier:
    """Bagged ensemble of CART Decision Trees with sqrt feature subsampling."""

    def __init__(self, n_estimators: int = 40, max_depth: int = 7, min_samples_leaf: int = 10, random_state: int = 42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.random_state = random_state
        self.trees_: list[_NumpyDecisionTreeClassifier] = []
        self.feature_importances_: np.ndarray | None = None
        self.classes_ = np.array([0, 1])

    def fit(self, X: np.ndarray, y: np.ndarray) -> "_NumpyRandomForestClassifier":
        X_arr = np.asarray(X, dtype=np.float64)
        y_arr = np.asarray(y, dtype=np.int64)
        n = len(y_arr)
        rng = np.random.default_rng(self.random_state)
        self.trees_ = []
        imp_sum = np.zeros(X_arr.shape[1], dtype=np.float64)

        for i in range(self.n_estimators):
            idx = rng.integers(0, n, size=n)
            tree = _NumpyDecisionTreeClassifier(
                max_depth=self.max_depth,
                min_samples_leaf=self.min_samples_leaf,
                max_features="sqrt",
                random_state=self.random_state + i,
            )
            tree.fit(X_arr[idx], y_arr[idx])
            self.trees_.append(tree)
            if tree.feature_importances_ is not None:
                imp_sum += tree.feature_importances_

        total = float(np.sum(imp_sum))
        self.feature_importances_ = imp_sum / total if total > 0 else imp_sum
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        probs = np.mean([t.predict_proba(X)[:, 1] for t in self.trees_], axis=0)
        return np.column_stack([1.0 - probs, probs])

    def predict(self, X: np.ndarray) -> np.ndarray:
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


def build_random_forest(random_state: int = 42):
    """Return scikit-learn RandomForestClassifier if permitted, else NumPy bagged trees."""
    try:
        from sklearn.ensemble import RandomForestClassifier

        return RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_leaf=8,
            class_weight="balanced",
            n_jobs=-1,
            random_state=random_state,
        )
    except ImportError:
        return _NumpyRandomForestClassifier(n_estimators=40, max_depth=7, min_samples_leaf=10, random_state=random_state)
