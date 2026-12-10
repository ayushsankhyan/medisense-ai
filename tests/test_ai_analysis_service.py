import uuid
from unittest.mock import MagicMock

import pytest

from app.database import database
from app.models.ocr_result import OCRResult
from app.models.report import Report
from app.models.user import User
from app.services import ai_analysis_service
from app.services.ai_analysis_service import (
    AIAnalysisService,
    DISCLAIMER,
    GeminiAnalysisSchema,
)
from app.utils.security import hash_password


def _make_report_with_ocr(db, ocr_status="COMPLETED", extracted_text="Patient is healthy."):
    user = User(
        full_name="Analysis Service Test User",
        email=f"analysissvc_{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("TestPass123!"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    report = Report(
        user_id=user.id,
        original_filename="report.png",
        stored_filename=f"{uuid.uuid4().hex}_report.png",
        file_path="/tmp/does-not-matter.png",
        file_type="png",
        status="OCR_COMPLETED" if ocr_status == "COMPLETED" else "UPLOADED",
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    ocr_result = OCRResult(
        report_id=report.id,
        status=ocr_status,
        extracted_text=extracted_text,
    )
    db.add(ocr_result)
    db.commit()
    db.refresh(report)

    return report


def _fake_gemini_response(parsed):
    response = MagicMock()
    response.parsed = parsed
    return response


def test_run_analysis_requires_completed_ocr():
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db, ocr_status="PROCESSING")

        with pytest.raises(ValueError):
            AIAnalysisService.run_analysis(db=db, report=report)
    finally:
        db.close()


def test_run_analysis_requires_non_empty_extracted_text():
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db, ocr_status="COMPLETED", extracted_text="")

        with pytest.raises(ValueError):
            AIAnalysisService.run_analysis(db=db, report=report)
    finally:
        db.close()


def test_run_analysis_success_persists_structured_fields(monkeypatch):
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db)

        parsed = GeminiAnalysisSchema(
            summary="Overall results look normal.",
            key_findings=["Hemoglobin within normal range"],
            risk_flags=[],
            recommendations=["Routine follow-up in 12 months"],
            limitations=[],
        )
        fake_client = MagicMock()
        fake_client.models.generate_content.return_value = _fake_gemini_response(parsed)
        monkeypatch.setattr(
            ai_analysis_service, "_get_client", lambda: fake_client
        )

        result = AIAnalysisService.run_analysis(db=db, report=report)

        assert result.status == "COMPLETED"
        assert result.summary == parsed.summary
        assert result.key_findings == parsed.key_findings
        assert result.recommendations == parsed.recommendations
        assert result.disclaimer == DISCLAIMER
        assert report.status == "AI_ANALYSIS_COMPLETED"
    finally:
        db.close()


def test_run_analysis_disclaimer_always_fixed_regardless_of_model(monkeypatch):
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db)

        parsed = GeminiAnalysisSchema(
            summary="ignored",
            key_findings=[],
            risk_flags=[],
            recommendations=[],
            limitations=[],
        )
        fake_client = MagicMock()
        fake_client.models.generate_content.return_value = _fake_gemini_response(parsed)
        monkeypatch.setattr(
            ai_analysis_service, "_get_client", lambda: fake_client
        )

        result = AIAnalysisService.run_analysis(db=db, report=report)

        assert result.disclaimer == DISCLAIMER
    finally:
        db.close()


def test_run_analysis_missing_api_key_marks_failed(monkeypatch):
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db)

        monkeypatch.setattr(ai_analysis_service, "_client", None)
        monkeypatch.setattr(ai_analysis_service.settings, "GOOGLE_API_KEY", "")

        result = AIAnalysisService.run_analysis(db=db, report=report)

        assert result.status == "FAILED"
        assert result.error_message
        assert report.status == "AI_ANALYSIS_FAILED"
    finally:
        db.close()


def test_run_analysis_client_exception_marks_failed(monkeypatch):
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db)

        fake_client = MagicMock()
        fake_client.models.generate_content.side_effect = RuntimeError("boom")
        monkeypatch.setattr(
            ai_analysis_service, "_get_client", lambda: fake_client
        )

        result = AIAnalysisService.run_analysis(db=db, report=report)

        assert result.status == "FAILED"
        assert result.summary is None
        assert result.error_message
        assert "boom" not in result.error_message
        assert report.status == "AI_ANALYSIS_FAILED"
    finally:
        db.close()


def test_run_analysis_retry_updates_same_row(monkeypatch):
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db)

        parsed = GeminiAnalysisSchema(
            summary="first",
            key_findings=[],
            risk_flags=[],
            recommendations=[],
            limitations=[],
        )
        fake_client = MagicMock()
        fake_client.models.generate_content.return_value = _fake_gemini_response(parsed)
        monkeypatch.setattr(
            ai_analysis_service, "_get_client", lambda: fake_client
        )

        first = AIAnalysisService.run_analysis(db=db, report=report)
        second = AIAnalysisService.run_analysis(db=db, report=report)

        assert first.id == second.id
    finally:
        db.close()


def test_summary_quotes_are_checked_against_the_source_page(monkeypatch):
    db = database.SessionLocal()
    try:
        report = _make_report_with_ocr(db, extracted_text="Hemoglobin 13.8 g/dL.")
        report.ocr_result.page_results = [{"page_number": 2, "text": "Hemoglobin 13.8 g/dL.", "method": "native_text"}]
        db.commit()
        parsed = GeminiAnalysisSchema(
            summary="The report lists a hemoglobin value.", key_findings=[], risk_flags=[],
            recommendations=[], limitations=[],
            supporting_excerpts=[
                {"page_number": 2, "excerpt": "Hemoglobin 13.8 g/dL."},
                {"page_number": 2, "excerpt": "An invented finding"},
                {"page_number": 99, "excerpt": "Hemoglobin 13.8 g/dL."},
            ],
        )
        fake = MagicMock()
        fake.models.generate_content.return_value = _fake_gemini_response(parsed)
        monkeypatch.setattr(ai_analysis_service, "_get_client", lambda: fake)
        result = AIAnalysisService.run_analysis(db, report)
        assert result.supporting_excerpts == [{"page_number": 2, "excerpt": "Hemoglobin 13.8 g/dL."}]
    finally:
        db.close()
