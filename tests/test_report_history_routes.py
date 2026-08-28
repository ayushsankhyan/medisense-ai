def _upload_report(client, headers, filename, content, content_type):
    response = client.post(
        "/api/reports/upload",
        headers=headers,
        files={"file": (filename, content, content_type)},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_list_reports_empty(client, auth_headers):
    response = client.get("/api/reports", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert body["total_pages"] == 0


def test_list_reports_returns_uploaded_reports_newest_first(
    client, auth_headers, sample_png_bytes, sample_pdf_bytes
):
    first_id = _upload_report(
        client, auth_headers, "first.png", sample_png_bytes, "image/png"
    )
    second_id = _upload_report(
        client, auth_headers, "second.pdf", sample_pdf_bytes, "application/pdf"
    )

    response = client.get("/api/reports", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    ids = [item["id"] for item in body["items"]]
    assert ids.index(second_id) < ids.index(first_id)
    assert second_id in ids
    assert first_id in ids


def test_list_reports_pagination(client, auth_headers, sample_png_bytes):
    uploaded_ids = [
        _upload_report(
            client, auth_headers, f"page_{i}.png", sample_png_bytes, "image/png"
        )
        for i in range(5)
    ]

    page1 = client.get(
        "/api/reports", headers=auth_headers, params={"page": 1, "page_size": 2}
    )
    page2 = client.get(
        "/api/reports", headers=auth_headers, params={"page": 2, "page_size": 2}
    )

    assert page1.status_code == 200
    assert page2.status_code == 200

    body1 = page1.json()
    body2 = page2.json()

    assert len(body1["items"]) == 2
    assert len(body2["items"]) == 2
    assert body1["total"] >= 5
    assert body1["page"] == 1
    assert body1["page_size"] == 2

    page1_ids = {item["id"] for item in body1["items"]}
    page2_ids = {item["id"] for item in body2["items"]}
    assert page1_ids.isdisjoint(page2_ids)


def test_list_reports_invalid_pagination_returns_422(client, auth_headers):
    zero_page = client.get(
        "/api/reports", headers=auth_headers, params={"page": 0}
    )
    oversized_page_size = client.get(
        "/api/reports", headers=auth_headers, params={"page_size": 1000}
    )

    assert zero_page.status_code == 422
    assert oversized_page_size.status_code == 422


def test_list_reports_only_returns_own_reports(
    client, auth_headers, other_auth_headers, sample_png_bytes
):
    _upload_report(
        client, auth_headers, "mine.png", sample_png_bytes, "image/png"
    )
    other_report_id = _upload_report(
        client, other_auth_headers, "theirs.png", sample_png_bytes, "image/png"
    )

    response = client.get("/api/reports", headers=auth_headers)

    assert response.status_code == 200
    ids = [item["id"] for item in response.json()["items"]]
    assert other_report_id not in ids


def test_list_reports_without_jwt_returns_401(client):
    response = client.get("/api/reports")
    assert response.status_code == 401


def test_list_reports_reflects_ocr_and_analysis_presence(
    client, auth_headers, sample_png_bytes
):
    with_ocr_id = _upload_report(
        client, auth_headers, "with_ocr.png", sample_png_bytes, "image/png"
    )
    without_ocr_id = _upload_report(
        client, auth_headers, "without_ocr.png", sample_png_bytes, "image/png"
    )

    ocr_response = client.post(
        f"/api/reports/{with_ocr_id}/ocr", headers=auth_headers
    )
    assert ocr_response.status_code == 200

    response = client.get("/api/reports", headers=auth_headers)
    items_by_id = {item["id"]: item for item in response.json()["items"]}

    assert items_by_id[with_ocr_id]["has_ocr_result"] is True
    assert items_by_id[with_ocr_id]["has_ai_analysis"] is False
    assert items_by_id[without_ocr_id]["has_ocr_result"] is False
    assert items_by_id[without_ocr_id]["has_ai_analysis"] is False


def test_get_report_detail_succeeds_for_owner(
    client, auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "detail.png", sample_png_bytes, "image/png"
    )

    response = client.get(f"/api/reports/{report_id}", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == report_id
    assert body["original_filename"] == "detail.png"
    assert body["file_type"] == "png"
    assert body["status"] == "UPLOADED"
    assert body["has_ocr_result"] is False
    assert body["has_ai_analysis"] is False


def test_get_report_detail_does_not_leak_internal_fields(
    client, auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "secret.png", sample_png_bytes, "image/png"
    )

    response = client.get(f"/api/reports/{report_id}", headers=auth_headers)
    body = response.json()

    assert "stored_filename" not in body
    assert "file_path" not in body
    assert "user_id" not in body


def test_get_report_detail_for_nonexistent_report_returns_404(
    client, auth_headers
):
    response = client.get("/api/reports/999999", headers=auth_headers)
    assert response.status_code == 404


def test_get_report_detail_for_other_users_report_returns_404(
    client, auth_headers, other_auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "owned.png", sample_png_bytes, "image/png"
    )

    response = client.get(
        f"/api/reports/{report_id}", headers=other_auth_headers
    )

    assert response.status_code == 404


def test_get_report_detail_without_jwt_returns_401(
    client, auth_headers, sample_png_bytes
):
    report_id = _upload_report(
        client, auth_headers, "noauth.png", sample_png_bytes, "image/png"
    )

    response = client.get(f"/api/reports/{report_id}")
    assert response.status_code == 401
