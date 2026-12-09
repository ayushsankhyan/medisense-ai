from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReportResponse(BaseModel):
    id: int
    original_filename: str
    file_type: str
    status: str
    uploaded_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class ReportListItem(BaseModel):
    id: int
    original_filename: str
    file_type: str
    status: str
    uploaded_at: datetime
    has_ocr_result: bool
    has_ai_analysis: bool

    model_config = ConfigDict(
        from_attributes=True
    )


class PaginatedReportsResponse(BaseModel):
    items: list[ReportListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class ReportDetailResponse(BaseModel):
    id: int
    original_filename: str
    file_type: str
    status: str
    uploaded_at: datetime
    has_ocr_result: bool
    has_ai_analysis: bool

    model_config = ConfigDict(
        from_attributes=True
    )