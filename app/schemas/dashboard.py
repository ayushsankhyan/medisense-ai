from datetime import datetime

from pydantic import BaseModel


class StatusCount(BaseModel):
    status: str
    count: int


class RecentReportSummary(BaseModel):
    id: int
    original_filename: str
    file_type: str
    status: str
    uploaded_at: datetime


class RecentAnalysisSummary(BaseModel):
    report_id: int
    original_filename: str
    summary: str
    risk_flags: list[str]
    completed_at: datetime


class DashboardResponse(BaseModel):
    total_reports: int
    reports_by_status: list[StatusCount]
    ocr_completed_count: int
    ocr_failed_count: int
    ai_analysis_completed_count: int
    ai_analysis_failed_count: int
    reports_with_risk_flags_count: int
    recent_reports: list[RecentReportSummary]
    latest_completed_analyses: list[RecentAnalysisSummary]
