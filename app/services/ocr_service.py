import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import easyocr
import pymupdf
from sqlalchemy.orm import Session

from app.models.ocr_result import OCRResult
from app.models.report import Report

logger = logging.getLogger(__name__)

_reader: Optional[easyocr.Reader] = None


def _get_reader() -> easyocr.Reader:
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(["en"], gpu=False)
    return _reader


def _extract_text_from_image(file_path: Path) -> str:
    reader = _get_reader()
    results = reader.readtext(str(file_path), detail=0)
    return "\n".join(results)


def _extract_text_from_pdf(file_path: Path) -> str:
    reader = _get_reader()
    pages_text = []

    with pymupdf.open(file_path) as document:
        for page_number, page in enumerate(document, start=1):
            pixmap = page.get_pixmap()
            image_bytes = pixmap.tobytes("png")

            results = reader.readtext(image_bytes, detail=0)
            page_text = "\n".join(results)

            pages_text.append(
                f"--- Page {page_number} ---\n{page_text}"
            )

    return "\n\n".join(pages_text)


class OCRService:

    @staticmethod
    def run_ocr(db: Session, report: Report) -> OCRResult:
        ocr_result = report.ocr_result

        if ocr_result is None:
            ocr_result = OCRResult(
                report_id=report.id,
                status="PENDING",
            )
            db.add(ocr_result)

        ocr_result.status = "PROCESSING"
        ocr_result.error_message = None
        ocr_result.started_at = datetime.now(timezone.utc)
        report.status = "OCR_PROCESSING"
        db.commit()
        db.refresh(ocr_result)

        file_path = Path(report.file_path)

        try:
            if not file_path.exists():
                raise FileNotFoundError("Stored report file was not found.")

            if report.file_type.lower() == "pdf":
                extracted_text = _extract_text_from_pdf(file_path)
            else:
                extracted_text = _extract_text_from_image(file_path)

            ocr_result.status = "COMPLETED"
            ocr_result.extracted_text = extracted_text
            ocr_result.error_message = None
            report.status = "OCR_COMPLETED"

        except Exception:
            logger.exception(
                "OCR processing failed for report_id=%s", report.id
            )
            ocr_result.status = "FAILED"
            ocr_result.extracted_text = None
            ocr_result.error_message = (
                "OCR processing failed for this report."
            )
            report.status = "OCR_FAILED"

        finally:
            ocr_result.completed_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(ocr_result)

        return ocr_result
