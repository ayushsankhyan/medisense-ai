def _upload(client, headers, filename, content):
    response = client.post(
        "/api/reports/upload",
        headers=headers,
        files={"file": (filename, content, "application/pdf")},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_chat_requires_report_ownership(client, auth_headers, other_auth_headers, sample_pdf_bytes):
    report_id = _upload(client, auth_headers, "owned.pdf", sample_pdf_bytes)

    response = client.post(
        f"/api/reports/{report_id}/chat",
        headers=other_auth_headers,
        json={"question": "What does the report say?"},
    )

    assert response.status_code == 404


def test_chat_requires_ocr_before_questions(client, auth_headers, sample_pdf_bytes):
    report_id = _upload(client, auth_headers, "not-indexed.pdf", sample_pdf_bytes)

    response = client.post(
        f"/api/reports/{report_id}/chat",
        headers=auth_headers,
        json={"question": "What does the report say?"},
    )

    assert response.status_code == 400
    assert "Run OCR" in response.json()["detail"]


def test_chat_history_requires_report_ownership(client, auth_headers, other_auth_headers, sample_pdf_bytes):
    report_id = _upload(client, auth_headers, "history.pdf", sample_pdf_bytes)

    response = client.get(f"/api/reports/{report_id}/chat", headers=other_auth_headers)

    assert response.status_code == 404


def test_chat_rejects_blank_question(client, auth_headers, sample_pdf_bytes):
    report_id = _upload(client, auth_headers, "blank-question.pdf", sample_pdf_bytes)
    response = client.post(
        f"/api/reports/{report_id}/chat",
        headers=auth_headers,
        json={"question": "   "},
    )
    assert response.status_code == 422
