import uuid
from pathlib import Path

from app.database import database
from app.models.report import Report
from app.models.user import User
from app.services.ocr_service import OCRService
from app.utils.security import hash_password


def _make_user_and_report(db, file_path: Path, file_type: str) -> Report:
    user = User(
        full_name="Service Test User",
        email=f"servicetest_{uuid.uuid4().hex}@example.com",
        password_hash=hash_password("TestPass123!"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    report = Report(
        user_id=user.id,
        original_filename=file_path.name,
        stored_filename=f"{uuid.uuid4().hex}_{file_path.name}",
        file_path=str(file_path),
        file_type=file_type,
        status="UPLOADED",
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


def test_run_ocr_on_missing_file_marks_failed(tmp_path):
    db = database.SessionLocal()
    try:
        missing_path = tmp_path / "does_not_exist.png"
        report = _make_user_and_report(db, missing_path, "png")

        result = OCRService.run_ocr(db=db, report=report)

        assert result.status == "FAILED"
        assert result.extracted_text is None
        assert result.error_message
        assert report.status == "OCR_FAILED"
    finally:
        db.close()


def test_run_ocr_on_valid_image_extracts_text(tmp_path, sample_png_bytes):
    db = database.SessionLocal()
    try:
        image_path = tmp_path / "service_test.png"
        image_path.write_bytes(sample_png_bytes)

        report = _make_user_and_report(db, image_path, "png")

        result = OCRService.run_ocr(db=db, report=report)

        assert result.status == "COMPLETED"
        assert result.extracted_text
        assert "MEDISENSE" in result.extracted_text.upper()
        assert report.status == "OCR_COMPLETED"
    finally:
        db.close()
