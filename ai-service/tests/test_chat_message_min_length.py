import pytest
from pydantic import ValidationError

from app.models import ChatRequest


def test_chat_request_rejects_message_shorter_than_two_characters():
    with pytest.raises(ValidationError):
        ChatRequest(message="x", language="en")
