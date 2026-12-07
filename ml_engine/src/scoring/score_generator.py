"""Convert conversion probabilities into 0-100 lead scores."""

from __future__ import annotations

import numpy as np


def probability_to_score(probability: float) -> int:
    """Map conversion probability in [0, 1] to integer lead score in [0, 100]."""
    clamped = min(max(float(probability), 0.0), 1.0)
    return int(round(clamped * 100.0))


def probabilities_to_scores(probabilities: np.ndarray) -> list[int]:
    """Vectorized mapping of probability array to integer 0-100 scores."""
    return [probability_to_score(p) for p in probabilities]
