from unittest.mock import MagicMock

from app.services import ai_analysis_service
from app.services.ai_analysis_service import GeminiAnalysisSchema


def _upload_report(client, headers, filename, content, content_type):
    response = client.post(
        "/api/reports/upload",
        headers=headers,
        files={"file": (filename, content, content_type)},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _run_ocr(client, headers, report_id):
    response = client.post(f"/api/reports/{report_id}/ocr", headers=headers)
    assert response.status_code == 200
    return response.json()


def _mock_gemini_success(monkeypatch, risk_flags=None, summary="Summary text."):
    parsed = GeminiAnalysisSchema(
        summary=summary,
        key_findings=["Finding"],
        risk_flags=risk_flags or [],
        recommendations=["Recommendation"],
        limitations=[],
    )
    response = MagicMock()
    response.parsed = parsed
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = response
    monkeypatch.setattr(ai_analysis_service, "_get_client", lambda: fake_client)


def _mock_gemini_failure(monkeypatch):
    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = RuntimeError("boom")
    monkeypatch.setattr(ai_analysis_service, "_get_client", lambda: fake_client)


def _run_analysis(client, headers, report_id):
    response = client.post(f"/api/reports/{report_id}/analysis", headers=headers)
    return response


def test_dashboard_zero_reports(client, auth_headers):
    response = client.get("/api/dashboard", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total_reports"] == 0
    assert body["ocr_completed_count"] == 0
    assert body["ocr_failed_count"] == 0
    assert body["ai_analysis_completed_count"] == 0
    assert body["ai_analysis_failed_count"] == 0
    assert body["reports_with_risk_flags_count"] == 0
    assert body["recent_reports"] == []
    assert body["latest_completed_analyses"] == []

    statuses = {item["status"]: item["count"] for item in body["reports_by_status"]}
    assert statuses["UPLOADED"] == 0
    assert statuses["OCR_COMPLETED"] == 0
    assert set(statuses.keys()) == {
        "UPLOADED",
        "OCR_PROCESSING",
        "OCR_COMPLETED",
        "OCR_FAILED",
        "AI_ANALYSIS_PROCESSING",
        "AI_ANALYSIS_COMPLETED",
        "AI_ANALYSIS_FAILED",
    }


def test_dashboard_totals_and_status_distribution(
    client, auth_headers, sample_png_bytes
):
    ocred_id = _upload_report(
        client, auth_headers, "ocred.png", sample_png_bytes, "image/png"
    )
    plain_id = _upload_report(
        client, auth_headers, "plain.png", sample_png_bytes, "image/png"
    )
    _run_ocr(client, auth_headers, ocred_id)

    response = client.get("/api/dashboard", headers=auth_headers)
    body = response.json()

    assert body["total_reports"] == 2
    assert body["ocr_completed_count"] == 1
    assert body["ocr_failed_count"] == 0

    statuses = {item["status"]: item["count"] for item in body["reports_by_status"]}
    assert statuses["OCR_COMPLETED"] == 1
    assert statuses["UPLOADED"] == 1
    assert plain_id != ocred_id


def test_dashboard_risk_flags_and_analysis_counts(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    flagged_id = _upload_report(
        client, auth_headers, "flagged.png", sample_png_bytes, "image/png"
    )
    clean_id = _upload_report(
        client, auth_headers, "clean.png", sample_png_bytes, "image/png"
    )
    _run_ocr(client, auth_headers, flagged_id)
    _run_ocr(client, auth_headers, clean_id)

    _mock_gemini_success(monkeypatch, risk_flags=["Elevated glucose"])
    r1 = _run_analysis(client, auth_headers, flagged_id)
    assert r1.status_code == 200

    _mock_gemini_success(monkeypatch, risk_flags=[])
    r2 = _run_analysis(client, auth_headers, clean_id)
    assert r2.status_code == 200

    response = client.get("/api/dashboard", headers=auth_headers)
    body = response.json()

    assert body["ai_analysis_completed_count"] == 2
    assert body["reports_with_risk_flags_count"] == 1

    flagged_report_ids = {
        item["report_id"] for item in body["latest_completed_analyses"]
    }
    assert flagged_id in flagged_report_ids
    assert clean_id in flagged_report_ids


def test_dashboard_ai_analysis_failure_count(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_report(
        client, auth_headers, "failure.png", sample_png_bytes, "image/png"
    )
    _run_ocr(client, auth_headers, report_id)

    _mock_gemini_failure(monkeypatch)
    response = _run_analysis(client, auth_headers, report_id)
    assert response.status_code == 200
    assert response.json()["status"] == "FAILED"

    dashboard = client.get("/api/dashboard", headers=auth_headers).json()

    assert dashboard["ai_analysis_failed_count"] == 1
    assert dashboard["ai_analysis_completed_count"] == 0
    report_ids_in_latest = {
        item["report_id"] for item in dashboard["latest_completed_analyses"]
    }
    assert report_id not in report_ids_in_latest


def test_dashboard_multi_user_isolation(
    client, auth_headers, other_auth_headers, sample_png_bytes
):
    _upload_report(
        client, other_auth_headers, "theirs.png", sample_png_bytes, "image/png"
    )

    response = client.get("/api/dashboard", headers=auth_headers)
    body = response.json()

    assert body["total_reports"] == 0


def test_dashboard_recent_items_limit_and_order(
    client, auth_headers, sample_png_bytes
):
    uploaded_ids = [
        _upload_report(
            client, auth_headers, f"r_{i}.png", sample_png_bytes, "image/png"
        )
        for i in range(7)
    ]

    response = client.get("/api/dashboard", headers=auth_headers)
    body = response.json()

    recent_ids = [item["id"] for item in body["recent_reports"]]
    assert len(recent_ids) == 5
    assert recent_ids == sorted(uploaded_ids, reverse=True)[:5]


def test_dashboard_without_jwt_returns_401(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 401


def test_dashboard_no_internal_fields_leaked(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_report(
        client, auth_headers, "leak_check.png", sample_png_bytes, "image/png"
    )
    _run_ocr(client, auth_headers, report_id)
    _mock_gemini_success(monkeypatch, risk_flags=["Flag"])
    _run_analysis(client, auth_headers, report_id)

    response = client.get("/api/dashboard", headers=auth_headers)
    body_text = response.text

    assert "stored_filename" not in body_text
    assert "file_path" not in body_text
    assert '"user_id"' not in body_text
