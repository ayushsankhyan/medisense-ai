import io
from types import SimpleNamespace

import pymupdf
import pytest

from app.core.config import settings
from app.services import ocr_service, storage


def test_local_storage_round_trip(tmp_path):
    local = storage.LocalStorage(tmp_path)
    ref = local.save("a.pdf", io.BytesIO(b"%PDF-1.4 test"), "application/pdf")

    assert local.read(ref) == b"%PDF-1.4 test"
    local.delete(ref)
    with pytest.raises(FileNotFoundError):
        local.read(ref)


class _FakeBlob:
    def __init__(self, store, name):
        self.store, self.name = store, name

    def upload_from_file(self, source, content_type):
        self.store[self.name] = (source.read(), content_type)

    def download_as_bytes(self):
        from google.api_core.exceptions import NotFound

        if self.name not in self.store:
            raise NotFound("missing")
        return self.store[self.name][0]

    def delete(self):
        from google.api_core.exceptions import NotFound

        if self.store.pop(self.name, None) is None:
            raise NotFound("missing")


class _FakeBucket:
    def __init__(self):
        self.objects = {}

    def blob(self, name):
        return _FakeBlob(self.objects, name)


def test_gcs_storage_round_trip():
    gcs = storage.GCSStorage("medisense-test")
    gcs._bucket = _FakeBucket()

    ref = gcs.save("b.png", io.BytesIO(b"png-bytes"), "image/png")

    assert ref == "gs://medisense-test/reports/b.png"
    assert gcs._bucket.objects["reports/b.png"] == (b"png-bytes", "image/png")
    assert gcs.read(ref) == b"png-bytes"
    gcs.delete(ref)
    gcs.delete(ref)  # deleting twice is harmless
    with pytest.raises(FileNotFoundError):
        gcs.read(ref)


def test_gcs_storage_rejects_refs_from_other_buckets():
    gcs = storage.GCSStorage("medisense-test")
    gcs._bucket = _FakeBucket()
    with pytest.raises(FileNotFoundError):
        gcs.read("gs://someone-else/reports/x.pdf")


def test_gcs_storage_requires_bucket_name():
    with pytest.raises(RuntimeError):
        storage.GCSStorage("")


def test_get_storage_follows_setting(monkeypatch):
    monkeypatch.setattr(settings, "STORAGE_BACKEND", "gcs")
    monkeypatch.setattr(settings, "GCS_BUCKET", "medisense-test")
    assert isinstance(storage.get_storage(), storage.GCSStorage)
    monkeypatch.setattr(settings, "STORAGE_BACKEND", "local")
    assert isinstance(storage.get_storage(), storage.LocalStorage)


class _FakeModels:
    def __init__(self):
        self.calls = []

    def generate_content(self, *, model, contents, config):
        self.calls.append(contents)
        return SimpleNamespace(text="  HEMOGLOBIN 13.2 g/dL  ")


def test_gemini_engine_transcribes_images(monkeypatch, sample_png_bytes):
    from app.services import ai_analysis_service

    models = _FakeModels()
    monkeypatch.setattr(settings, "OCR_ENGINE", "gemini")
    monkeypatch.setattr(ai_analysis_service, "_get_client", lambda: SimpleNamespace(models=models))

    pages = ocr_service._extract_text_from_image(sample_png_bytes, "png")

    assert pages == [{"page_number": 1, "text": "HEMOGLOBIN 13.2 g/dL", "method": "gemini_vision"}]
    image_part = models.calls[0][0]
    assert image_part.inline_data.mime_type == "image/png"


def test_scanned_pdf_page_uses_configured_engine(monkeypatch):
    monkeypatch.setattr(settings, "OCR_ENGINE", "gemini")
    monkeypatch.setattr(ocr_service, "_ocr_with_gemini", lambda data, mime: "SCANNED TEXT")

    document = pymupdf.open()
    document.new_page()  # blank page: no text layer, so OCR is required
    text_page = document.new_page()
    text_page.insert_text((72, 72), "Native text page")
    pdf_bytes = document.tobytes()

    pages = ocr_service._extract_text_from_pdf(pdf_bytes)

    assert pages[0] == {"page_number": 1, "text": "SCANNED TEXT", "method": "gemini_vision"}
    assert pages[1]["method"] == "native_text"
    assert "Native text page" in pages[1]["text"]


def test_upload_limit_message_uses_setting(client, auth_headers, monkeypatch):
    from app.services.report_service import ReportService

    monkeypatch.setattr(ReportService, "MAX_FILE_BYTES", 10)
    monkeypatch.setattr(settings, "MAX_UPLOAD_MB", 4)
    response = client.post(
        "/api/reports/upload",
        headers=auth_headers,
        files={"file": ("big.pdf", b"%PDF-1.4 more than ten bytes", "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Files must be 4 MB or smaller."
