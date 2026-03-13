from unittest.mock import patch


def test_create_job(client):
    payload = {
        "job_type": "send_email",
        "payload": "{\"to\":\"test@example.com\"}",
    }

    with patch("app.services.job_service.enqueue_job") as mock_enqueue:
        response = client.post("/jobs", json=payload)

    assert response.status_code == 201

    data = response.json()

    assert data["job_type"] == "send_email"
    assert data["payload"] == "{\"to\":\"test@example.com\"}"
    assert data["status"] == "queued"
    assert data["retry_count"] == 0
    assert data["error_message"] is None
    assert "id" in data

    mock_enqueue.assert_called_once()


def test_get_job_by_id(client):
    payload = {
        "job_type": "generate_report",
        "payload": "{\"report_id\":123}",
    }

    with patch("app.services.job_service.enqueue_job"):
        create_response = client.post("/jobs", json=payload)

    job_id = create_response.json()["id"]

    response = client.get(f"/jobs/{job_id}")

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == job_id
    assert data["job_type"] == "generate_report"
    assert data["status"] == "queued"


def test_list_jobs(client):
    job_1 = {
        "job_type": "send_email",
        "payload": "{\"to\":\"a@test.com\"}",
    }

    job_2 = {
        "job_type": "resize_file",
        "payload": "{\"file\":\"image.png\"}",
    }

    with patch("app.services.job_service.enqueue_job"):
        client.post("/jobs", json=job_1)
        client.post("/jobs", json=job_2)

    response = client.get("/jobs")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    returned_job_types = [job["job_type"] for job in data]

    assert "send_email" in returned_job_types
    assert "resize_file" in returned_job_types


def test_cancel_queued_job(client):
    payload = {
        "job_type": "generate_report",
        "payload": "{\"report_id\":999}",
    }

    with patch("app.services.job_service.enqueue_job"):
        create_response = client.post("/jobs", json=payload)

    job_id = create_response.json()["id"]

    response = client.post(f"/jobs/{job_id}/cancel")

    assert response.status_code == 200

    data = response.json()
    assert data["id"] == job_id
    assert data["status"] == "cancelled"