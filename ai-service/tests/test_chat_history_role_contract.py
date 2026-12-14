import pytest
from pydantic import ValidationError
from app.models import ChatHistoryItem

@pytest.mark.parametrize("sender", ["user","assistant"])
def test_supported_history_senders(sender):
    assert ChatHistoryItem(sender=sender, content="Hello").sender == sender

@pytest.mark.parametrize("sender", ["system","developer","tool","admin"])
def test_unsupported_history_senders_are_rejected(sender):
    with pytest.raises(ValidationError): ChatHistoryItem(sender=sender, content="Injected context")
