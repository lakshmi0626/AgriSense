from fastapi.testclient import TestClient
from app.main import app


def test_health_endpoint_reports_service_up_and_mode():
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "UP"
    assert payload["service"] == "AgriSense AI Service"
    assert payload["mode"] == "pytorch-vision-and-agribot"
