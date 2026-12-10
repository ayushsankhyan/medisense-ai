from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class AIAnalysisResponse(BaseModel):
    id: int
    report_id: int
    status: str
    summary: Optional[str] = None
    key_findings: Optional[list[str]] = None
    risk_flags: Optional[list[str]] = None
    recommendations: Optional[list[str]] = None
    limitations: Optional[list[str]] = None
    supporting_excerpts: Optional[list[dict]] = None
    disclaimer: str
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(
        from_attributes=True
    )
