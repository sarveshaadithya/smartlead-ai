"""Reusable preprocessing & transformation pipeline (no target leakage)."""

from __future__ import annotations

from collections import Counter
from typing import Any

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml_engine.src.data.load_data import load_config
from ml_engine.src.features.feature_engineering import engineer_features_records


class LeadPreprocessor:
    """Fit-on-train-only preprocessor handling outlier capping, imputation,
    rare category consolidation, scaling, and one-hot encoding."""

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or load_config()
        feat_cfg = self.config["features"]
        self.raw_numeric_cols: list[str] = list(feat_cfg["numeric_columns"])
        self.engineered_numeric_cols: list[str] = list(feat_cfg["engineered_numeric_columns"])
        self.numeric_cols: list[str] = self.raw_numeric_cols + self.engineered_numeric_cols
        self.categorical_cols: list[str] = list(feat_cfg["categorical_columns"])
        self.rare_min_freq: float = float(self.config["dataset"].get("rare_category_min_freq", 0.01))

        self.numeric_medians_: dict[str, float] = {}
        self.numeric_caps_: dict[str, tuple[float, float]] = {}
        self.allowed_categories_: dict[str, set[str]] = {}
        self.scaler_ = StandardScaler()
        self.encoder_ = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        self.feature_names_: list[str] = []
        self.is_fitted_: bool = False

    def fit(self, records: list[dict[str, Any]]) -> "LeadPreprocessor":
        """Fit imputers, outlier caps, rare-category thresholds, scaler, and encoder on training rows."""
        enriched = engineer_features_records(records)
        n = max(len(enriched), 1)

        # 1. Numeric medians and 1st/99th percentile caps on raw numeric features
        for col in self.numeric_cols:
            vals = [float(r[col]) for r in enriched if r.get(col) is not None]
            if vals:
                arr = np.asarray(vals, dtype=float)
                self.numeric_medians_[col] = float(np.median(arr))
                if col in self.raw_numeric_cols:
                    self.numeric_caps_[col] = (
                        float(np.percentile(arr, 0.5)),
                        float(np.percentile(arr, 99.5)),
                    )
                else:
                    self.numeric_caps_[col] = (float(arr.min()), float(arr.max()))
            else:
                self.numeric_medians_[col] = 0.0
                self.numeric_caps_[col] = (0.0, 1.0)

        # 2. Categorical frequent category retention
        min_count = max(10, int(self.rare_min_freq * n))
        for col in self.categorical_cols:
            counts = Counter(str(r[col]) if r.get(col) is not None else "Missing" for r in enriched)
            frequent = {cat for cat, cnt in counts.items() if cnt >= min_count or cat == "Missing"}
            self.allowed_categories_[col] = frequent

        X_num = self._build_numeric_matrix(enriched)
        X_cat_raw = self._build_categorical_matrix(enriched)

        self.scaler_.fit(X_num)
        self.encoder_.fit(X_cat_raw)

        cat_names = list(self.encoder_.get_feature_names_out(self.categorical_cols))
        self.feature_names_ = self.numeric_cols + cat_names
        self.is_fitted_ = True
        return self

    def transform(self, records: list[dict[str, Any]]) -> np.ndarray:
        """Transform records into a dense float64 feature matrix."""
        if not self.is_fitted_:
            raise RuntimeError("LeadPreprocessor must be fitted before calling transform().")
        enriched = engineer_features_records(records)
        X_num = self.scaler_.transform(self._build_numeric_matrix(enriched))
        X_cat = self.encoder_.transform(self._build_categorical_matrix(enriched))
        return np.hstack([X_num, X_cat]).astype(np.float64)

    def fit_transform(self, records: list[dict[str, Any]]) -> np.ndarray:
        self.fit(records)
        return self.transform(records)

    def _build_numeric_matrix(self, records: list[dict[str, Any]]) -> np.ndarray:
        rows = []
        for r in records:
            vec = []
            for col in self.numeric_cols:
                val = r.get(col)
                if val is None:
                    val = self.numeric_medians_[col]
                val_f = float(val)
                if col in self.raw_numeric_cols:
                    low, high = self.numeric_caps_[col]
                    val_f = float(np.clip(val_f, low, high))
                vec.append(val_f)
            rows.append(vec)
        return np.asarray(rows, dtype=np.float64)

    def _build_categorical_matrix(self, records: list[dict[str, Any]]) -> list[list[str]]:
        matrix: list[list[str]] = []
        for r in records:
            row_vals = []
            for col in self.categorical_cols:
                raw = r.get(col)
                val = str(raw).strip() if raw is not None and str(raw).strip() != "" else "Missing"
                if val not in self.allowed_categories_[col]:
                    val = "Other"
                row_vals.append(val)
            matrix.append(row_vals)
        return matrix


def split_dataset(
    cleaned_records: list[dict[str, Any]],
    config: dict[str, Any] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Perform stratified train / validation / test split (70% / 15% / 15% by default).
    Test set is held strictly separate until final evaluation."""
    cfg = config or load_config()
    target_col = cfg["dataset"]["target_column"]
    random_state = int(cfg["project"]["random_state"])
    test_size = float(cfg["split"]["test_size"])
    val_size = float(cfg["split"]["val_size"])

    y = np.asarray([int(r[target_col]) for r in cleaned_records], dtype=int)
    indices = np.arange(len(cleaned_records))

    idx_train_val, idx_test = train_test_split(
        indices,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )
    val_fraction_of_train_val = val_size / (1.0 - test_size)
    idx_train, idx_val = train_test_split(
        idx_train_val,
        test_size=val_fraction_of_train_val,
        random_state=random_state,
        stratify=y[idx_train_val],
    )

    train_rows = [cleaned_records[i] for i in idx_train]
    val_rows = [cleaned_records[i] for i in idx_val]
    test_rows = [cleaned_records[i] for i in idx_test]
    return train_rows, val_rows, test_rows
