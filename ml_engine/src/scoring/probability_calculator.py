"""Probability calculator for trained lead scoring models."""

from __future__ import annotations

from typing import Any

import numpy as np


def calculate_conversion_probabilities(model: Any, X: np.ndarray) -> np.ndarray:
    """Compute calibrated conversion probabilities clamped to [0.0, 1.0]."""
    probs = model.predict_proba(X)[:, 1]
    return np.clip(np.asarray(probs, dtype=float), 0.0, 1.0)
