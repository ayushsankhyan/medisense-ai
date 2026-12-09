def _upload_report(client, headers, filename, content, content_type):
    response = client.post(
        "/api/reports/upload",
        headers=headers,
        files={"file": (filename, content, content_type)},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_trigger_ocr_on_image_succeeds(client, auth_headers, sample_png_bytes):
    report_id = _upload_report(
        client, auth_headers, "report.png", sample_png_bytes, "image/png"
    )

    response = client.post(
        f"/api/reports/{report_id}/ocr",
        headers=auth_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert body["extracted_text"]
    assert "MEDISENSE" in body["extracted_text"].upper()


def test_trigger_ocr_on_pdf_succeeds(client, auth_headers, sample_pdf_bytes):
    report_id = _upload_report(
        client, auth_headers, "report.pdf", sample_pdf_bytes, "application/pdf"
    )

    response = client.post(
        f"/api/reports/{report_id}/ocr",
        headers=auth_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert body["extracted_text"]
    assert "Page 1" in body["extracted_text"]
    assert body["page_results"][0]["page_number"] == 1
    assert body["page_results"][0]["method"] == "native_text"


def test_trigger_ocr_on_multipage_pdf_includes_page_markers(
    client, auth_headers, sample_multipage_pdf_bytes
):
    report_id = _upload_report(
        client,
        auth_headers,
        "multi.pdf",
        sample_multipage_pdf_bytes,
        "application/pdf",
    )

    response = client.post(
        f"/api/reports/{report_id}/ocr",
        headers=auth_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert "Page 1" in body["extracted_text"]
    assert "Page 2" in body["extracted_text"]
    assert [page["page_number"] for page in body["page_results"]] == [1, 2]


def test_trigger_ocr_on_corrupt_pdf_fails_gracefully(
    client, auth_headers, corrupt_pdf_bytes
):
    report_id = _upload_report(
        client, auth_headers, "corrupt.pdf", corrupt_pdf_bytes, "application/pdf"
    )

    response = client.post(
        f"/api/reports/{report_id}/ocr",
        headers=auth_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"
    assert body["extracted_text"] is None
    assert body["error_message"]


def test_trigger_ocr_retry_updates_same_result(
    client, auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "retry.png", sample_png_bytes, "image/png"
    )

    first = client.post(f"/api/reports/{report_id}/ocr", headers=auth_headers)
    second = client.post(f"/api/reports/{report_id}/ocr", headers=auth_headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["id"] == second.json()["id"]


def test_trigger_ocr_for_nonexistent_report_returns_404(client, auth_headers):
    response = client.post("/api/reports/999999/ocr", headers=auth_headers)
    assert response.status_code == 404


def test_trigger_ocr_for_other_users_report_returns_404(
    client, auth_headers, other_auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "owned.png", sample_png_bytes, "image/png"
    )

    response = client.post(
        f"/api/reports/{report_id}/ocr",
        headers=other_auth_headers,
    )

    assert response.status_code == 404


def test_trigger_ocr_without_jwt_returns_401(client, auth_headers, sample_png_bytes):
    report_id = _upload_report(
        client, auth_headers, "noauth.png", sample_png_bytes, "image/png"
    )

    response = client.post(f"/api/reports/{report_id}/ocr")
    assert response.status_code == 401


def test_get_ocr_result_before_run_returns_404(
    client, auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "notyet.png", sample_png_bytes, "image/png"
    )

    response = client.get(f"/api/reports/{report_id}/ocr", headers=auth_headers)
    assert response.status_code == 404


def test_get_ocr_result_after_run_returns_persisted_text(
    client, auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "getafter.png", sample_png_bytes, "image/png"
    )
    client.post(f"/api/reports/{report_id}/ocr", headers=auth_headers)

    response = client.get(f"/api/reports/{report_id}/ocr", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert body["extracted_text"]
