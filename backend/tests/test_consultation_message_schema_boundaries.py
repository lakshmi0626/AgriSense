import pytest
from pydantic import ValidationError
from app.schemas.domain import ConsultationMessageCreate

@pytest.mark.parametrize("kind", ["text","image","call_event"])
def test_supported_message_types(kind):
    assert ConsultationMessageCreate(content="Consultation update", message_type=kind).message_type == kind

def test_unknown_message_type_is_rejected():
    with pytest.raises(ValidationError): ConsultationMessageCreate(content="Update", message_type="video")

def test_empty_content_is_rejected():
    with pytest.raises(ValidationError): ConsultationMessageCreate(content="")

def test_content_over_limit_is_rejected():
    with pytest.raises(ValidationError): ConsultationMessageCreate(content="x"*3001)
