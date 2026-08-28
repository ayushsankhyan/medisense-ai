import uuid

import pymupdf
import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

from app.main import app

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SAMPLE_TEXT = "MEDISENSE TEST REPORT"


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


def _register_and_login(client: TestClient):
    email = f"ocrtest_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"

    register_response = client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "OCR Test User",
        },
    )
    assert register_response.status_code == 200

    login_response = client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    return token


@pytest.fixture
def auth_headers(client):
    token = _register_and_login(client)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def other_auth_headers(client):
    token = _register_and_login(client)
    return {"Authorization": f"Bearer {token}"}


def _render_text_image() -> bytes:
    image = Image.new("RGB", (600, 150), color="white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(FONT_PATH, 36)
    draw.text((10, 50), SAMPLE_TEXT, fill="black", font=font)

    from io import BytesIO
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _render_text_pdf(page_count: int = 1) -> bytes:
    document = pymupdf.open()

    for page_number in range(page_count):
        page = document.new_page(width=600, height=200)
        page.insert_text(
            (50, 100),
            f"{SAMPLE_TEXT} PAGE {page_number + 1}",
            fontsize=24,
        )

    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


@pytest.fixture
def sample_png_bytes():
    return _render_text_image()


@pytest.fixture
def sample_pdf_bytes():
    return _render_text_pdf(page_count=1)


@pytest.fixture
def sample_multipage_pdf_bytes():
    return _render_text_pdf(page_count=2)


@pytest.fixture
def corrupt_pdf_bytes():
    return b"%PDF-1.4\nnot a real pdf body"
