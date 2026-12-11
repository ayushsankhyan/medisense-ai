from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.dependencies import get_current_user
from app.database.database import get_db
from app.models.ai_analysis import AIAnalysis
from app.models.ocr_result import OCRResult
from app.models.report import Report
from app.models.user import User
from app.schemas.dashboard import (
    DashboardResponse,
    RecentAnalysisSummary,
    RecentReportSummary,
    StatusCount,
)

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)

KNOWN_REPORT_STATUSES = [
    "UPLOADED",
    "OCR_PROCESSING",
    "OCR_COMPLETED",
    "OCR_FAILED",
    "AI_ANALYSIS_PROCESSING",
    "AI_ANALYSIS_COMPLETED",
    "AI_ANALYSIS_FAILED",
]

RECENT_ITEMS_LIMIT = 5


@router.get(
    "",
    response_model=DashboardResponse,
)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_reports = db.query(Report).filter(Report.user_id == current_user.id)

    total_reports = user_reports.count()

    status_counts = dict(
        db.query(Report.status, func.count(Report.id))
        .filter(Report.user_id == current_user.id)
        .group_by(Report.status)
        .all()
    )
    reports_by_status = [
        StatusCount(status=status, count=status_counts.get(status, 0))
        for status in KNOWN_REPORT_STATUSES
    ]

    ocr_status_counts = dict(
        db.query(OCRResult.status, func.count(OCRResult.id))
        .join(Report, OCRResult.report_id == Report.id)
        .filter(Report.user_id == current_user.id)
        .group_by(OCRResult.status)
        .all()
    )
    ocr_completed_count = ocr_status_counts.get("COMPLETED", 0)
    ocr_failed_count = ocr_status_counts.get("FAILED", 0)

    analysis_status_counts = dict(
        db.query(AIAnalysis.status, func.count(AIAnalysis.id))
        .join(Report, AIAnalysis.report_id == Report.id)
        .filter(Report.user_id == current_user.id)
        .group_by(AIAnalysis.status)
        .all()
    )
    ai_analysis_completed_count = analysis_status_counts.get("COMPLETED", 0)
    ai_analysis_failed_count = analysis_status_counts.get("FAILED", 0)

    reports_with_risk_flags_count = (
        db.query(func.count(AIAnalysis.id))
        .join(Report, AIAnalysis.report_id == Report.id)
        .filter(
            Report.user_id == current_user.id,
            AIAnalysis.risk_flags.isnot(None),
            func.jsonb_array_length(AIAnalysis.risk_flags) > 0,
        )
        .scalar()
    )

    recent_reports_rows = (
        user_reports
        .order_by(Report.uploaded_at.desc(), Report.id.desc())
        .limit(RECENT_ITEMS_LIMIT)
        .all()
    )
    recent_reports = [
        RecentReportSummary(
            id=report.id,
            original_filename=report.original_filename,
            file_type=report.file_type,
            status=report.status,
            uploaded_at=report.uploaded_at,
        )
        for report in recent_reports_rows
    ]

    latest_analyses_rows = (
        db.query(AIAnalysis)
        .join(Report, AIAnalysis.report_id == Report.id)
        .options(joinedload(AIAnalysis.report))
        .filter(
            Report.user_id == current_user.id,
            AIAnalysis.status == "COMPLETED",
        )
        .order_by(AIAnalysis.completed_at.desc())
        .limit(RECENT_ITEMS_LIMIT)
        .all()
    )
    latest_completed_analyses = [
        RecentAnalysisSummary(
            report_id=analysis.report_id,
            original_filename=analysis.report.original_filename,
            summary=analysis.summary,
            risk_flags=analysis.risk_flags or [],
            completed_at=analysis.completed_at,
        )
        for analysis in latest_analyses_rows
    ]

    return DashboardResponse(
        total_reports=total_reports,
        reports_by_status=reports_by_status,
        ocr_completed_count=ocr_completed_count,
        ocr_failed_count=ocr_failed_count,
        ai_analysis_completed_count=ai_analysis_completed_count,
        ai_analysis_failed_count=ai_analysis_failed_count,
        reports_with_risk_flags_count=reports_with_risk_flags_count,
        recent_reports=recent_reports,
        latest_completed_analyses=latest_completed_analyses,
    )
