import json
import os
import uuid

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-only-secret-do-not-use-in-production")

import pymupdf
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont
from sqlalchemy import create_engine, event
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import database
from app.database.database import Base, get_db
from app.main import app
from app.services import ocr_service
from app.services.report_service import ReportService


@compiles(JSONB, "sqlite")
def _compile_jsonb_for_sqlite(_type, _compiler, **_kwargs):
    return "JSON"


def _test_session():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def isolated_database(tmp_path_factory):
    upload_dir = tmp_path_factory.mktemp("medisense-tests") / "uploads"
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _register_jsonb_array_length(connection, _record):
        connection.create_function(
            "jsonb_array_length",
            1,
            lambda value: len(json.loads(value or "[]")),
        )

    database.engine = engine
    database.SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    ReportService.UPLOAD_DIR = upload_dir
    class FakeOCRReader:
        def readtext(self, _image, detail=0):
            return ["MEDISENSE TEST REPORT"]

    ocr_service._reader = FakeOCRReader()
    app.dependency_overrides[get_db] = _test_session
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


def _register_and_login(client: TestClient):
    email = f"ocrtest_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    register_response = client.post(
        "/api/auth/register",
        json={"email": email, "password": password, "full_name": "OCR Test User"},
    )
    assert register_response.status_code == 200
    login_response = client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
    )
    assert login_response.status_code == 200
    return login_response.json()["access_token"]


@pytest.fixture
def auth_headers(client):
    return {"Authorization": f"Bearer {_register_and_login(client)}"}


@pytest.fixture
def other_auth_headers(client):
    return {"Authorization": f"Bearer {_register_and_login(client)}"}


def _load_test_font(size: int) -> ImageFont.ImageFont:
    for path in (
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


@pytest.fixture
def sample_png_bytes():
    image = Image.new("RGB", (600, 150), color="white")
    ImageDraw.Draw(image).text((10, 50), "MEDISENSE TEST REPORT", fill="black", font=_load_test_font(36))
    from io import BytesIO
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _render_pdf(page_count: int = 1) -> bytes:
    document = pymupdf.open()
    for page_number in range(page_count):
        page = document.new_page(width=600, height=200)
        page.insert_text((50, 100), f"MEDISENSE TEST REPORT PAGE {page_number + 1}", fontsize=24)
    content = document.tobytes()
    document.close()
    return content


@pytest.fixture
def sample_pdf_bytes():
    return _render_pdf()


@pytest.fixture
def sample_multipage_pdf_bytes():
    return _render_pdf(page_count=2)


@pytest.fixture
def corrupt_pdf_bytes():
    return b"%PDF-1.4\nnot a real pdf body"
