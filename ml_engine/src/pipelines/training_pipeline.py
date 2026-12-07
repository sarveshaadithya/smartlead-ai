"""End-to-end training, validation, holdout test evaluation, and artifact export pipeline."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from ml_engine.src.data.clean_data import clean_leads_records
from ml_engine.src.data.compat import write_csv_records
from ml_engine.src.data.load_data import load_config, load_raw_leads_records
from ml_engine.src.data.transform_data import LeadPreprocessor, split_dataset
from ml_engine.src.data.validate_data import validate_leads_dataframe
from ml_engine.src.evaluation.confusion_matrix import compute_and_save_confusion_matrix
from ml_engine.src.evaluation.feature_importance import extract_feature_importance
from ml_engine.src.evaluation.metrics import compute_classification_metrics
from ml_engine.src.evaluation.roc_analysis import compute_and_save_roc_and_pr
from ml_engine.src.evaluation.shap_analysis import compute_shap_values, summarize_global_shap
from ml_engine.src.models.model_selector import select_best_model
from ml_engine.src.models.model_trainer import train_and_evaluate_candidates
from ml_engine.src.scoring.lead_segmenter import assign_lead_segment
from ml_engine.src.scoring.probability_calculator import calculate_conversion_probabilities
from ml_engine.src.scoring.score_generator import probabilities_to_scores

ML_ROOT = Path(__file__).resolve().parents[2]


def run_training_pipeline(
    dataset_path: str | Path | None = None,
    version_tag: str | None = None,
) -> dict[str, Any]:
    """Execute complete ML pipeline on real X Education Leads.csv and persist artifacts."""
    cfg = load_config()
    target_col = cfg["dataset"]["target_column"]
    random_state = int(cfg["project"]["random_state"])
    cv_folds = int(cfg["models"]["cv_folds"])
    primary_metric = cfg["models"]["primary_metric"]
    candidate_keys = list(cfg["models"]["candidates"])

    headers, raw_rows = load_raw_leads_records(dataset_path)
    validation = validate_leads_dataframe((headers, raw_rows), require_target=True)
    if not validation.is_valid:
        raise ValueError(f"Dataset validation failed: {validation.errors}")

    cleaned_rows, clean_summary = clean_leads_records(raw_rows, config=cfg, keep_identifiers=True)
    train_rows, val_rows, test_rows = split_dataset(cleaned_rows, config=cfg)

    preprocessor = LeadPreprocessor(cfg)
    X_train = preprocessor.fit_transform(train_rows)
    X_val = preprocessor.transform(val_rows)
    X_test = preprocessor.transform(test_rows)

    y_train = np.asarray([int(r[target_col]) for r in train_rows], dtype=int)
    y_val = np.asarray([int(r[target_col]) for r in val_rows], dtype=int)
    y_test = np.asarray([int(r[target_col]) for r in test_rows], dtype=int)

    candidates = train_and_evaluate_candidates(
        X_train,
        y_train,
        X_val,
        y_val,
        candidate_keys=candidate_keys,
        cv_folds=cv_folds,
        random_state=random_state,
    )
    winner = select_best_model(candidates, primary_metric=primary_metric)
    best_model = winner["estimator"]

    # Holdout test evaluation performed strictly once on the selected model
    test_probs = calculate_conversion_probabilities(best_model, X_test)
    test_metrics = compute_classification_metrics(y_test, test_probs)

    figures_dir = ML_ROOT / "reports" / "figures"
    metrics_dir = ML_ROOT / "reports" / "metrics"
    scored_dir = ML_ROOT / "reports" / "scored_leads"
    models_dir = ML_ROOT / "artifacts" / "models"
    prep_dir = ML_ROOT / "artifacts" / "preprocessors"
    meta_dir = ML_ROOT / "artifacts" / "metadata"
    for d in (figures_dir, metrics_dir, scored_dir, models_dir, prep_dir, meta_dir):
        d.mkdir(parents=True, exist_ok=True)

    cm_result = compute_and_save_confusion_matrix(
        y_test, test_probs, figures_dir / "confusion_matrix.png", model_name=winner["name"]
    )
    roc_pr_result = compute_and_save_roc_and_pr(
        y_test,
        test_probs,
        figures_dir / "roc_curve.png",
        figures_dir / "pr_curve.png",
        model_name=winner["name"],
    )
    feat_importance = extract_feature_importance(
        best_model,
        preprocessor.feature_names_,
        output_image_path=figures_dir / "feature_importance.png",
        top_n=15,
        model_name=winner["name"],
    )

    sample_n = min(500, len(X_test))
    shap_sample = X_test[:sample_n]
    bg_mean = np.mean(X_train, axis=0)
    shap_vals = compute_shap_values(best_model, shap_sample, preprocessor.feature_names_, background_mean=bg_mean)
    shap_summary = summarize_global_shap(
        shap_vals,
        preprocessor.feature_names_,
        output_image_path=figures_dir / "shap_summary.png",
        top_n=15,
    )

    # Save model & preprocessor artifacts
    version = version_tag or datetime.now(timezone.utc).strftime("v%Y%m%d_%H%M%S")
    model_path = models_dir / "best_model.joblib"
    prep_path = prep_dir / "preprocessor.joblib"
    joblib.dump(best_model, model_path)
    joblib.dump({"preprocessor": preprocessor, "train_background_mean": bg_mean}, prep_path)

    # Score all cleaned rows and export CSV
    X_all = preprocessor.transform(cleaned_rows)
    all_probs = calculate_conversion_probabilities(best_model, X_all)
    all_scores = probabilities_to_scores(all_probs)
    high_min = int(cfg["scoring"]["high_potential_min"])
    med_min = int(cfg["scoring"]["medium_potential_min"])

    scored_export_rows: list[dict[str, Any]] = []
    for row, prob, score in zip(cleaned_rows, all_probs, all_scores):
        scored_export_rows.append(
            {
                "Lead ID": row.get("Lead Number") or row.get("Prospect ID") or "",
                "Prospect ID": row.get("Prospect ID") or "",
                "Lead Source": row.get("Lead Source") or "Missing",
                "TotalVisits": row.get("TotalVisits") if row.get("TotalVisits") is not None else "",
                "Total Time Spent on Website": row.get("Total Time Spent on Website") if row.get("Total Time Spent on Website") is not None else "",
                "Last Activity": row.get("Last Activity") or "Missing",
                "Conversion Probability": round(float(prob), 4),
                "Lead Score": score,
                "Lead Category": assign_lead_segment(score, high_min=high_min, medium_min=med_min),
                "Actual Converted": row.get("Converted", ""),
            }
        )
    scored_csv_path = scored_dir / "scored_leads.csv"
    write_csv_records(
        scored_csv_path,
        [
            "Lead ID",
            "Prospect ID",
            "Lead Source",
            "TotalVisits",
            "Total Time Spent on Website",
            "Last Activity",
            "Conversion Probability",
            "Lead Score",
            "Lead Category",
            "Actual Converted",
        ],
        scored_export_rows,
    )

    candidate_summaries = [
        {
            "key": c["key"],
            "name": c["name"],
            "train_metrics": c["train_metrics"],
            "val_metrics": c["val_metrics"],
            "cv_metrics": c["cv_metrics"],
        }
        for c in candidates
    ]

    trained_at = datetime.now(timezone.utc).isoformat()
    evaluation_summary = {
        "model_version": version,
        "trained_at": trained_at,
        "dataset": {
            "rows": validation.row_count,
            "columns": validation.column_count,
            "train_rows": len(train_rows),
            "val_rows": len(val_rows),
            "test_rows": len(test_rows),
            "features_count": len(preprocessor.feature_names_),
            "cleaning_summary": clean_summary,
        },
        "selected_model": {
            "key": winner["key"],
            "name": winner["name"],
            "val_metrics": winner["val_metrics"],
            "cv_metrics": winner["cv_metrics"],
            "test_metrics": test_metrics,
        },
        "candidates": candidate_summaries,
        "confusion_matrix": cm_result,
        "roc_analysis": roc_pr_result,
        "scored_leads_csv": str(scored_csv_path),
    }

    (metrics_dir / "evaluation_summary.json").write_text(json.dumps(evaluation_summary, indent=2), encoding="utf-8")
    (metrics_dir / "feature_importance.json").write_text(json.dumps(feat_importance[:25], indent=2), encoding="utf-8")
    (metrics_dir / "shap_summary.json").write_text(json.dumps(shap_summary[:25], indent=2), encoding="utf-8")

    metadata = {
        "version": version,
        "algorithm": winner["name"],
        "model_key": winner["key"],
        "trained_at": trained_at,
        "metrics": test_metrics,
        "val_metrics": winner["val_metrics"],
        "cv_metrics": winner["cv_metrics"],
        "feature_count": len(preprocessor.feature_names_),
        "model_path": str(model_path),
        "preprocessor_path": str(prep_path),
    }
    (meta_dir / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return evaluation_summary


if __name__ == "__main__":
    summary = run_training_pipeline()
    print("Selected Model:", summary["selected_model"]["name"])
    print("Test Metrics:", summary["selected_model"]["test_metrics"])
