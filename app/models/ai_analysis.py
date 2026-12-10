from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class AIAnalysis(Base):
    __tablename__ = "ai_analyses"

    id = Column(Integer, primary_key=True, index=True)

    report_id = Column(
        Integer,
        ForeignKey("reports.id"),
        unique=True,
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        default="PENDING"
    )

    summary = Column(Text, nullable=True)

    key_findings = Column(JSONB, nullable=True)

    risk_flags = Column(JSONB, nullable=True)

    recommendations = Column(JSONB, nullable=True)

    limitations = Column(JSONB, nullable=True)
    supporting_excerpts = Column(JSONB, nullable=True)

    disclaimer = Column(Text, nullable=False)

    error_message = Column(Text, nullable=True)

    gemini_model = Column(
        String(50),
        nullable=False
    )

    started_at = Column(DateTime(timezone=True), nullable=True)

    completed_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=True,
        onupdate=func.now()
    )

    # One AIAnalysis -> One Report
    report = relationship(
        "Report",
        back_populates="ai_analysis"
    )
