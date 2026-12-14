from app.models import ChatRequest


def test_chat_requests_do_not_share_default_history_lists():
    first = ChatRequest(message="First question")
    second = ChatRequest(message="Second question")

    first.history.append({"sender": "user", "content": "Only first conversation"})
    assert len(first.history) == 1
    assert second.history == []
