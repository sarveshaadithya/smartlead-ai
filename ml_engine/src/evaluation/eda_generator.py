"""Generate real exploratory data analysis (EDA) figures and build the 8 project notebooks."""

from __future__ import annotations

from collections import Counter, defaultdict
import os
from pathlib import Path
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "mplconfig"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nbformat as nbf
import numpy as np

from ml_engine.src.data.clean_data import clean_leads_records
from ml_engine.src.data.load_data import load_raw_leads_records
from ml_engine.src.data.validate_data import validate_leads_dataframe

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = ROOT / "reports" / "figures"
NB_DIR = ROOT / "notebooks"


def generate_eda_figures() -> list[Path]:
    """Produce real matplotlib EDA plots from the 9,240 X Education leads."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    _, raw_rows = load_raw_leads_records()
    report = validate_leads_dataframe((list(raw_rows[0].keys()), raw_rows))
    cleaned_rows, _ = clean_leads_records(raw_rows)

    generated: list[Path] = []
    teal = "#0d9488"
    slate = "#64748b"

    # 1. Target distribution
    fig, ax = plt.subplots(figsize=(6, 4))
    counts = [int(report.target_distribution.get("0", 0)), int(report.target_distribution.get("1", 0))]
    bars = ax.bar(["Not Converted (0)", "Converted (1)"], counts, color=[slate, teal], width=0.55)
    ax.set_title("X Education Lead Conversion Distribution (n=9,240)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Number of Leads")
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 80, f"{int(b.get_height()):,}", ha="center", fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    p1 = FIG_DIR / "eda_conversion_distribution.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    generated.append(p1)

    # 2. Conversion rate by Lead Origin
    origin_stats: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for r in cleaned_rows:
        orig = r.get("Lead Origin") or "Missing"
        origin_stats[orig][0] += 1
        origin_stats[orig][1] += int(r["Converted"])
    items = sorted(origin_stats.items(), key=lambda kv: kv[1][0], reverse=True)
    labels = [k for k, _ in items]
    rates = [v[1] / v[0] * 100.0 for _, v in items]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    bars = ax.barh(labels[::-1], rates[::-1], color=teal)
    ax.set_xlabel("Conversion Rate (%)")
    ax.set_title("Conversion Rate by Lead Origin", fontsize=12, fontweight="bold")
    ax.set_xlim(0, 110)
    for b, (_, (tot, _)) in zip(bars, items[::-1]):
        ax.text(b.get_width() + 1.5, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}% (n={tot})", va="center", fontsize=9)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    plt.tight_layout()
    p2 = FIG_DIR / "eda_lead_origin_conversion.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    generated.append(p2)

    # 3. Time spent on website by conversion status
    t_no = [float(r["Total Time Spent on Website"]) for r in cleaned_rows if r["Converted"] == 0 and r.get("Total Time Spent on Website") is not None]
    t_yes = [float(r["Total Time Spent on Website"]) for r in cleaned_rows if r["Converted"] == 1 and r.get("Total Time Spent on Website") is not None]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.hist(t_no, bins=30, alpha=0.6, color=slate, label=f"Not Converted (median={np.median(t_no):.0f}s)")
    ax.hist(t_yes, bins=30, alpha=0.65, color=teal, label=f"Converted (median={np.median(t_yes):.0f}s)")
    ax.set_title("Total Time Spent on Website vs Conversion", fontsize=12, fontweight="bold")
    ax.set_xlabel("Total Time Spent (seconds)")
    ax.set_ylabel("Lead Count")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    p3 = FIG_DIR / "eda_time_spent_distribution.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    generated.append(p3)

    # 4. Top missing & 'Select' placeholder columns
    combined_missing = Counter()
    for col, cnt in report.missing_counts.items():
        combined_missing[col] += cnt
    for col, cnt in report.select_counts.items():
        combined_missing[f"{col} (incl. Select)"] += cnt
    top_miss = sorted(report.missing_counts.items(), key=lambda x: x[1], reverse=True)[:12]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh([k for k, _ in top_miss][::-1], [v / report.row_count * 100 for _, v in top_miss][::-1], color="#0f766e")
    ax.set_xlabel("Missing Percentage (%)")
    ax.set_title("Top Columns by Explicit Missing Values (Raw CSV)", fontsize=12, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    plt.tight_layout()
    p4 = FIG_DIR / "eda_missing_values.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    generated.append(p4)

    return generated


def _build_notebook(title: str, markdown_intro: str, code_cells: list[str]) -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    cells = [nbf.v4.new_markdown_cell(f"# {title}\n\n{markdown_intro}")]
    for code in code_cells:
        cells.append(nbf.v4.new_code_cell(code.strip()))
    nb.cells = cells
    return nb


def generate_notebooks() -> list[Path]:
    """Create all 8 structured Jupyter notebooks in ml_engine/notebooks/."""
    NB_DIR.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, str, str, list[str]]] = [
        (
            "01_business_understanding.ipynb",
            "01 - Business Understanding (X Education Lead Scoring)",
            "Define X Education's lead conversion problem, sales prioritization goals, KPIs (ROC-AUC, Precision@HighPotential), and target leakage boundaries.",
            [
                "from pathlib import Path\nfrom ml_engine.src.data.load_data import load_config, dataset_exists\nconfig = load_config()\nprint('Project:', config['project'])\nprint('Dataset available:', dataset_exists())",
                "print('Scoring segments:', config['scoring'])\nprint('Excluded leakage columns:', config['dataset']['leakage_columns'])",
            ],
        ),
        (
            "02_data_exploration.ipynb",
            "02 - Data Exploration (All 37 Original Columns)",
            "Inspect the 9,240 records and 37 original columns of `Leads.csv`, auditing data types, missing values, `'Select'` placeholders, duplicates, and target balance.",
            [
                "from ml_engine.src.data.load_data import load_raw_leads\nfrom ml_engine.src.data.validate_data import validate_leads_dataframe\ndata = load_raw_leads()\nreport = validate_leads_dataframe(data)\nprint(report.to_dict())",
                "print('Target distribution:', report.target_distribution)\nprint('Select placeholder columns:', report.select_counts)",
            ],
        ),
        (
            "03_data_cleaning.ipynb",
            "03 - Data Cleaning & Target Leakage Removal",
            "Remove identifier columns (`Prospect ID`, `Lead Number`), zero-variance columns, and post-outcome leakage columns (`Tags`, `Lead Quality`, `Last Notable Activity`, `Asymmetrique *`). Convert `'Select'` placeholders to missing.",
            [
                "from ml_engine.src.data.load_data import load_raw_leads_records\nfrom ml_engine.src.data.clean_data import clean_leads_records\ncols, rows = load_raw_leads_records()\ncleaned, summary = clean_leads_records(rows)\nprint(summary)",
            ],
        ),
        (
            "04_feature_engineering.ipynb",
            "04 - Feature Engineering & Preprocessing Pipeline",
            "Create domain engagement features (`avg_time_per_visit`, `engagement_intensity`, `is_repeat_visitor`, opt-out indicators) and fit `LeadPreprocessor` strictly on the training split.",
            [
                "from ml_engine.src.data.load_data import load_raw_leads_records, load_config\nfrom ml_engine.src.data.clean_data import clean_leads_records\nfrom ml_engine.src.data.transform_data import split_dataset, LeadPreprocessor\n_, rows = load_raw_leads_records()\ncleaned, _ = clean_leads_records(rows)\ntrain_r, val_r, test_r = split_dataset(cleaned)\nprep = LeadPreprocessor(load_config())\nX_train = prep.fit_transform(train_r)\nprint('Train matrix:', X_train.shape, 'Features:', len(prep.feature_names_))",
            ],
        ),
        (
            "05_model_training.ipynb",
            "05 - Model Training & Cross-Validation",
            "Train Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, and XGBoost on the training split with 5-fold stratified cross-validation.",
            [
                "from ml_engine.src.pipelines.training_pipeline import run_training_pipeline\nresults = run_training_pipeline()\nprint('Best model:', results['selected_model']['name'])\nfor m in results['candidates']:\n    print(m['name'], 'Val ROC-AUC:', m['val_metrics']['roc_auc'])",
            ],
        ),
        (
            "06_model_evaluation.ipynb",
            "06 - Model Evaluation & Final Holdout Test",
            "Evaluate validation models with Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrix, ROC Curve, and PR Curve, then evaluate the winning model once on the held-out test set.",
            [
                "import json\nfrom pathlib import Path\nmetrics_path = Path('../reports/metrics/evaluation_summary.json')\nprint(json.loads(metrics_path.read_text(encoding='utf-8')))",
            ],
        ),
        (
            "07_lead_scoring.ipynb",
            "07 - Lead Scoring Engine & Segmentation",
            "Convert calibrated conversion probabilities into 0-100 lead scores and assign segments: High Potential (80-100), Medium Potential (50-79), Low Potential (0-49).",
            [
                "from ml_engine.src.pipelines.prediction_pipeline import PredictionPipeline\npipe = PredictionPipeline.load_default()\nsample = {'Lead Origin': 'API', 'Lead Source': 'Google', 'TotalVisits': 5, 'Total Time Spent on Website': 1100, 'Page Views Per Visit': 3.5, 'Last Activity': 'SMS Sent'}\nprint(pipe.score_single(sample))",
            ],
        ),
        (
            "08_model_explainability.ipynb",
            "08 - Global & Local Model Explainability (SHAP)",
            "Inspect global feature importance and per-lead SHAP contributions explaining why a prospective student received a High, Medium, or Low conversion score.",
            [
                "import json\nfrom pathlib import Path\nfi_path = Path('../reports/metrics/feature_importance.json')\nprint(json.loads(fi_path.read_text(encoding='utf-8'))[:10])",
            ],
        ),
    ]

    paths: list[Path] = []
    for filename, title, intro, cells in specs:
        nb = _build_notebook(title, intro, cells)
        out = NB_DIR / filename
        with open(out, "w", encoding="utf-8") as fh:
            nbf.write(nb, fh)
        paths.append(out)
    return paths


if __name__ == "__main__":
    figs = generate_eda_figures()
    nbs = generate_notebooks()
    print(f"Generated {len(figs)} EDA figures and {len(nbs)} notebooks.")
