import pytest
from pydantic import ValidationError
from app.schemas.domain import ConsultationCreate

def payload(**overrides):
    data={"crop_type":"Rice","topic":"Leaf spots","description":"Need help identifying leaf spots."}; data.update(overrides); return data

@pytest.mark.parametrize("call_type", ["chat","voice","video"])
def test_supported_call_types(call_type):
    assert ConsultationCreate(**payload(call_type=call_type)).call_type == call_type

def test_unknown_call_type_is_rejected():
    with pytest.raises(ValidationError): ConsultationCreate(**payload(call_type="email"))

def test_short_description_is_rejected():
    with pytest.raises(ValidationError): ConsultationCreate(**payload(description="help"))

def test_overlong_topic_is_rejected():
    with pytest.raises(ValidationError): ConsultationCreate(**payload(topic="x"*181))
