from fastapi.testclient import TestClient
from app.main import app


def test_chat_forwards_language_history_and_diagnosis(monkeypatch):
    captured = {}
    def fake_answer_question(**kwargs):
        captured.update(kwargs)
        return {"answer": "Test answer", "source": "test", "mode": "KNOWLEDGE_ENGINE"}
    monkeypatch.setattr("app.main.answer_question", fake_answer_question)
    response = TestClient(app).post("/chat", json={
        "message": "How can I treat this disease?", "language": "te",
        "history": [{"sender": "user", "content": "My leaf has spots"}],
        "diagnosis_context": {"crop_type": "Tomato", "predicted_disease": "Early blight"},
    })
    assert response.status_code == 200
    assert captured["language"] == "te"
    assert captured["history"][0]["sender"] == "user"
    assert captured["diagnosis_context"]["crop_type"] == "Tomato"
