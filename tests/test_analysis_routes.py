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
    assert response.json()["status"] == "COMPLETED"


def _mock_gemini_success(monkeypatch, summary="Overall results look normal."):
    parsed = GeminiAnalysisSchema(
        summary=summary,
        key_findings=["Finding A"],
        risk_flags=[],
        recommendations=["Recommendation A"],
        limitations=[],
    )
    response = MagicMock()
    response.parsed = parsed
    fake_client = MagicMock()
    fake_client.models.generate_content.return_value = response
    monkeypatch.setattr(ai_analysis_service, "_get_client", lambda: fake_client)


def _upload_and_ocr(client, headers, sample_png_bytes, filename="analysis.png"):
    report_id = _upload_report(client, headers, filename, sample_png_bytes, "image/png")
    _run_ocr(client, headers, report_id)
    return report_id


def test_trigger_analysis_succeeds_with_completed_ocr(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_and_ocr(client, auth_headers, sample_png_bytes)
    _mock_gemini_success(monkeypatch)

    response = client.post(
        f"/api/reports/{report_id}/analysis", headers=auth_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert body["summary"] == "Overall results look normal."
    assert body["disclaimer"]


def test_trigger_analysis_before_ocr_completes_returns_400(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_report(
        client, auth_headers, "no_ocr.png", sample_png_bytes, "image/png"
    )
    _mock_gemini_success(monkeypatch)

    response = client.post(
        f"/api/reports/{report_id}/analysis", headers=auth_headers
    )

    assert response.status_code == 400


def test_trigger_analysis_for_nonexistent_report_returns_404(
    client, auth_headers, monkeypatch
):
    _mock_gemini_success(monkeypatch)
    response = client.post("/api/reports/999999/analysis", headers=auth_headers)
    assert response.status_code == 404


def test_trigger_analysis_for_other_users_report_returns_404(
    client, auth_headers, other_auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_and_ocr(client, auth_headers, sample_png_bytes)
    _mock_gemini_success(monkeypatch)

    response = client.post(
        f"/api/reports/{report_id}/analysis", headers=other_auth_headers
    )

    assert response.status_code == 404


def test_trigger_analysis_without_jwt_returns_401(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_and_ocr(client, auth_headers, sample_png_bytes)
    _mock_gemini_success(monkeypatch)

    response = client.post(f"/api/reports/{report_id}/analysis")
    assert response.status_code == 401


def test_trigger_analysis_retry_updates_same_result(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_and_ocr(client, auth_headers, sample_png_bytes)
    _mock_gemini_success(monkeypatch)

    first = client.post(f"/api/reports/{report_id}/analysis", headers=auth_headers)
    second = client.post(f"/api/reports/{report_id}/analysis", headers=auth_headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]


def test_get_analysis_before_run_returns_404(
    client, auth_headers, sample_png_bytes
):
    report_id = _upload_and_ocr(client, auth_headers, sample_png_bytes)

    response = client.get(f"/api/reports/{report_id}/analysis", headers=auth_headers)
    assert response.status_code == 404


def test_get_analysis_after_run_returns_persisted_result(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_and_ocr(client, auth_headers, sample_png_bytes)
    _mock_gemini_success(monkeypatch)
    client.post(f"/api/reports/{report_id}/analysis", headers=auth_headers)

    response = client.get(f"/api/reports/{report_id}/analysis", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert body["summary"]


def test_trigger_analysis_gemini_failure_returns_200_with_failed_status(
    client, auth_headers, sample_png_bytes, monkeypatch
):
    report_id = _upload_and_ocr(client, auth_headers, sample_png_bytes)

    fake_client = MagicMock()
    fake_client.models.generate_content.side_effect = RuntimeError("api down")
    monkeypatch.setattr(ai_analysis_service, "_get_client", lambda: fake_client)

    response = client.post(
        f"/api/reports/{report_id}/analysis", headers=auth_headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"
    assert body["error_message"]
    assert "api down" not in body["error_message"]
