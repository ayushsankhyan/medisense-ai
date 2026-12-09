import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.database import get_db
from app.models.chat_message import ChatMessage
from app.models.report import Report
from app.models.report_chunk import ReportChunk
from app.models.user import User
from app.schemas.chat import ChatMessageResponse, ChatRequest, ChatResponse, ChatSource
from app.services.rag_service import RAGService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/reports", tags=["Report Chat"])


def _get_owned_report(report_id: int, db: Session, user: User) -> Report:
    report = (
        db.query(Report)
        .filter(Report.id == report_id, Report.user_id == user.id)
        .first()
    )
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report


@router.post("/{report_id}/chat", response_model=ChatResponse)
def ask_about_report(
    report_id: int,
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_owned_report(report_id, db, current_user)
    try:
        return RAGService.ask(db, report, request.question)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Report chat failed for report_id=%s", report_id)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Report chat could not be completed. Check the AI provider configuration and retry.",
        ) from exc


@router.get("/{report_id}/chat", response_model=list[ChatMessageResponse])
def get_report_chat(
    report_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_owned_report(report_id, db, current_user)
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.report_id == report_id)
        .order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc())
        .limit(100)
        .all()
    )
    result = []
    for message in messages:
        chunks = (
            db.query(ReportChunk)
            .filter(
                ReportChunk.report_id == report_id,
                ReportChunk.id.in_(message.source_chunk_ids or []),
            )
            .order_by(ReportChunk.page_number, ReportChunk.chunk_index)
            .all()
            if message.source_chunk_ids
            else []
        )
        result.append(ChatMessageResponse(
            id=message.id,
            role=message.role,
            content=message.content,
            created_at=message.created_at,
            sources=[
                ChatSource(page_number=chunk.page_number, excerpt=chunk.content[:400])
                for chunk in chunks
            ],
        ))
    return result
