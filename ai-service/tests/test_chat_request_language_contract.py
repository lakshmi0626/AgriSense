import pytest
from pydantic import ValidationError
from app.models import ChatRequest

def test_chat_request_defaults_to_english_and_empty_history():
    request=ChatRequest(message="How is my crop?")
    assert request.language == "en" and request.history == []

def test_telugu_language_is_supported():
    assert ChatRequest(message="పంటకు ఏమైంది?",language="te").language == "te"

@pytest.mark.parametrize("language", ["hi","ta","EN",""])
def test_unsupported_language_is_rejected(language):
    with pytest.raises(ValidationError): ChatRequest(message="Help me",language=language)

def test_message_length_limits_are_enforced():
    with pytest.raises(ValidationError): ChatRequest(message="x")
    with pytest.raises(ValidationError): ChatRequest(message="x"*2001)

def test_history_default_is_not_shared_between_requests():
    first=ChatRequest(message="First question"); second=ChatRequest(message="Second question")
    first.history.append({"sender":"user","content":"follow up"})
    assert second.history == []
