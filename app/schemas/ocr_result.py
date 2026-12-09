from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class OCRResultResponse(BaseModel):
    id: int
    report_id: int
    status: str
    extracted_text: Optional[str] = None
    page_results: list[dict] = Field(default_factory=list)
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(
        from_attributes=True
    )
