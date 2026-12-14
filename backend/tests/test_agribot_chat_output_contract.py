import uuid
from datetime import datetime, timezone

from app.schemas.domain import AIMessageOut, AgriBotChatOut

def message(sender):
    return AIMessageOut(id=uuid.uuid4(), conversation_id=uuid.uuid4(), sender=sender, content='Crop guidance', language='en', voice_used=False, created_at=datetime.now(timezone.utc))

def test_chat_output_contains_user_and_assistant_messages():
    result = AgriBotChatOut(conversation_id=uuid.uuid4(), user_message=message('user'), assistant_message=message('assistant'), source='knowledge-engine', mode='KNOWLEDGE_ENGINE')
    assert result.user_message.sender == 'user'
    assert result.assistant_message.sender == 'assistant'
