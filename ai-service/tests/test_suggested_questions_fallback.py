from fastapi.testclient import TestClient

from app.main import app
from app.services import SUGGESTED_QUESTIONS


client = TestClient(app)


def test_suggested_questions_returns_telugu_for_te():
    response = client.get("/suggested-questions?language=te")
    assert response.status_code == 200
    assert response.json() == {"language": "te", "questions": SUGGESTED_QUESTIONS["te"]}


def test_suggested_questions_falls_back_to_english_for_unknown_locale():
    response = client.get("/suggested-questions?language=fr")
    assert response.status_code == 200
    assert response.json() == {"language": "en", "questions": SUGGESTED_QUESTIONS["en"]}
