import math

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, selectinload

from app.core.dependencies import get_current_user
from app.database.database import get_db
from app.models.report import Report
from app.models.user import User
from app.schemas.report import (
    PaginatedReportsResponse,
    ReportDetailResponse,
    ReportListItem,
)

router = APIRouter(
    prefix="/api/reports",
    tags=["Report History"]
)


def _get_owned_report(
    report_id: int,
    db: Session,
    current_user: User,
) -> Report:
    report = (
        db.query(Report)
        .options(
            selectinload(Report.ocr_result),
            selectinload(Report.ai_analysis),
        )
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


def _to_list_item(report: Report) -> ReportListItem:
    return ReportListItem(
        id=report.id,
        original_filename=report.original_filename,
        file_type=report.file_type,
        status=report.status,
        uploaded_at=report.uploaded_at,
        has_ocr_result=report.ocr_result is not None,
        has_ai_analysis=report.ai_analysis is not None,
    )


@router.get(
    "",
    response_model=PaginatedReportsResponse,
)
def list_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    base_query = db.query(Report).filter(Report.user_id == current_user.id)

    total = base_query.count()

    reports = (
        base_query
        .options(
            selectinload(Report.ocr_result),
            selectinload(Report.ai_analysis),
        )
        .order_by(Report.uploaded_at.desc(), Report.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedReportsResponse(
        items=[_to_list_item(report) for report in reports],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get(
    "/{report_id}",
    response_model=ReportDetailResponse,
)
def get_report_detail(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_owned_report(report_id, db, current_user)

    return ReportDetailResponse(
        id=report.id,
        original_filename=report.original_filename,
        file_type=report.file_type,
        status=report.status,
        uploaded_at=report.uploaded_at,
        has_ocr_result=report.ocr_result is not None,
        has_ai_analysis=report.ai_analysis is not None,
    )
