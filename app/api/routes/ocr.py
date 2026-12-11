from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.database import get_db
from app.models.report import Report
from app.models.user import User
from app.schemas.ocr_result import OCRResultResponse
from app.services.ocr_service import OCRService

router = APIRouter(
    prefix="/api/reports",
    tags=["OCR"]
)


def _get_owned_report(
    report_id: int,
    db: Session,
    current_user: User,
) -> Report:
    report = (
        db.query(Report)
        .filter(
            Report.id == report_id,
            Report.user_id == current_user.id,
        )
        .first()
    )

    if report is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found."
        )

    return report


@router.post(
    "/{report_id}/ocr",
    response_model=OCRResultResponse,
)
def trigger_ocr(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_owned_report(report_id, db, current_user)

    ocr_result = OCRService.run_ocr(db=db, report=report)

    return ocr_result


@router.get(
    "/{report_id}/ocr",
    response_model=OCRResultResponse,
)
def get_ocr_result(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_owned_report(report_id, db, current_user)

    if report.ocr_result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="OCR has not been run for this report."
        )

    return report.ocr_result
