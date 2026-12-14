import pytest
from pydantic import ValidationError

from app.schemas.domain import ConsultationCreate


def test_consultation_create_accepts_supported_call_types():
    payload = ConsultationCreate(
        crop_type="Rice",
        topic="Yellowing leaves",
        description="Lower leaves are turning yellow.",
        call_type="chat",
    )
    assert payload.call_type == "chat"


def test_consultation_create_rejects_unsupported_call_type():
    with pytest.raises(ValidationError):
        ConsultationCreate(
            crop_type="Rice",
            topic="Yellowing leaves",
            description="Lower leaves are turning yellow.",
            call_type="carrier-pigeon",
        )
