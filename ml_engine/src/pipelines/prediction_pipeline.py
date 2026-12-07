"""Real-time single and batch lead scoring prediction pipeline."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from ml_engine.src.data.clean_data import clean_leads_records
from ml_engine.src.data.load_data import load_config
from ml_engine.src.evaluation.shap_analysis import explain_single_prediction
from ml_engine.src.scoring.lead_segmenter import assign_lead_segment
from ml_engine.src.scoring.probability_calculator import calculate_conversion_probabilities
from ml_engine.src.scoring.score_generator import probability_to_score

ML_ROOT = Path(__file__).resolve().parents[2]


class PredictionPipeline:
    """Loads persisted model + preprocessor and scores incoming leads with SHAP explanations."""

    def __init__(self, model: Any, preprocessor: Any, background_mean: np.ndarray, metadata: dict[str, Any]):
        self.model = model
        self.preprocessor = preprocessor
        self.background_mean = background_mean
        self.metadata = metadata
        self.config = load_config()

    @classmethod
    def load_default(cls, artifacts_dir: str | Path | None = None) -> "PredictionPipeline":
        base = Path(artifacts_dir) if artifacts_dir else ML_ROOT / "artifacts"
        model_path = base / "models" / "best_model.joblib"
        prep_path = base / "preprocessors" / "preprocessor.joblib"
        meta_path = base / "metadata" / "model_metadata.json"

        if not model_path.is_file() or not prep_path.is_file():
            raise FileNotFoundError(
                "Trained ML artifacts not found. Run scripts/train_model.py or upload Leads.csv and trigger training."
            )

        model = joblib.load(model_path)
        prep_bundle = joblib.load(prep_path)
        metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
        return cls(
            model=model,
            preprocessor=prep_bundle["preprocessor"],
            background_mean=prep_bundle["train_background_mean"],
            metadata=metadata,
        )

    def score_single(self, lead_payload: dict[str, Any], top_k_factors: int = 6) -> dict[str, Any]:
        """Predict conversion probability, 0-100 score, segment, and top SHAP drivers."""
        cleaned, _ = clean_leads_records([lead_payload], config=self.config, keep_identifiers=True)
        X = self.preprocessor.transform(cleaned)
        prob = float(calculate_conversion_probabilities(self.model, X)[0])
        score = probability_to_score(prob)
        high_min = int(self.config["scoring"]["high_potential_min"])
        med_min = int(self.config["scoring"]["medium_potential_min"])
        category = assign_lead_segment(score, high_min=high_min, medium_min=med_min)
        factors = explain_single_prediction(
            self.model,
            X[0],
            self.preprocessor.feature_names_,
            background_mean=self.background_mean,
            top_k=top_k_factors,
        )
        return {
            "conversion_probability": round(prob, 4),
            "lead_score": score,
            "lead_category": category,
            "model_version": self.metadata.get("version", "unknown"),
            "algorithm": self.metadata.get("algorithm", "unknown"),
            "top_contributing_features": factors,
        }

    def score_batch(self, lead_payloads: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Score a batch of lead dictionaries efficiently."""
        if not lead_payloads:
            return []
        cleaned, _ = clean_leads_records(lead_payloads, config=self.config, keep_identifiers=True)
        X = self.preprocessor.transform(cleaned)
        probs = calculate_conversion_probabilities(self.model, X)
        high_min = int(self.config["scoring"]["high_potential_min"])
        med_min = int(self.config["scoring"]["medium_potential_min"])
        results: list[dict[str, Any]] = []
        for row, prob in zip(lead_payloads, probs):
            score = probability_to_score(float(prob))
            results.append(
                {
                    "lead_id": row.get("Lead Number") or row.get("Prospect ID") or "",
                    "conversion_probability": round(float(prob), 4),
                    "lead_score": score,
                    "lead_category": assign_lead_segment(score, high_min=high_min, medium_min=med_min),
                }
            )
        return results
