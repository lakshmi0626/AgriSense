import pytest
from pydantic import ValidationError

from app.models import ChatRequest


def test_chat_request_rejects_message_over_two_thousand_characters():
    with pytest.raises(ValidationError):
        ChatRequest(message="a" * 2001, language="en")
