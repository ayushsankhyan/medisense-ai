from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    original_filename = Column(
        String(255),
        nullable=False
    )

    stored_filename = Column(
        String(255),
        unique=True,
        nullable=False
    )

    file_path = Column(
        String(500),
        nullable=False
    )

    file_type = Column(
        String(20),
        nullable=False
    )

    status = Column(
        String(30),
        nullable=False,
        default="UPLOADED"
    )

    uploaded_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Many Reports -> One User
    user = relationship(
        "User",
        back_populates="reports"
    )

    # One Report -> One OCRResult
    ocr_result = relationship(
        "OCRResult",
        back_populates="report",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # One Report -> One AIAnalysis
    ai_analysis = relationship(
        "AIAnalysis",
        back_populates="report",
        uselist=False,
        cascade="all, delete-orphan"
    )

    chunks = relationship("ReportChunk", back_populates="report", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="report", cascade="all, delete-orphan")
