"""Segment scored leads into High, Medium, and Low Potential buckets."""

from __future__ import annotations


def assign_lead_segment(
    score: int,
    high_min: int = 80,
    medium_min: int = 50,
) -> str:
    """Categorize lead score (0-100):
    80-100 -> High Potential
    50-79  -> Medium Potential
    0-49   -> Low Potential
    """
    if score >= high_min:
        return "High Potential"
    if score >= medium_min:
        return "Medium Potential"
    return "Low Potential"
