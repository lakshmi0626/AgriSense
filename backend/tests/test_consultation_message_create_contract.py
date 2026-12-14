from pydantic import ValidationError
import pytest

from app.schemas.domain import ConsultationMessageCreate

@pytest.mark.parametrize('message_type', ['text', 'image', 'call_event'])
def test_supported_consultation_message_types(message_type):
    payload = ConsultationMessageCreate(content='Message from farmer', message_type=message_type)
    assert payload.message_type == message_type

def test_message_content_length_is_enforced():
    with pytest.raises(ValidationError):
        ConsultationMessageCreate(content='')
    with pytest.raises(ValidationError):
        ConsultationMessageCreate(content='x' * 3001)

def test_attachment_url_is_optional_and_preserved():
    payload = ConsultationMessageCreate(content='Leaf photo', message_type='image', attachment_url='https://example.test/leaf.jpg')
    assert payload.attachment_url == 'https://example.test/leaf.jpg'
