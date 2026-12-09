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


def _extract_text_from_image(file_path: Path) -> list[dict]:
    results = _get_reader().readtext(str(file_path), detail=0)
    return [{
        "page_number": 1,
        "text": "\n".join(results).strip(),
        "method": "easyocr",
    }]


def _extract_text_from_pdf(file_path: Path) -> list[dict]:
    page_results = []
    with pymupdf.open(file_path) as document:
        for page_number, page in enumerate(document, start=1):
            native_text = page.get_text("text").strip()
            if native_text:
                page_results.append({
                    "page_number": page_number,
                    "text": native_text,
                    "method": "native_text",
                })
                continue

            pixmap = page.get_pixmap()
            image_bytes = pixmap.tobytes("png")
            recognized = _get_reader().readtext(image_bytes, detail=0)
            page_results.append({
                "page_number": page_number,
                "text": "\n".join(recognized).strip(),
                "method": "easyocr",
            })
    return page_results


def _combine_pages(page_results: list[dict]) -> str:
    return "\n\n".join(
        f"--- Page {page['page_number']} ---\n{page['text']}"
        for page in page_results
        if page["text"]
    )


class OCRService:
    @staticmethod
    def run_ocr(db: Session, report: Report) -> OCRResult:
        ocr_result = report.ocr_result
        if ocr_result is None:
            ocr_result = OCRResult(report_id=report.id, status="PENDING")
            db.add(ocr_result)

        ocr_result.status = "PROCESSING"
        ocr_result.error_message = None
        ocr_result.started_at = datetime.now(timezone.utc)
        report.status = "OCR_PROCESSING"
        db.commit()
        db.refresh(ocr_result)

        file_path = Path(report.file_path)
        try:
            if not file_path.is_file():
                raise FileNotFoundError("Stored report file was not found.")

            if report.file_type.lower() == "pdf":
                page_results = _extract_text_from_pdf(file_path)
            else:
                page_results = _extract_text_from_image(file_path)

            extracted_text = _combine_pages(page_results)
            if not extracted_text:
                raise ValueError("No readable text was found in the report.")

            ocr_result.status = "COMPLETED"
            ocr_result.extracted_text = extracted_text
            ocr_result.page_results = page_results
            ocr_result.ocr_engine = "pymupdf+easyocr" if report.file_type.lower() == "pdf" else "easyocr"
            report.status = "OCR_COMPLETED"
        except Exception:
            logger.exception("OCR processing failed for report_id=%s", report.id)
            ocr_result.status = "FAILED"
            ocr_result.extracted_text = None
            ocr_result.page_results = []
            ocr_result.error_message = "No readable text could be extracted from this report. Check that the file is readable and try again."
            report.status = "OCR_FAILED"
        finally:
            ocr_result.completed_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(ocr_result)

        return ocr_result
