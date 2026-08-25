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