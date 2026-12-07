"""Decision Tree classifier (scikit-learn when available, pure-NumPy CART fallback)."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass
class _TreeNode:
    prob: float
    feature_idx: int | None = None
    threshold: float | None = None
    left: "_TreeNode | None" = None
    right: "_TreeNode | None" = None


class _NumpyDecisionTreeClassifier:
    """Binary CART Decision Tree using Gini impurity."""

    def __init__(
        self,
        max_depth: int = 6,
        min_samples_leaf: int = 15,
        max_features: int | str | None = None,
        random_state: int = 42,
    ):
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.max_features = max_features
        self.random_state = random_state
        self.root_: _TreeNode | None = None
        self.feature_importances_: np.ndarray | None = None
        self.classes_ = np.array([0, 1])

    def fit(self, X: np.ndarray, y: np.ndarray) -> "_NumpyDecisionTreeClassifier":
        X_arr = np.asarray(X, dtype=np.float64)
        y_arr = np.asarray(y, dtype=np.int64)
        n_features = X_arr.shape[1]
        self._rng = np.random.default_rng(self.random_state)
        self._importances = np.zeros(n_features, dtype=np.float64)
        self.root_ = self._grow(X_arr, y_arr, depth=0)
        total = float(np.sum(self._importances))
        self.feature_importances_ = self._importances / total if total > 0 else np.zeros(n_features, dtype=np.float64)
        return self

    def _select_features(self, n_features: int) -> np.ndarray:
        if self.max_features == "sqrt":
            k = max(1, int(np.sqrt(n_features)))
            return self._rng.choice(n_features, size=k, replace=False)
        if isinstance(self.max_features, int):
            k = min(n_features, max(1, self.max_features))
            return self._rng.choice(n_features, size=k, replace=False)
        return np.arange(n_features)

    def _grow(self, X: np.ndarray, y: np.ndarray, depth: int) -> _TreeNode:
        n = len(y)
        p = float(np.mean(y)) if n > 0 else 0.0
        if depth >= self.max_depth or n < 2 * self.min_samples_leaf or p in (0.0, 1.0):
            return _TreeNode(prob=p)

        parent_gini = 2.0 * p * (1.0 - p)
        best_gain = 0.0
        best_feat = None
        best_thresh = None

        for feat in self._select_features(X.shape[1]):
            col = X[:, feat]
            uniq = np.unique(col)
            if len(uniq) <= 1:
                continue
            if len(uniq) > 16:
                candidates = np.percentile(col, np.linspace(10, 90, 9))
            else:
                candidates = 0.5 * (uniq[:-1] + uniq[1:])

            for thresh in np.unique(candidates):
                left_mask = col <= thresh
                n_l = int(np.sum(left_mask))
                n_r = n - n_l
                if n_l < self.min_samples_leaf or n_r < self.min_samples_leaf:
                    continue
                p_l = float(np.mean(y[left_mask]))
                p_r = float(np.mean(y[~left_mask]))
                gini_split = (n_l / n) * (2.0 * p_l * (1.0 - p_l)) + (n_r / n) * (2.0 * p_r * (1.0 - p_r))
                gain = parent_gini - gini_split
                if gain > best_gain:
                    best_gain = gain
                    best_feat = int(feat)
                    best_thresh = float(thresh)

        if best_feat is None or best_thresh is None:
            return _TreeNode(prob=p)

        self._importances[best_feat] += n * best_gain
        left_mask = X[:, best_feat] <= best_thresh
        return _TreeNode(
            prob=p,
            feature_idx=best_feat,
            threshold=best_thresh,
            left=self._grow(X[left_mask], y[left_mask], depth + 1),
            right=self._grow(X[~left_mask], y[~left_mask], depth + 1),
        )

    def _predict_row(self, row: np.ndarray) -> float:
        node = self.root_
        while node is not None and node.feature_idx is not None and node.threshold is not None:
            node = node.left if row[node.feature_idx] <= node.threshold else node.right
        return node.prob if node is not None else 0.5

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        X_arr = np.asarray(X, dtype=np.float64)
        p1 = np.array([self._predict_row(row) for row in X_arr], dtype=np.float64)
        return np.column_stack([1.0 - p1, p1])

    def predict(self, X: np.ndarray) -> np.ndarray:
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


def build_decision_tree(random_state: int = 42):
    """Return scikit-learn DecisionTreeClassifier if permitted, else NumPy CART fallback."""
    try:
        from sklearn.tree import DecisionTreeClassifier

        return DecisionTreeClassifier(
            max_depth=6,
            min_samples_leaf=15,
            class_weight="balanced",
            random_state=random_state,
        )
    except ImportError:
        return _NumpyDecisionTreeClassifier(max_depth=6, min_samples_leaf=15, random_state=random_state)
