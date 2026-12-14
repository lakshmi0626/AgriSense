import pytest
from pydantic import ValidationError

from app.models import ChatRequest


def test_chat_request_rejects_unsupported_language():
    with pytest.raises(ValidationError):
        ChatRequest(message="Help my crop", language="hi")
