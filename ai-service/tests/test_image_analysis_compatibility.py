from io import BytesIO
from types import SimpleNamespace
from fastapi.testclient import TestClient
from PIL import Image
from app.main import app


def test_image_analysis_maps_prediction_to_legacy_response(monkeypatch):
    result = SimpleNamespace(status="success", predicted_disease="Tomato Early Blight",
        confidence=0.91, disclaimer="AI-assisted result; verify with an expert.")
    monkeypatch.setattr("app.main.detect_plant_disease", lambda *args, **kwargs: result)
    image = BytesIO()
    Image.new("RGB", (80, 80), color="green").save(image, format="PNG")
    response = TestClient(app).post("/image-analysis",
        files={"file": ("leaf.png", image.getvalue(), "image/png")},
        data={"crop_type": "Tomato", "language": "en"})
    assert response.status_code == 200
    assert response.json()["label"] == "Tomato Early Blight"
    assert response.json()["confidence"] == 0.91
