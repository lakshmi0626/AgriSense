from fastapi.testclient import TestClient

from app.main import app


def test_disease_detect_rejects_corrupt_image_bytes():
    client = TestClient(app)
    response = client.post(
        "/disease-detect",
        files={"file": ("leaf.jpg", b"not really an image", "image/jpeg")},
        data={"crop_type": "Tomato", "language": "en"},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is not a valid image"
