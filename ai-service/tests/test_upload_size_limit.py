from fastapi.testclient import TestClient

from app.main import app


def test_disease_detect_rejects_upload_over_five_megabytes():
    client = TestClient(app)
    oversized = b"x" * (5 * 1024 * 1024 + 1)
    response = client.post(
        "/disease-detect",
        files={"file": ("leaf.jpg", oversized, "image/jpeg")},
        data={"crop_type": "Tomato", "language": "en"},
    )
    assert response.status_code == 413
    assert response.json()["detail"] == "Image must be 5 MB or smaller"
