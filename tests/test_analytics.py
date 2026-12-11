import json

from app.core.config import settings
from app.services import analytics


def _events(capsys):
    lines = capsys.readouterr().out.strip().splitlines()
    return [json.loads(line) for line in lines if line.startswith("{") and "medisense_event" in line]


def test_track_writes_structured_json(capsys):
    analytics.track("ocr_finished", status="COMPLETED", page_count=2, duration_ms=120)

    (event,) = _events(capsys)
    assert event["medisense_event"] == "ocr_finished"
    assert event["severity"] == "INFO"
    assert event["status"] == "COMPLETED"
    assert event["page_count"] == 2


def test_track_drops_fields_that_are_not_whitelisted(capsys):
    analytics.track(
        "report_uploaded",
        file_type="pdf",
        email="patient@example.com",
        original_filename="john-doe-blood-test.pdf",
        extracted_text="Hemoglobin 9.1",
    )

    (event,) = _events(capsys)
    assert event["file_type"] == "pdf"
    for leaked in ("email", "original_filename", "extracted_text"):
        assert leaked not in event
    assert "patient@example.com" not in json.dumps(event)


def test_track_ignores_unknown_events_and_never_raises(capsys):
    assert analytics.track("not_a_real_event") is None
    assert _events(capsys) == []


def test_track_can_be_disabled(monkeypatch, capsys):
    monkeypatch.setattr(settings, "ANALYTICS_ENABLED", False)
    assert analytics.track("user_registered") is None
    assert _events(capsys) == []


def test_upload_and_ocr_flow_emits_events(client, auth_headers, sample_png_bytes, capsys):
    capsys.readouterr()
    upload = client.post(
        "/api/reports/upload",
        headers=auth_headers,
        files={"file": ("scan.png", sample_png_bytes, "image/png")},
    )
    assert upload.status_code == 201
    report_id = upload.json()["id"]
    assert client.post(f"/api/reports/{report_id}/ocr", headers=auth_headers).status_code in (200, 201)

    events = {event["medisense_event"]: event for event in _events(capsys)}
    assert events["report_uploaded"]["file_type"] == "png"
    assert events["ocr_finished"]["status"] == "COMPLETED"
    assert events["ocr_finished"]["ocr_methods"] == "easyocr"
    serialized = json.dumps(list(events.values()))
    assert "scan.png" not in serialized
    assert "MEDISENSE TEST REPORT" not in serialized
