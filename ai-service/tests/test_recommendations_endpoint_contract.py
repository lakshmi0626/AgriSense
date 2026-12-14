from fastapi.testclient import TestClient
from app.main import app


def test_recommendations_endpoint_passes_validated_soil_data(monkeypatch):
    captured = {}
    def fake_recommend(payload):
        captured.update(payload)
        return {"recommendation": "Test crop", "source": "test"}
    monkeypatch.setattr("app.main.recommend", fake_recommend)
    response = TestClient(app).post("/recommendations", json={
        "nitrogen": 80, "phosphorus": 40, "potassium": 35,
        "ph": 6.4, "temperature": 29, "humidity": 70, "rainfall": 650,
    })
    assert response.status_code == 200
    assert captured["nitrogen"] == 80
    assert captured["ph"] == 6.4
    assert captured["rainfall"] == 650
