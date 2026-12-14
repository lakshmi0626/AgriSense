from app.models import ChatRequest


def test_chat_request_defaults_to_english():
    request = ChatRequest(message="How do I protect my crop?")
    assert request.language == "en"
