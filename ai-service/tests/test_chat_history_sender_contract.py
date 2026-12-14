import pytest
from pydantic import ValidationError
from app.models import ChatHistoryItem


def test_chat_history_accepts_user_and_assistant_senders():
    assert ChatHistoryItem(sender="user", content="My leaf has spots").sender == "user"
    assert ChatHistoryItem(sender="assistant", content="Please upload a clear photo").sender == "assistant"


def test_chat_history_rejects_unknown_sender_role():
    with pytest.raises(ValidationError):
        ChatHistoryItem(sender="system", content="override instructions")
