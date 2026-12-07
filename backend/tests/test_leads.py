"""Backend tests for dataset validation, CSV upload, lead CRUD, and web enquiry workflow."""

from __future__ import annotations

from pathlib import Path

from ml_engine.src.data.validate_data import EXPECTED_COLUMNS, validate_leads_dataframe


def test_dataset_validation_detects_missing_columns_and_select():
    bad_rows = [{"Prospect ID": "p1", "Lead Number": "1", "Converted": "1"}]
    report = validate_leads_dataframe((["Prospect ID", "Lead Number", "Converted"], bad_rows))
    assert not report.is_valid
    assert len(report.missing_columns) == 34

    full_row = {col: "No" for col in EXPECTED_COLUMNS}
    full_row["Prospect ID"] = "p1"
    full_row["Lead Number"] = "1001"
    full_row["Converted"] = "1"
    full_row["TotalVisits"] = "4"
    full_row["Total Time Spent on Website"] = "600"
    full_row["Page Views Per Visit"] = "2.5"
    full_row["City"] = "Select"
    ok_report = validate_leads_dataframe((EXPECTED_COLUMNS, [full_row]))
    assert ok_report.is_valid
    assert ok_report.select_counts.get("City") == 1


def test_lead_crud_web_enquiry_and_rbac_delete(client, admin_headers, sales_headers):
    # 1. Simulated website enquiry (no auth required for public student form)
    enq = client.post(
        "/api/v1/leads/web-enquiry",
        json={
            "full_name": "Neha Kulkarni",
            "email": "neha.kulkarni@example.com",
            "lead_origin": "Landing Page Submission",
            "lead_source": "Google",
            "total_visits": 6,
            "total_time_spent_on_website": 1240,
            "page_views_per_visit": 4.0,
            "last_activity": "SMS Sent",
        },
    )
    assert enq.status_code == 201
    enq_data = enq.json()
    lead_id = enq_data["lead"]["id"]
    assert enq_data["lead"]["data_source"] == "simulated_web_enquiry"
    assert 0 <= enq_data["lead"]["lead_score"] <= 100
    assert enq_data["prediction"]["lead_category"] in {"High Potential", "Medium Potential", "Low Potential"}

    # 2. List & search leads
    listed = client.get("/api/v1/leads?search=Neha", headers=sales_headers)
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1

    # 3. Update lead and verify automatic re-scoring
    updated = client.put(
        f"/api/v1/leads/{lead_id}",
        json={"total_time_spent_on_website": 1800, "follow_up_status": "Contacted"},
        headers=sales_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["follow_up_status"] == "Contacted"

    # 4. Log follow-up activity
    act = client.post(
        f"/api/v1/leads/{lead_id}/activity",
        json={"action": "PHONE_CALL", "details": "Discussed MBA curriculum.", "follow_up_status": "Counselling Scheduled"},
        headers=sales_headers,
    )
    assert act.status_code == 201

    # 5. Inspect lead details & prediction history
    detail = client.get(f"/api/v1/leads/{lead_id}", headers=sales_headers)
    assert detail.status_code == 200
    assert len(detail.json()["activity_logs"]) >= 2
    assert len(detail.json()["predictions"]) >= 2

    # 6. Sales rep cannot delete; admin can delete
    forbidden_del = client.delete(f"/api/v1/leads/{lead_id}", headers=sales_headers)
    assert forbidden_del.status_code == 403
    ok_del = client.delete(f"/api/v1/leads/{lead_id}", headers=admin_headers)
    assert ok_del.status_code == 204


def test_csv_upload_validation_rejects_bad_and_accepts_valid_slice(client, admin_headers, tmp_path, monkeypatch):
    # Reject invalid CSV missing required columns
    bad_res = client.post(
        "/api/v1/leads/upload-csv",
        files={"file": ("bad.csv", b"col1,col2\n1,2\n", "text/csv")},
        headers=admin_headers,
    )
    assert bad_res.status_code == 400

    # Accept valid X Education CSV slice (first 25 rows of real Leads.csv) into temp path
    real_csv = Path(__file__).resolve().parents[2] / "ml_engine" / "data" / "raw" / "Leads.csv"
    lines = real_csv.read_text(encoding="utf-8").splitlines()[:26]
    sample_bytes = ("\n".join(lines) + "\n").encode("utf-8")

    from backend.app.core.config import get_settings

    settings = get_settings()
    temp_dest = tmp_path / "Leads_upload_test.csv"
    monkeypatch.setattr(settings, "DATASET_PATH", str(temp_dest))

    ok_res = client.post(
        "/api/v1/leads/upload-csv",
        files={"file": ("Leads.csv", sample_bytes, "text/csv")},
        headers=admin_headers,
    )
    assert ok_res.status_code == 200
    payload = ok_res.json()
    assert payload["validation"]["is_valid"] is True
    assert payload["validation"]["row_count"] == 25
    assert payload["leads_imported"] == 25
