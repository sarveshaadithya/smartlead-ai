"""Backend tests for analytics overview, model evaluation, and CSV/JSON exports."""

from __future__ import annotations


def test_analytics_overview_and_model_evaluation(client, admin_headers):
    ov = client.get("/api/v1/analytics/overview", headers=admin_headers)
    assert ov.status_code == 200
    ov_json = ov.json()
    assert "total_leads" in ov_json
    assert "score_distribution" in ov_json

    ev = client.get("/api/v1/analytics/model-evaluation", headers=admin_headers)
    assert ev.status_code == 200
    ev_json = ev.json()
    assert ev_json["available"] is True
    assert len(ev_json["evaluation"]["candidates"]) == 5


def test_reports_and_csv_export(client, admin_headers):
    csv_res = client.get("/api/v1/reports/export/scored-leads", headers=admin_headers)
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
    text = csv_res.text
    assert "Lead ID,Prospect ID,Lead Source" in text

    summary_res = client.get("/api/v1/reports/export/analytics-summary", headers=admin_headers)
    assert summary_res.status_code == 200
    assert "overview" in summary_res.json()

    metrics_res = client.get("/api/v1/reports/export/model-metrics", headers=admin_headers)
    assert metrics_res.status_code == 200
    assert metrics_res.json()["available"] is True

    reports_list = client.get("/api/v1/reports", headers=admin_headers)
    assert reports_list.status_code == 200
    assert len(reports_list.json()["charts"]) >= 4
