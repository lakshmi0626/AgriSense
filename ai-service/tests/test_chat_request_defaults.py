from app.models import ChatRequest


def test_chat_request_defaults_to_english_and_empty_history():
    request = ChatRequest(message="How can I help?")
    assert request.language == "en"
    assert request.history == []
    assert request.diagnosis_context is None


def test_chat_request_accepts_telugu_and_diagnosis_context():
    request = ChatRequest(
        message="ఈ వ్యాధి నివారణ ఏమిటి?",
        language="te",
        diagnosis_context={"crop_type": "Rice", "predicted_disease": "Leaf blast"},
    )
    assert request.language == "te"
    assert request.diagnosis_context["crop_type"] == "Rice"
