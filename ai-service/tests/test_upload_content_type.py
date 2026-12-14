from fastapi.testclient import TestClient

from app.main import app


def test_disease_detect_rejects_non_image_content_type():
    client = TestClient(app)
    response = client.post(
        "/disease-detect",
        files={"file": ("notes.txt", b"plain text", "text/plain")},
        data={"crop_type": "Tomato", "language": "en"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "An image file is required"
