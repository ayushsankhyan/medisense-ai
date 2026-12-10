def upload(client, headers, filename, content):
    return client.post(
        "/api/reports/upload",
        headers=headers,
        files={"file": (filename, content, "application/octet-stream")},
    )


def test_upload_accepts_synthetic_pdf(client, auth_headers, sample_pdf_bytes):
    response = upload(client, auth_headers, "sample.pdf", sample_pdf_bytes)
    assert response.status_code == 201
    assert response.json()["status"] == "UPLOADED"


def test_upload_rejects_mismatched_file_content(client, auth_headers):
    response = upload(client, auth_headers, "report.pdf", b"not a pdf")
    assert response.status_code == 400
    assert "contents do not match" in response.json()["detail"]


def test_upload_rejects_empty_file(client, auth_headers):
    response = upload(client, auth_headers, "empty.pdf", b"")
    assert response.status_code == 400
    assert "empty" in response.json()["detail"]


def test_upload_rejects_oversized_file(client, auth_headers):
    from app.services.report_service import ReportService

    response = upload(
        client,
        auth_headers,
        "large.pdf",
        b"%PDF-" + b"0" * ReportService.MAX_FILE_BYTES,
    )
    assert response.status_code == 400
    assert "20 MB" in response.json()["detail"]
