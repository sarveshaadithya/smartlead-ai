"""Backend tests for scoring math, single/batch prediction API, and SHAP factors."""

from __future__ import annotations

from ml_engine.src.scoring.lead_segmenter import assign_lead_segment
from ml_engine.src.scoring.score_generator import probability_to_score


def test_score_calculation_and_segmentation_bounds():
    assert probability_to_score(0.0) == 0
    assert probability_to_score(1.0) == 100
    assert probability_to_score(0.846) == 85
    assert probability_to_score(-0.2) == 0
    assert probability_to_score(1.4) == 100

    assert assign_lead_segment(80) == "High Potential"
    assert assign_lead_segment(100) == "High Potential"
    assert assign_lead_segment(79) == "Medium Potential"
    assert assign_lead_segment(50) == "Medium Potential"
    assert assign_lead_segment(49) == "Low Potential"
    assert assign_lead_segment(0) == "Low Potential"


def test_prediction_api_single_and_batch(client, sales_headers):
    single = client.post(
        "/api/v1/predictions/predict",
        json={
            "lead_origin": "Lead Add Form",
            "lead_source": "Reference",
            "total_visits": 5,
            "total_time_spent_on_website": 1300,
            "page_views_per_visit": 3.5,
            "last_activity": "SMS Sent",
            "save_to_crm": True,
            "full_name": "Vikram Mehta",
            "email": "vikram.mehta@example.com",
        },
        headers=sales_headers,
    )
    assert single.status_code == 200
    data = single.json()
    assert 0.0 <= data["conversion_probability"] <= 1.0
    assert 0 <= data["lead_score"] <= 100
    assert data["lead_category"] in {"High Potential", "Medium Potential", "Low Potential"}
    assert len(data["top_contributing_features"]) > 0
    assert data["saved_lead_id"] is not None

    hist = client.get(f"/api/v1/predictions/history/{data['saved_lead_id']}", headers=sales_headers)
    assert hist.status_code == 200
    assert len(hist.json()) >= 1

    batch = client.post(
        "/api/v1/predictions/batch",
        json={
            "leads": [
                {
                    "lead_origin": "API",
                    "lead_source": "Google",
                    "total_visits": 2,
                    "total_time_spent_on_website": 120,
                    "page_views_per_visit": 1.0,
                    "last_activity": "Email Bounced",
                },
                {
                    "lead_origin": "Lead Add Form",
                    "lead_source": "Welingak Website",
                    "total_visits": 6,
                    "total_time_spent_on_website": 1400,
                    "page_views_per_visit": 4.0,
                    "last_activity": "SMS Sent",
                },
            ]
        },
        headers=sales_headers,
    )
    assert batch.status_code == 200
    assert batch.json()["count"] == 2
