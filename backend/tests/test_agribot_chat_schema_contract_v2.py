import uuid
import pytest
from pydantic import ValidationError
from app.schemas.domain import AgriBotChatIn


def test_chat_request_preserves_language_voice_and_diagnosis_reference():
    diagnosis_id = uuid.uuid4()
    request = AgriBotChatIn(message="నా పంటకు సహాయం కావాలి", language="te",
        voice_used=True, crop_diagnosis_id=diagnosis_id)
    assert request.language == "te"
    assert request.voice_used is True
    assert request.crop_diagnosis_id == diagnosis_id


def test_chat_request_rejects_unsupported_language():
    with pytest.raises(ValidationError):
        AgriBotChatIn(message="Help my crop", language="hi")
