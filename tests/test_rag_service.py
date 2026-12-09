from types import SimpleNamespace
from uuid import uuid4

from app.database import database
from app.models.ocr_result import OCRResult
from app.models.report import Report
from app.models.user import User
from app.services import rag_service


def _report_with_pages(db):
    user = User(
        full_name="RAG Test User",
        email=f"rag_{uuid4().hex}@example.com",
        password_hash="not-used-in-test",
    )
    db.add(user)
    db.commit()
    report = Report(
        user_id=user.id,
        original_filename="synthetic.pdf",
        stored_filename=f"{uuid4().hex}.pdf",
        file_path="/does-not-need-to-exist.pdf",
        file_type="pdf",
        status="OCR_COMPLETED",
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    db.add(OCRResult(
        report_id=report.id,
        status="COMPLETED",
        extracted_text="--- Page 1 ---\nGlucose result: 96 mg/dL\n--- Page 2 ---\nPlatelet count: 250 x10^9/L",
        page_results=[
            {"page_number": 1, "text": "Glucose result: 96 mg/dL", "method": "native_text"},
            {"page_number": 2, "text": "Platelet count: 250 x10^9/L", "method": "native_text"},
        ],
    ))
    db.commit()
    return report


def test_rag_retrieval_returns_supporting_page_and_excerpt(monkeypatch):
    db = database.SessionLocal()
    generated = {}
    try:
        report = _report_with_pages(db)

        def fake_embed(text, _task_type):
            lowered = text.lower()
            if "glucose" in lowered:
                return [1.0, 0.0, 0.0]
            if "platelet" in lowered:
                return [0.0, 1.0, 0.0]
            return [0.0, 0.0, 1.0]

        class FakeModels:
            def generate_content(self, **kwargs):
                generated.update(kwargs)
                return SimpleNamespace(text="The report lists glucose at 96 mg/dL [Page 1].")

        monkeypatch.setattr(rag_service, "_embed", fake_embed)
        monkeypatch.setattr(rag_service, "_get_client", lambda: SimpleNamespace(models=FakeModels()))

        response = rag_service.RAGService.ask(db, report, "What is the glucose result?")

        assert "96 mg/dL" in response.answer
        assert response.sources[0].page_number == 1
        assert "Glucose result" in response.sources[0].excerpt
        assert "[Page 1]" in generated["contents"]
    finally:
        db.close()


def test_rag_abstains_when_report_has_no_matching_evidence(monkeypatch):
    db = database.SessionLocal()
    try:
        report = _report_with_pages(db)

        def fake_embed(text, _task_type):
            lowered = text.lower()
            if "glucose" in lowered:
                return [1.0, 0.0, 0.0]
            if "platelet" in lowered:
                return [0.0, 1.0, 0.0]
            return [0.0, 0.0, 1.0]

        def unexpected_provider_call():
            raise AssertionError("Generation must not run without matching evidence")

        monkeypatch.setattr(rag_service, "_embed", fake_embed)
        monkeypatch.setattr(rag_service, "_get_client", unexpected_provider_call)

        response = rag_service.RAGService.ask(db, report, "What is the patient's home address?")

        assert "not provide enough evidence" in response.answer
        assert response.sources == []
    finally:
        db.close()
