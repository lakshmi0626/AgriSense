import pytest
from pydantic import ValidationError

from app.models import ChatHistoryItem


def test_chat_history_requires_string_content():
    item = ChatHistoryItem(sender="user", content="My rice leaves are yellow")
    assert item.content == "My rice leaves are yellow"


def test_chat_history_rejects_numeric_content():
    with pytest.raises(ValidationError):
        ChatHistoryItem(sender="user", content=123)
