"""Gradient Boosting & XGBoost classifiers."""

from __future__ import annotations

import xgboost as xgb


def build_gradient_boosting(random_state: int = 42):
    """Return scikit-learn GradientBoostingClassifier if permitted, else exact GBDT via XGBoost."""
    try:
        from sklearn.ensemble import GradientBoostingClassifier

        return GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.06,
            max_depth=3,
            subsample=0.85,
            random_state=random_state,
        )
    except ImportError:
        return xgb.XGBClassifier(
            n_estimators=150,
            learning_rate=0.06,
            max_depth=3,
            subsample=0.85,
            colsample_bytree=1.0,
            reg_lambda=1.0,
            eval_metric="logloss",
            random_state=random_state,
            n_jobs=4,
        )


def build_xgboost(random_state: int = 42):
    """Return tuned XGBoost binary classifier."""
    return xgb.XGBClassifier(
        n_estimators=220,
        learning_rate=0.05,
        max_depth=4,
        subsample=0.85,
        colsample_bytree=0.8,
        min_child_weight=3,
        reg_lambda=1.5,
        eval_metric="logloss",
        random_state=random_state,
        n_jobs=4,
    )
