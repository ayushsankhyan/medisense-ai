from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.database import get_db
from app.models.report import Report
from app.models.user import User
from app.schemas.ai_analysis import AIAnalysisResponse
from app.services.ai_analysis_service import AIAnalysisService

router = APIRouter(
    prefix="/api/reports",
    tags=["AI Analysis"]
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
    "/{report_id}/analysis",
    response_model=AIAnalysisResponse,
)
def trigger_analysis(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_owned_report(report_id, db, current_user)

    try:
        analysis = AIAnalysisService.run_analysis(db=db, report=report)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    return analysis


@router.get(
    "/{report_id}/analysis",
    response_model=AIAnalysisResponse,
)
def get_analysis(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_owned_report(report_id, db, current_user)

    if report.ai_analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AI analysis has not been run for this report."
        )

    return report.ai_analysis
